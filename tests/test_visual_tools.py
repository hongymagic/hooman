from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock

SKILLS = Path(__file__).resolve().parents[1] / "skills"
CONTRAST = SKILLS / "hooman-accessibility/scripts/contrast.py"
VISUAL = SKILLS / "hooman-visual/scripts/visual.py"
sys.path.insert(0, str(VISUAL.parent))
import visual  # noqa: E402 - exercise the capture loop without a browser


def run(script, *arguments, input_text=None):
    return subprocess.run(
        [sys.executable, str(script), *map(str, arguments)],
        input=input_text, capture_output=True, text=True, check=False, timeout=45,
    )


class ContrastTests(unittest.TestCase):
    def test_stateless_mcp_discovery_and_direct_calls(self):
        version = "io.modelcontextprotocol/protocolVersion"
        capabilities = "io.modelcontextprotocol/clientCapabilities"
        meta = {version: "2026-07-28", capabilities: {}}
        tool = {"name": "check_contrast", "arguments": {"foreground": "#777", "background": "#fff"}}
        requests = [
            ("tools/call", {"_meta": meta, **tool}),
            ("server/discover", {"_meta": meta}),
            ("tools/list", {"_meta": meta}),
            ("tools/list", {"_meta": {**meta, version: "unknown"}}),
            ("server/discover", {"_meta": {version: "2026-07-28"}}),
            ("tools/list", {}),
            ("tools/call", {"_meta": meta, "name": tool["name"], "arguments": {}}),
            ("tools/list", {"_meta": meta}),
        ]
        stream = "".join(
            json.dumps({"jsonrpc": "2.0", "id": i, "method": method, "params": params}) + "\n"
            for i, (method, params) in enumerate(requests)
        )
        result = run(CONTRAST, "--mcp", input_text=stream)
        self.assertEqual(result.returncode, 0, result.stderr)
        replies = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([r["id"] for r in replies], list(range(len(requests))))
        for i in (0, 1, 2, 6, 7):
            response = replies[i]["result"]
            self.assertEqual(response["resultType"], "complete")
            self.assertEqual(response["_meta"]["io.modelcontextprotocol/serverInfo"]["name"], "hooman-contrast")
        for i in (1, 2):
            self.assertGreaterEqual(replies[i]["result"]["ttlMs"], 0)
            self.assertIn(replies[i]["result"]["cacheScope"], ("private", "public"))
        measurement = replies[0]["result"]
        self.assertEqual(measurement["structuredContent"], json.loads(measurement["content"][0]["text"]))
        self.assertFalse(measurement["structuredContent"]["passes"])
        self.assertFalse(measurement.get("isError"))
        self.assertIn("2026-07-28", replies[1]["result"]["supportedVersions"])
        self.assertIn("tools", replies[1]["result"]["capabilities"])
        self.assertTrue(replies[2]["result"]["tools"][0]["annotations"]["readOnlyHint"])
        self.assertEqual(replies[3]["error"]["code"], -32022)
        self.assertEqual(replies[3]["error"]["data"]["requested"], "unknown")
        self.assertEqual(replies[3]["error"]["data"]["supported"], replies[1]["result"]["supportedVersions"])
        for i in (4, 5):
            self.assertEqual(replies[i]["error"]["code"], -32602)
        self.assertTrue(replies[6]["result"]["isError"])
        self.assertEqual(replies[7]["result"], replies[2]["result"])

    def test_threshold_uses_the_unrounded_ratio_for_the_selected_context(self):
        result = run(CONTRAST, "#587e78", "fff")
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report["passes"])
        self.assertLess(report["ratio"], 4.5)
        self.assertEqual(round(report["ratio"], 2), 4.50)
        for context in ("large", "ui"):
            with self.subTest(context=context):
                alternate = run(CONTRAST, "#fff", "587e78", "--context", context)
                self.assertEqual(alternate.returncode, 0, alternate.stderr)
                self.assertEqual(json.loads(alternate.stdout)["ratio"], report["ratio"])
        self.assertEqual(run(CONTRAST, "#ffffff80", "#fff").returncode, 2)

    def test_mcp_handshake_call_and_error_recovery(self):
        requests = [
            {"id": 1, "method": "initialize", "params": {
                "protocolVersion": "2025-03-26", "capabilities": {},
                "clientInfo": {"name": "fixture", "version": "1"},
            }},
            {"method": "notifications/initialized"},
            {"id": 2, "method": "tools/list"},
            {"id": 3, "method": "tools/call", "params": {
                "name": "check_contrast", "arguments": {"foreground": "#323"},
            }},
            {"id": 4, "method": "tools/call", "params": {
                "name": "check_contrast", "arguments": {"foreground": "#323", "background": "#fff"},
            }},
            {"id": 5, "method": "unknown"},
        ]
        stream = "\n".join(json.dumps({"jsonrpc": "2.0", **request}) for request in requests)
        result = run(CONTRAST, "--mcp", input_text=stream + "\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        answers = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([item["id"] for item in answers], [1, 2, 3, 4, 5])
        self.assertEqual(answers[0]["result"]["protocolVersion"], "2025-03-26")
        self.assertEqual(answers[1]["result"]["tools"][0]["name"], "check_contrast")
        self.assertTrue(answers[2]["result"]["isError"])
        self.assertEqual(json.loads(answers[3]["result"]["content"][0]["text"]),
                         json.loads(run(CONTRAST, "#323", "#fff").stdout))
        self.assertEqual(answers[4]["error"]["code"], -32601)


class VisualTests(unittest.TestCase):
    def test_stable_capture_requires_a_ready_selector(self):
        with tempfile.TemporaryDirectory() as folder:
            result = run(VISUAL, "capture", VISUAL, Path(folder) / "unused.png", "--stable")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--stable requires --ready", result.stderr)

    def test_scrolling_requires_a_ready_selector(self):
        result = run(VISUAL, "capture", VISUAL, "unused.png", "--scroll-into-view")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--scroll-into-view requires --ready", result.stderr)

    def test_stable_capture_requires_consecutive_matches_including_width(self):
        page = Mock()
        marker = page.locator.return_value
        marker.is_visible.return_value = True
        marker.evaluate.return_value = {"fraction": 1}
        page.screenshot.side_effect = [b"a", b"b", b"a", b"a", b"a"]
        page.evaluate.side_effect = [320, 320, 320, 480, 480]
        png, report = visual.capture_render(page, full_page=False, ready="#loaded", stable=True)
        self.assertEqual(png, b"a")
        self.assertEqual(report["document_width_css_px"], 480)
        self.assertEqual(report["screenshots"], 5)

    def test_matching_pixels_still_require_stable_target_coverage(self):
        page = Mock()
        page.screenshot.return_value = b"a"
        page.evaluate.return_value = 320
        marker = page.locator.return_value
        marker.evaluate.side_effect = [{"fraction": 0.25}, {"fraction": 1}, {"fraction": 1}]
        _, report = visual.capture_render(page, full_page=False, ready="#balance", stable=True)
        self.assertEqual(report["screenshots"], 3)
        self.assertEqual(report["ready"]["fraction"], 1)
        marker.scroll_into_view_if_needed.assert_not_called()

    def test_stable_capture_stops_on_changing_pixels_or_lost_state(self):
        page = Mock()
        page.locator.return_value.is_visible.return_value = True
        page.locator.return_value.evaluate.return_value = {"fraction": 1}
        page.screenshot.side_effect = [b"a", b"b"] * 3
        page.evaluate.return_value = 320
        with self.assertRaisesRegex(ValueError, "6 screenshots"):
            visual.capture_render(page, full_page=False, ready="#loaded", stable=True)
        self.assertEqual(page.screenshot.call_count, 6)
        page.screenshot.side_effect = [b"a", b"a"]
        page.locator.return_value.is_visible.side_effect = [True, False]
        with self.assertRaisesRegex(ValueError, "no longer visible"):
            visual.capture_render(page, full_page=False, ready="#loaded", stable=True)

    @unittest.skipUnless(find_spec("PIL"), "visual raster extra requires Pillow")
    def test_image_measurements_threshold_and_dimension_mismatch(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            reference, candidate, diff = (root / name for name in ("ref.png", "new.png", "diff.png"))
            raster = Image.new("RGB", (10, 10), (0, 0, 0))
            raster.save(reference)
            measured = run(VISUAL, "inspect", reference, "--notes", root / "notes.md")
            self.assertEqual(measured.returncode, 0, measured.stderr)
            self.assertEqual(json.loads(measured.stdout)["palette"], [{"hex": "#000000", "samples": 100}])
            self.assertIn("10 × 10", (root / "notes.md").read_text(encoding="utf-8"))
            raster.putpixel((0, 1), (0, 2, 0))
            raster.save(candidate)
            exact = run(VISUAL, "compare", reference, candidate, "--diff", diff)
            self.assertEqual(exact.returncode, 1, exact.stderr)
            self.assertEqual(json.loads(exact.stdout)["changed_percent"], 1.0)
            with Image.open(diff) as delta:
                self.assertNotEqual(delta.getpixel((0, 1)), delta.getpixel((1, 1)))
            self.assertEqual(run(VISUAL, "compare", reference, candidate, "--tolerance", 2).returncode, 0)
            self.assertEqual(run(VISUAL, "compare", reference, candidate, "--max-changed", 1).returncode, 0)
            self.assertEqual(run(VISUAL, "compare", reference, candidate, "--diff", reference).returncode, 2)
            Image.new("RGB", (9, 10)).save(candidate)
            mismatch = run(VISUAL, "compare", reference, candidate)
            self.assertEqual(mismatch.returncode, 1)
            self.assertEqual(json.loads(mismatch.stdout)["reason"], "different dimensions")

    @unittest.skipUnless(shutil.which("ffmpeg"), "video extra requires ffmpeg")
    def test_video_timestamps_and_incomplete_extraction(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            movie = root / "states.mkv"
            subprocess.run(
                ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=32x20:r=2",
                 "-t", "1", "-c:v", "ffv1", str(movie)], check=True, timeout=30,
            )
            output = root / "selected"
            selected = run(VISUAL, "frames", movie, output, "--at", "0", "--at", "0.5")
            self.assertEqual(selected.returncode, 0, selected.stderr)
            self.assertEqual(sorted(path.name for path in output.iterdir()), ["frame-001.png", "frame-002.png"])
            self.assertEqual((output / "frame-002.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
            missing = run(VISUAL, "frames", movie, root / "incomplete", "--at", "0", "--at", "2")
            self.assertEqual(missing.returncode, 2)
            self.assertFalse((root / "incomplete").exists())


@unittest.skipUnless(find_spec("playwright"), "browser extra requires Playwright")
class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            cls.chromium = Path(playwright.chromium.executable_path)
        if not cls.chromium.is_file():
            raise unittest.SkipTest("Playwright Chromium is unavailable")

    def test_full_page_preserves_nested_clipping_until_explicit_scroll(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source, output = root / "invoice.html", root / "balance.png"
            source.write_text(
                '<!doctype html><style>body{margin:0}section{overflow:auto;height:96px}'
                'p{height:32px;margin:0}</style><section><div style="height:240px"></div>'
                '<p id="balance">Balance $25</p></section>', encoding="utf-8",
            )
            output.write_bytes(b"prior")
            args = ("capture", source, output, "--width", 320, "--height", 240,
                    "--browser", self.chromium, "--full-page", "--stable", "--ready", "#balance")
            clipped = run(VISUAL, *args)
            self.assertEqual(clipped.returncode, 2, clipped.stdout)
            self.assertIn("outside the capture", clipped.stderr)
            self.assertEqual(output.read_bytes(), b"prior")
            shown = run(VISUAL, *args, "--scroll-into-view")
            self.assertEqual(shown.returncode, 0, shown.stderr)
            report = json.loads(shown.stdout)
            self.assertEqual(report["ready"]["fraction"], 1)
            self.assertTrue(report["ready"]["scroll_into_view"])
            self.assertTrue(output.read_bytes().startswith(b"\x89PNG"))

    def test_capture_area_and_control_identity_in_chromium(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=self.chromium)
            page = browser.new_page(viewport={"width": 320, "height": 240})
            page.set_content(
                '<!doctype html><style>body{margin:0}button{height:40px;display:block}</style>'
                '<div style="height:220px"></div><span hidden id=price>Pay $25</span>'
                '<button id=pay aria-labelledby=price>Pay</button>'
                '<button id=later aria-label="Pay $52">Pay</button>'
            )
            _, sample = visual.capture_render(page, full_page=False, ready="#pay", stable=False)
            self.assertAlmostEqual(sample["ready"]["fraction"], 0.5)
            with self.assertRaisesRegex(ValueError, "outside the capture"):
                visual.capture_render(page, full_page=False, ready="#later", stable=False)
            controls = [("#pay", "button", "Pay $25"), ("#later", "button", "Pay $52")]

            def capture():
                return visual.capture_render(page, full_page=True, ready="#later",
                                             stable=True, controls=controls)

            png, report = capture()
            self.assertEqual(report["ready"]["fraction"], 1)
            page.locator("#price").evaluate("el => el.textContent = 'Pay $52'")
            page.locator("#later").evaluate("el => el.setAttribute('aria-label', 'Pay $25')")
            self.assertEqual(page.screenshot(full_page=True), png)
            with self.assertRaisesRegex(ValueError, r"(?s)#pay.*#later"):
                capture()
            browser.close()

    def test_control_assertion_rejects_a_wrong_name_role_or_ambiguous_selector(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source, output = root / "pay.html", root / "pay.png"
            source.write_text(
                '<!doctype html><button id=now aria-label="Pay $25">Pay</button>'
                '<button id=later aria-label="Pay $52">Pay</button>', encoding="utf-8",
            )
            args = ("capture", source, output, "--browser", self.chromium,
                    "--ready", "#now", "--stable", "--control")
            for selector, role, name in (
                ("#now", "button", "Pay $52"), ("#now", "link", "Pay $25"),
                ("button", "button", "Pay $25"), ("#now", "button", "Pay"),
            ):
                with self.subTest(selector=selector, role=role, name=name):
                    result = run(VISUAL, *args, selector, role, name)
                    self.assertEqual(result.returncode, 2, result.stdout)
                    self.assertIn(selector, result.stderr)
                    self.assertFalse(output.exists())
            valid = run(VISUAL, *args, "#now", "button", "Pay $25",
                        "--control", "#later", "button", "Pay $52")
            self.assertEqual(valid.returncode, 0, valid.stderr)
            self.assertEqual(json.loads(valid.stdout)["verified_controls"], ["#now", "#later"])

    def test_delayed_http_result_matches_static_local_capture(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "index.html"
            source.write_text(
                '<!doctype html><style>html{background:#367}body{margin:0;width:400px}</style>'
                '<main>Calendar</main>', encoding="utf-8",
            )
            def capture(target, path, *options):
                return run(VISUAL, "capture", target, path, "--width", 320, "--height", 240,
                           "--browser", self.chromium, *options)
            local = capture(source, root / "local.png", "--ready", "main")
            self.assertEqual(local.returncode, 0, local.stderr)
            self.assertEqual(json.loads(local.stdout)["document_width_css_px"], 400)
            self.assertEqual(json.loads(local.stdout)["screenshots"], 1)
            source.write_text(
                '<!doctype html><style>html{background:#367}body{margin:0}</style>'
                '<main>Loading</main><script>setTimeout(() => {'
                'document.body.style.width = "400px";'
                'document.body.innerHTML = "<main data-state=loaded>Calendar</main>";'
                '}, 250)</script>', encoding="utf-8",
            )
            with ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=root)) as server:
                thread = threading.Thread(target=server.serve_forever)
                thread.start()
                try:
                    live = capture(f"http://127.0.0.1:{server.server_port}/", root / "live.png",
                                   "--ready", "main[data-state=loaded]", "--stable")
                    self.assertEqual(live.returncode, 0, live.stderr)
                    report = json.loads(live.stdout)
                    self.assertEqual(report["screenshots"], 2)
                    self.assertEqual(report["document_width_css_px"], 400)
                    self.assertTrue(report["chromium_version"])
                    self.assertEqual(report["platform"], sys.platform)
                finally:
                    server.shutdown()
                    thread.join()
            self.assertEqual((root / "local.png").read_bytes(), (root / "live.png").read_bytes())


if __name__ == "__main__":
    unittest.main()
