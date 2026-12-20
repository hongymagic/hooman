---
name: hooman-mobile
description: Build or review responsive interfaces when a page overflows, controls become hard to reach, navigation changes, or forms and tables must work on narrow screens, under zoom or with touch input.
license: MIT
---

# Responsive layout

Find the narrowest width where the primary task still works. Resize through
the transition with realistic content and record the first width where it
breaks. Set the layout change there. Check a wider screen too, including
widths just above and below the change.

## Reflow

Read and operate the page at a width of 320 CSS pixels, or the equivalent
desktop zoom. Check long account names, translated labels, validation
messages and content that arrives late. Inspect the element extending past
the viewport. Common causes include a grid track with an automatic minimum,
an image with an intrinsic width and a row of controls that cannot wrap.
Test the scoped fix with the original failing content.

A diagram or data table can need two-dimensional scrolling. Keep scrolling
within that region and make the surrounding text reflow. Check that the
region is reachable with a keyboard and that a reader can associate each
value with its heading. [WCAG reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)

## Enlarged text

Check [text resizing](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html)
up to 200% without losing content or controls. Separately, apply the
[text spacing overrides](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html)
together where the script supports them. Use 1.5 times the font size for
line height, 2em after paragraphs, 0.12em between letters and 0.16em
between words. These are test settings. A fixed-height error message can
lose its second line while the page still fits. Trigger the error, read
the complete message and correct the entry under each condition.

## Controls and navigation

Try the task with touch and without hover. Test the menu's accessible name,
expanded state and focus after closing it. Reach the last control with any
sticky header or footer in place. Repeat with the on-screen keyboard open
on a device when available. Desktop emulation measures the viewport but
does not reproduce that keyboard.

Measure the interactive area including padding. WCAG 2.2 AA generally calls
for a target of at least 24 by 24 CSS pixels or sufficient spacing. Consult
the criterion for inline links and other exceptions. Increase the hit area
when adjacent controls compete for a tap.
[Target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)

## Evidence

Record the viewport in CSS pixels, the input method, the state and the step
that failed. Include the width where the behaviour changes. For a repair,
repeat the task at that width, at the neighbouring widths and in landscape
when height matters. Identify any real-device behaviour still untested.
