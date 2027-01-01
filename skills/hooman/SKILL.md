---
name: hooman
description: Coordinate tasks spanning multiple Hooman skills, such as assessing a proposal and drafting a brief, or reviewing layout, copy and accessibility together.
license: MIT
---

# Hooman

Start with the task a person should be able to finish. For a report, that
can be a question they need to answer. Use the brief and available evidence
to resolve uncertainty. Ask only if the answer would materially change the
work. State assumptions that affect the result.

## Select the work

| The request concerns | Skill |
| --- | --- |
| Whether a conclusion follows from the evidence, a proposal is sound or a choice is worth its costs | `hooman-thinking` |
| English prose, product claims, interface strings, or an edit that must keep its facts | `human-writing` |
| Visual hierarchy, components, interaction states or product identity | `hooman-ui` |
| Keyboard operation, semantics, accessible names, focus or contrast | `hooman-accessibility` |
| Reflow, zoom, touch, virtual keyboards or narrow viewports | `hooman-mobile` |
| Measurements or comparisons from screenshots, recordings or a live reference | `hooman-visual` |
| Comments and docstrings inside source files | `hooman-comments` |

Read the matching installed skill when its part of the request begins.
Use `hooman-thinking` when the decision itself is open. For a decision
record, assess the options first if asked to recommend one. If the user
has already decided, use `human-writing` to record their reasons. Keep
routine requests direct and leave specialist choices such as colour
contrast to the relevant skill.

For a layout review on a phone, start with mobile. Add accessibility
when a finding depends on keyboard or assistive technology.
Pure backend and test-infrastructure work usually needs the repository's
own engineering guidance. With a partial install,
identify any missing specialist only if it affects the requested work.

## Build or review

For an existing interface, inspect the nearest working screen, the product
vocabulary and the applicable project instructions. Take visual direction
from the brief, a design system or a supplied `DESIGN.md`. If a screen
offers an action, check understanding and completion separately.

For a build, name the outcome and how to observe it before changing the
work. Design choices should serve a particular reader or action. Use the
product's actual content to choose the layout. A badge can communicate a
real status. A decorative badge above a heading can usually be removed.
Keep customer counts, testimonials, prices and benefits traceable to their
source. Use a sample value only where the brief calls for sample data.

For a review, leave the artefact intact. Give the strongest finding first
with its location, the effect on the reader and the evidence. A control labelled
`Save` needs more than a screenshot showing the button. Try the action,
reopen the item and check whether the change persisted. Use an appropriate
fixture or local environment for actions that change state.

## Verification

Choose checks that can distinguish success from a plausible failure. For
a menu repair, open it from the keyboard, select an item, close it and
inspect focus. For a copy edit, compare the output with the source. For
a visual comparison, name the viewport and the state in both captures.
Report a failed or unavailable check alongside the claim it affects.

A narrow change needs only its result and supporting observation. For a
multi-part build, keep a short account of the flow, checks run, remaining
failures and decisions the owner needs to make. If work crosses sessions,
leave the next reviewer the artefact location, the acceptance condition and
the last observed result. Where an independent reviewer is available and
judgement matters, give them the brief and finished artefact to assess.
