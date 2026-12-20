# Visual tools

Run these commands from the installed skill directory. The helpers write JSON
to stdout. Use a working directory for intermediate images and keep the
requested output with the project. Use Python 3.12 or later. `inspect` and
`compare` require Pillow, `capture` requires Playwright and Chromium, and
`frames` requires ffmpeg on PATH. Install only the dependencies needed for
the chosen operation in your project environment.

```sh
python3 -m pip install Pillow
python3 -m pip install playwright
python3 -m playwright install chromium
```

## Measurements

```sh
python3 scripts/visual.py inspect reference.png --notes measurements.md
```

The result gives oriented image dimensions and the eight most common opaque
colours from a sample up to 160 by 160 pixels. Thin lines and small text can
fall between samples. The optional Markdown file contains the measured facts.
Inspect the actual image to complete the design note.

## Video frames

```sh
python3 scripts/visual.py frames checkout.mp4 frames --at 0.5 --at 2.0
```

Give a new output directory and one timestamp in seconds per state. The helper
writes numbered PNGs from the first video stream and reports each requested
time. A time outside the recording is an input error.

## Browser captures

```sh
python3 scripts/visual.py capture ./index.html local.png --width 390 --height 844
python3 scripts/visual.py capture http://localhost:8000/ demo.png --ready main --theme dark
python3 scripts/visual.py capture ./index.html result.png --ready 'main[data-state=loaded]' --stable
```

The browser starts a fresh context at one device pixel per CSS pixel. The
result records theme, viewport and document width. Use the width difference
to investigate horizontal overflow. Use `--full-page` for the entire page or
`--browser PATH` to select an installed Chromium executable. The helper asks
for reduced motion and disables animations during the capture. For motion
or keyboard behaviour, exercise the page separately.

By default the helper takes one screenshot. For a regression check, choose
a `--ready` selector that appears when the intended data is visible. An
empty `main` can appear while results are still loading. With `--stable`,
the helper waits for the selector and takes up to six screenshots. It
allows five seconds per screenshot and waits 100 ms between attempts.
Two consecutive PNGs and document widths must match. The helper checks
the selector after each sample. If it disappears or the samples never
match, capture exits 2 and leaves the output path untouched.

Check the reported screenshot count, Chromium version and platform for
both captures. Matching samples only describe that interval. A delayed
update can still change the page later.

## Image comparison

```sh
python3 scripts/visual.py compare reference.png local.png --diff changes.png
python3 scripts/visual.py compare reference.png local.png --tolerance 2 --max-changed 0.1
```

Both images must have the same dimensions. The helper composites transparency
on white and counts a pixel once if any RGB channel differs by more than
`--tolerance` (0 to 255). Pink pixels in the optional PNG show those
differences. The default is exact comparison. `--max-changed` gives the
permitted percentage of changed pixels. Exit 0 meets the limit, 1 exceeds it
or reports different dimensions, and 2 indicates an input or tool error.
