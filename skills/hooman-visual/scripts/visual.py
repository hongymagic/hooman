"""Inspect visual references, capture a viewport, extract frames or compare two renders."""

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

STABILITY_ATTEMPTS = 6


def image_modules():
    try:
        from PIL import Image, ImageChops, ImageOps
    except ImportError as exc:
        raise ValueError("Image inspection and comparison require Pillow.") from exc
    return Image, ImageChops, ImageOps


def distinct_output(output: Path, *inputs: Path) -> None:
    if output.exists() and any(output.samefile(source) for source in inputs):
        raise ValueError(f"Output would overwrite the input: {output}")


def inspect(args) -> dict:
    image, _, ops = image_modules()
    with image.open(args.source) as source:
        oriented = ops.exif_transpose(source)
        width, height = oriented.size
        sample = oriented.convert("RGBA")
        sample.thumbnail((160, 160), image.Resampling.NEAREST)
        pixels = sample.getcolors(sample.width * sample.height)
        opaque = sorted(((count, rgba[:3]) for count, rgba in pixels if rgba[3] == 255), reverse=True)
        total = sum(count for count, _ in opaque)
    counts = [
        {"hex": "#%02x%02x%02x" % rgb, "samples": count}
        for count, rgb in opaque[:8]
    ]
    if args.notes:
        distinct_output(args.notes, args.source)
        lines = [
            "# Design measurements", "",
            f"Source image: {args.source.name}", "",
            f"Image dimensions: {width} × {height} pixels.", "",
            "## Sampled colours", "",
            f"The {sample.width} × {sample.height} sample contained {total} opaque pixels.", "",
        ]
        lines.extend(f"- `{row['hex']}` ({row['samples']} samples)" for row in counts)
        args.notes.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"width": width, "height": height, "sample_size": sample.size,
            "opaque_samples": total, "palette": counts}


def compare(args) -> dict:
    image, chops, ops = image_modules()
    if not 0 <= args.tolerance <= 255 or not 0 <= args.max_changed <= 100:
        raise ValueError("Tolerance must be 0 to 255 and max-changed must be a percentage from 0 to 100.")
    if args.diff:
        distinct_output(args.diff, args.reference, args.candidate)
    with image.open(args.reference) as reference, image.open(args.candidate) as candidate:
        original = ops.exif_transpose(reference).convert("RGBA")
        revised = ops.exif_transpose(candidate).convert("RGBA")
    result = {"reference_size": original.size, "candidate_size": revised.size}
    if original.size != revised.size:
        return {**result, "passes": False, "reason": "different dimensions"}

    def on_white(layer):
        return image.alpha_composite(image.new("RGBA", layer.size, "white"), layer).convert("RGB")

    original_rgb, revised_rgb = on_white(original), on_white(revised)
    red, green, blue = chops.difference(original_rgb, revised_rgb).split()
    strongest = chops.lighter(chops.lighter(red, green), blue)
    mask = strongest.point(lambda value: 255 if value > args.tolerance else 0)
    changed = mask.histogram()[255]
    percent = changed * 100 / (original.width * original.height)
    if args.diff:
        highlighted = ops.grayscale(revised_rgb).convert("RGB")
        highlighted.paste("#ed174c", mask=mask)
        highlighted.save(args.diff, format="PNG")
    return {**result, "changed_pixels": changed, "changed_percent": percent,
            "tolerance": args.tolerance, "max_changed_percent": args.max_changed,
            "passes": percent <= args.max_changed}


def coverage(marker: "Locator", full_page: bool) -> dict:
    """Expand only the document viewport. Nested scroll areas still clip their children."""
    if not marker.is_visible():
        raise ValueError("The ready selector is no longer visible during capture.")
    result = marker.evaluate("""
        (element, fullPage) => new Promise(resolve => {
            const root = document.documentElement
            const margin = fullPage ? [
                scrollY, root.scrollWidth - innerWidth - scrollX,
                root.scrollHeight - innerHeight - scrollY, scrollX
            ] : [0]
            const observer = new IntersectionObserver(([entry]) => {
                observer.disconnect()
                const box = entry.boundingClientRect
                resolve({
                    fraction: entry.intersectionRatio,
                    box_css_px: [box.x + (fullPage ? scrollX : 0),
                                 box.y + (fullPage ? scrollY : 0), box.width, box.height]
                })
            }, {rootMargin: margin.map(value => value + 'px').join(' ')})
            observer.observe(element)
        })
    """, full_page, timeout=5000)
    if result["fraction"] <= 0:
        raise ValueError("The ready selector is outside the capture. Check clipping or use --scroll-into-view.")
    return result


def check_controls(page: "Page", controls: list[tuple[str, str, str]]) -> list[str]:
    """Check each name against its owner and report both sides of a swap."""
    failures = []
    for selector, role, name in controls:
        control = page.locator(selector)
        if control.count() != 1:
            failures.append(f"Control selector {selector!r} must match exactly one element.")
            continue
        expected = page.get_by_role(role, name=name, exact=True)
        if control.and_(expected).count() != 1:
            failures.append(f"Control {selector!r} does not match role {role!r} and accessible name {name!r}.")
    if failures:
        raise ValueError("\n".join(failures))
    return [selector for selector, _, _ in controls]


def capture_render(
    page: "Page", *, full_page: bool, ready: str | None, stable: bool,
    scroll_into_view: bool = False, controls: list[tuple[str, str, str]] | None = None,
) -> tuple[bytes, dict]:
    marker = page.locator(ready) if ready else None
    if marker is not None:
        marker.wait_for(state="visible")
        if scroll_into_view:
            marker.scroll_into_view_if_needed(timeout=5000)
    previous = None
    for attempt in range(1, STABILITY_ATTEMPTS + 1):
        if attempt > 1:
            page.wait_for_timeout(100)
        png = page.screenshot(type="png", full_page=full_page, animations="disabled",
                              timeout=5000 if stable else None)
        width = page.evaluate("Math.max(document.documentElement.scrollWidth, document.body?.scrollWidth || 0)")
        report: dict = {"document_width_css_px": width}
        if marker is not None:
            report["ready"] = {"selector": ready, "scroll_into_view": scroll_into_view,
                               **coverage(marker, full_page)}
        if controls:
            report["verified_controls"] = check_controls(page, controls)
        if not stable or (png, report) == previous:
            return png, {**report, "screenshots": attempt}
        previous = (png, report)
    raise ValueError(f"Unstable render: no consecutive match in {STABILITY_ATTEMPTS} screenshots.")


def capture(args) -> dict:
    if args.stable and not args.ready:
        raise ValueError("--stable requires --ready with a selector for the requested state.")
    if args.scroll_into_view and not args.ready:
        raise ValueError("--scroll-into-view requires --ready with a selector to scroll to.")
    source = Path(args.source)
    address = urlsplit(args.source)
    if address.scheme in {"https", "http"} and address.hostname:
        url = args.source
    elif source.is_file():
        distinct_output(args.output, source)
        url = source.resolve().as_uri()
    else:
        raise ValueError("Supply a local HTML file or an HTTP(S) URL.")
    if min(args.width, args.height) < 1:
        raise ValueError("Viewport dimensions must be positive.")
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError as exc:
        raise ValueError("Browser capture requires Playwright and Chromium.") from exc
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=args.browser)
            chromium_version = browser.version
            page = browser.new_page(viewport={"width": args.width, "height": args.height},
                                    device_scale_factor=1, reduced_motion="reduce", color_scheme=args.theme)
            response = page.goto(url, wait_until="load")
            if response and not response.ok:
                raise ValueError(f"Page returned HTTP {response.status}.")
            png, report = capture_render(
                page, full_page=args.full_page, ready=args.ready, stable=args.stable,
                scroll_into_view=args.scroll_into_view, controls=args.control,
            )
            browser.close()
    except Error as exc:
        raise ValueError(f"Chromium capture failed: {exc}") from exc
    args.output.write_bytes(png)
    return {**report, "output": str(args.output), "viewport_css_px": [args.width, args.height],
            "device_scale_factor": 1, "full_page": args.full_page, "theme": args.theme,
            "chromium_version": chromium_version, "platform": sys.platform}


def frames(args) -> dict:
    if not args.source.is_file():
        raise ValueError("Supply a local video file.")
    times = args.at or [0.0]
    if any(not math.isfinite(second) or second < 0 for second in times):
        raise ValueError("Frame times must be finite, non-negative seconds.")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise ValueError("Frame extraction requires ffmpeg on PATH.")
    if args.output.exists():
        raise ValueError("Choose a new output directory for the extracted frames.")
    extracted = []
    with tempfile.TemporaryDirectory(dir=args.output.parent) as work:
        folder = Path(work) / "frames"
        folder.mkdir()
        for index, second in enumerate(times, 1):
            name = f"frame-{index:03}.png"
            result = subprocess.run(
                [ffmpeg, "-nostdin", "-v", "error", "-protocol_whitelist", "file,pipe",
                 "-ss", str(second), "-i", str(args.source.resolve()),
                 "-map", "0:v:0", "-frames:v", "1", str(folder / name)],
                capture_output=True, text=True, check=False,
            )
            if result.returncode or not (folder / name).is_file():
                raise ValueError(f"No frame at {second:g}s. {result.stderr.strip()}")
            extracted.append({"requested_seconds": second, "file": name})
        folder.rename(args.output)
    return {"directory": str(args.output), "frames": extracted}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect_cmd = commands.add_parser("inspect", help="report image size and sampled opaque colours")
    inspect_cmd.add_argument("source", type=Path)
    inspect_cmd.add_argument("--notes", type=Path, help="write measured facts to a Markdown file")
    inspect_cmd.set_defaults(run=inspect)
    compare_cmd = commands.add_parser("compare", help="compare matching-size images over white")
    compare_cmd.add_argument("reference", type=Path)
    compare_cmd.add_argument("candidate", type=Path)
    compare_cmd.add_argument("--tolerance", type=int, default=0, help="allowed difference per RGB channel (0 to 255)")
    compare_cmd.add_argument("--max-changed", type=float, default=0, help="allowed percentage of changed pixels")
    compare_cmd.add_argument("--diff", type=Path, help="write a PNG highlighting changed pixels")
    compare_cmd.set_defaults(run=compare)
    capture_cmd = commands.add_parser("capture", help="render a local HTML file or capture a supplied URL")
    capture_cmd.add_argument("source")
    capture_cmd.add_argument("output", type=Path, help="output PNG")
    capture_cmd.add_argument("--width", type=int, default=1280)
    capture_cmd.add_argument("--height", type=int, default=800)
    capture_cmd.add_argument("--theme", choices=("light", "dark"), default="light")
    capture_cmd.add_argument("--full-page", action="store_true")
    capture_cmd.add_argument("--ready", help="wait for one visible element and check it intersects the capture")
    capture_cmd.add_argument("--scroll-into-view", action="store_true",
                             help="scroll the --ready element into view before taking screenshots")
    capture_cmd.add_argument("--control", nargs=3, action="append", metavar=("SELECTOR", "ROLE", "NAME"),
                             help="verify one control's role and exact accessible name, repeatable")
    capture_cmd.add_argument("--stable", action="store_true",
                             help="require two consecutive matching captures after --ready")
    capture_cmd.add_argument("--browser", help="use an existing Chromium executable")
    capture_cmd.set_defaults(run=capture)
    frames_cmd = commands.add_parser("frames", help="extract PNGs at requested times in a recording")
    frames_cmd.add_argument("source", type=Path)
    frames_cmd.add_argument("output", type=Path, help="new directory for frames")
    frames_cmd.add_argument("--at", action="append", type=float, help="time in seconds, repeat for more frames")
    frames_cmd.set_defaults(run=frames)
    args = parser.parse_args()
    try:
        result = args.run(args)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"visual: {exc}\n")
    print(json.dumps(result))
    return 1 if result.get("passes") is False else 0


if __name__ == "__main__":
    sys.exit(main())
