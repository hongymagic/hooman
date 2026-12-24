# Component checks

| Component | Try this | Expected evidence |
| --- | --- | --- |
| Link or button | Reach it with Tab and activate it with its native keys. Inspect its role and accessible name. | The name identifies the target or action in context. Activation produces the same result as a pointer. |
| Form field | Inspect its label, enter an invalid value, submit and correct it. | The field has a persistent accessible name. The error identifies the field and explains the correction. |
| Sign-in | Try a password manager and paste a complete one-time code, including into segmented inputs. | Each authentication step offers a way through without relying on memory or transcription, subject to the [exceptions in 3.3.8](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html). |
| Multi-step form | Use the same address for shipping and billing. | The site fills in the earlier entry or offers it for selection, unless an [exception in 3.3.7](https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html) applies. Browser autofill alone is insufficient. |
| Dialog | Open it with the keyboard, traverse the controls in both directions and dismiss it. | The dialog has a name. Focus enters it, remains inside while modal and returns to an appropriate control. |
| Tabs | Try the arrow keys and Tab with the tablist focused. | Selection, focus and the displayed panel follow the component's activation model. |
| Async update | Trigger a save, failure and retry. Listen to the result. | Assistive technology can perceive the outcome without focus jumping on every update. |
| Drag interaction | Complete the action with a keyboard and with single-pointer clicks or taps. | An alternative is available wherever dragging is optional for the task. |
| Focus indicator | Follow focus across a sticky toolbar, a scroll region and a modal. | The active item is visible and distinguishable. |
| Icon, image or chart | Inspect its role, name and text alternative. Hide a decorative icon from the accessibility tree. | Information and actions remain understandable, including states distinguished by colour. |

For repeated actions, identify each control by its record or a stable ID
before inspecting its role and computed name. Two `Pay` buttons can exchange
amounts while the screen looks identical. Follow `aria-labelledby` references
in order, including [hidden label text](https://www.w3.org/WAI/ARIA/apg/practices/names-and-descriptions/).
When the visual helper is available, repeat `--control SELECTOR ROLE NAME`
for each target. Check which record the action affects in a safe fixture.

Prefer the native element that already supports the action. For a custom
widget, test the actual keyboard interaction and accessibility tree against
the pattern used in the product. [ARIA Authoring Practices patterns](https://www.w3.org/WAI/ARIA/apg/patterns/)

The review categories draw on Miqdad Badjuber's anti-slop accessibility skill
and its web-quality references adapted from Addy Osmani. Examples here are
written for Hooman.
[Upstream accessibility skill](https://github.com/miqdadbadjuber/anti-slop/tree/aff9f88931fd0b168d4d350e6a94c17cd9682c7e/skills/antislop-human)
