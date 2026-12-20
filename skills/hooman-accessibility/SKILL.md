---
name: hooman-accessibility
description: Check accessibility of an interface or component, including colour contrast, keyboard and focus behaviour, accessible names, status messages and forms. Use for an accessibility review or an identified barrier.
license: MIT
---

# Accessibility

Choose a task and complete it with the input or assistive technology under
review. Record the component, state, expected behaviour and observed result.
Test the changed path again after fixing a barrier. State which browser and
assistive technology you used. An accessibility tree helps inspect names
and roles. Screen-reader announcements need a screen-reader check.

For a whole-product audit, agree on the scope and WCAG version and level.
Sample representative views, then follow complete processes, including
error recovery. List the environments, exclusions and untested states.
A sample alone cannot establish conformance across a product.
[WCAG-EM 2.0](https://www.w3.org/TR/wcag-em-2/)

## Contrast

Read the rendered foreground and adjacent background in each relevant state
and theme. The local checker accepts two opaque sRGB colours as three- or
six-digit hex values. For translucency, gradients, photographs or overlays,
measure the rendered pair at the weakest relevant point. For text, sample
the full foreground colour and avoid anti-aliased edge pixels.

Run from the skill directory, or use its absolute path.

```sh
python3 scripts/contrast.py '#222' '#fff'
python3 scripts/contrast.py '#777' '#fff' --context large
python3 scripts/contrast.py '#767676' '#fff' --context ui
```

The output includes the raw ratio, applicable minimum and verdict. Exit 0
meets the selected threshold, 1 falls below it and 2 indicates invalid
input. For tools that support MCP, `python3 scripts/contrast.py --mcp`
serves `check_contrast` on standard input and output. The tool accepts
`foreground`, `background` and optional `context`. Python 3.12 or later
is sufficient for both entry points.

Normal text needs 4.5:1 at AA. Large text needs 3:1 from 18 pt regular
(24 CSS px) or 14 pt bold (about 18.7 CSS px), or an equivalent size
for the script. Use the UI context for visual information required to
identify an interactive control, its state or a meaningful graphical object.
Check adjacent colours at 3:1 and consider the criterion's exceptions.
[Text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
and [non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)

## Behaviour

Follow [the component checks](references/component-checks.md) for the controls
the task uses. State the observed barrier and its effect before suggesting
a repair. Keep a passing measurement tied to the colour pair, state and
context that were tested. Report remaining manual checks separately.
