# Page checks

| Surface | What to inspect |
| --- | --- |
| Landing page | Follow each primary link. Match its label to the destination and the claim above it to supplied evidence. Remove a section if it repeats another without helping the decision. |
| Dashboard | Recompute totals and rates with the selected filter and time window. Check loading, empty and partial-data states. Label the units and axes. Can a reader reach the same conclusion from the chart's text alternative? |
| Search or table | Test a long name, multiple pages, zero matches and a search that fails. Return from a result and check the previous filter and position. |
| Form | Submit a valid and an invalid entry. Check the resulting message, retained values and focus. |
| Theme | Inspect text, icons, focus, selection, charts and disabled controls in each supported theme. |
| Motion | Trigger the interaction with reduced motion enabled. Keep progress, completion and errors visible. |

## Load and interaction

Reserve image dimensions to prevent layout shifts. Check the request waterfall
before lazy-loading a prominent image. For an interaction delay, record the
interaction and identify the long task before changing component code.

Core Web Vitals use the 75th percentile of real visits. Good thresholds are
LCP at or below 2.5 seconds, INP at or below 200 milliseconds and CLS at or
below 0.1. Report a lab measurement with its device and method. Use field
data where available to assess the experience of visitors.
[Web Vitals](https://web.dev/articles/vitals)

## Sources

The [ONS visualisation principles](https://service-manual.ons.gov.uk/data-visualisation/guidance/principles)
and [W3C examples for charts](https://www.w3.org/WAI/tutorials/images/complex/)
cover the reader's question and how to convey the comparison in text.

The review categories draw on Miqdad Badjuber's anti-slop UI skill and its
web-quality references adapted from Addy Osmani. Examples and checks here
are written for Hooman.
[Upstream UI skill](https://github.com/miqdadbadjuber/anti-slop/tree/aff9f88931fd0b168d4d350e6a94c17cd9682c7e/skills/antislop-ui)
