# Visual tools

Run these commands from the installed skill directory. The helpers write JSON
to stdout. Use a working directory for intermediate images and keep the
requested output with the project. Use Python 3.12 or later. `inspect` and
`compare` require Pillow, `capture` requires Playwright and Chromium, and
`frames` requires ffmpeg on PATH. Install only the dependencies needed for
the chosen operation in your project environment. For both Python packages
at the versions tested together, use `python3 -m pip install -r requirements.txt`.
Install Chromium again after updating Playwright.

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
result records theme, viewport and document width. A narrow viewport alone
does not emulate a phone's browser or scaling. Use the width difference
to investigate horizontal overflow. Use `--full-page` for the entire page or
`--browser PATH` to select an installed Chromium executable. The helper asks
for reduced motion and disables animations during the capture. For motion
or keyboard behaviour, exercise the page separately.

By default the helper takes one screenshot. Choose a `--ready` selector
that identifies one element in the requested state. An empty `main` can
appear while results are still loading. With `--stable`, the helper waits
for the element and takes up to six screenshots. It allows five seconds
per screenshot and waits 100 ms between attempts. Two consecutive PNGs,
document widths and measurements of the element must match.

### Capture area

```sh
python3 scripts/visual.py capture invoices.html balance.png --ready '#balance' --scroll-into-view --stable
```

`ready.box_css_px` gives the element's left edge, top edge, width and
height relative to the image. `ready.fraction` gives the share of its
box inside the capture after clipping. A value of 1 means the whole box
fits. Check which text appears when the fraction is smaller. An overlay
can still obscure the element. Inspect the image for that separately.

With `--full-page`, the capture extends beyond the viewport. A list with
its own scrollbar still clips its rows. The helper preserves the starting
position unless you request `--scroll-into-view`. That option scrolls the
`--ready` element into view before sampling. Record both states if the
review concerns discoverability.

### Control names

```sh
python3 scripts/visual.py capture checkout.html pay.png --ready '#pay' --stable --control '#pay' button 'Pay $25'
```

Repeat `--control SELECTOR ROLE NAME` for each control. Choose a unique
selector independent of the name, such as the control's ID. Use the same
expected role and name from the task on both captures. The helper checks
the exact name on that element with Playwright after every sample. It
reports both sides of a label swap even if the images match. The result
lists the selectors under `verified_controls`. Test activation and
screen-reader speech separately.

If the ready element disappears or falls entirely outside the capture,
a control check fails or the samples never match, capture exits 2 and
leaves the output path untouched.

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
