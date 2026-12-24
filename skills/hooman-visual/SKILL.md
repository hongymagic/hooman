---
name: hooman-visual
description: Use supplied screenshots, video recordings, an authorised page or local render to document a design, implement the user's reference or verify a visual regression with matched captures.
license: MIT
---

# Visual references

Establish the requested output. A design note records observed decisions and
unknowns. An implementation uses the reference within the requested product
and preserves its working interactions. A regression review compares two
renders of the same state. When the brief asks for inspiration, identify
the observed design choice and implement it with the project's own assets
and components.

## Source material

- **Screenshot.** Record image dimensions, crop and visible state. Device
  pixels alone do not establish the CSS viewport or physical device. For
  several captures, identify repeated content and gaps before describing
  the page's length.
- **Recording.** Note the time of each meaningful state change. Extract a
  frame before and after a transition. Watch the original to judge motion,
  timing and focus. A single frame cannot show how a control behaves.
- **Live page or local HTML.** Capture the requested view in a fresh browser
  context. Record the URL or file, viewport, theme and state. Use the
  product's own fixture to reach a signed-in state when authorised.
  If a page needs credentials or an interaction the helper cannot supply,
  use the authorised browser session or a supplied screenshot.

## Design or implementation

For a design note, describe the main task, content order, alignment, measured
gaps, text hierarchy, colour roles and visible states. Give the measured
value and its unit. A colour sample may come from an image, border or text.
Assign it a role only after inspecting its position. Record unknown font
families, breakpoints, hidden content and transitions as open questions.
Use the project's existing `DESIGN.md` format where one exists.

For implementation, identify the owned components, assets and content that
satisfy those observations. Build the visible task with real controls. Check
how it behaves at other widths using the product's requirements or additional
references. Leave unobserved details identified as implementation decisions.

## Verification

The [visual tools](references/tools.md) can inspect a raster, extract video
frames, capture a page and compare two images. Run the commands needed for
the requested input. Match the browser, platform, viewport, theme, device
scale factor, fonts, data and scroll position before comparing renders.
For a regression check, use `--stable` with a unique `--ready` selector
for the item under review. Check its position and the fraction captured.
Even a full-page image can omit a row in a scrolling list. If the task
requires that row in view, use `--scroll-into-view` on both versions.
Keep the original position when testing what appears before scrolling.

Record any allowed tolerance with its reason. Inspect changed regions for
their effect on the task. For a working interface, use `--control` to check
each important control by a stable selector, expected role and accessible
name. A button can still look like `Save` after its accessible name
changes to `Delete`. Report the reference, state, viewport, measured
difference and any remaining gap. A pixel match at one width covers
that capture only.
