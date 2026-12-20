---
name: design-explore
description: Compare distinct ways to complete the same task in one interactive ChatGPT preview. Use for clickable UI alternatives, competing UX flows or a design playground before choosing an implementation. Leave single-screen fixes, audits and production builds to their usual workflows.
---

# Explore interface options

Give the user a working comparison they can try in the conversation.

## Frame the decision

Identify the person, the task and an observable finish. Use the brief and
any supplied screens, product language, design tokens or components. Ask
only if missing context would change the comparison. State material
assumptions briefly. Use the same realistic sample records, permissions,
business rules and starting state throughout. Keep private data out of the
demo and simulate writes locally.

Choose three directions unless the user gives a count. Give each a short
name that describes how it works. Change where the person starts, what
they see first or how they make a decision. Keep the visual language
consistent unless the user wants to compare styles. If the same clicks in
the same order solve every version of an interactive flow, revisit the
alternatives. For a read-only report, compare how people answer a question.
A table, a trend line and an annotated summary can support different ways
of reading the same evidence without adding clicks.

For example, someone moving an appointment could pick a date on a calendar,
choose from the next available times or specify when they are free. Use the
same appointment and available slots. Each flow must let them confirm a new
time and see what changed.

## Make the comparison playable

Use a single in-chat interactive preview with named variants. Prefer the
host's variant picker when available. Otherwise build one self-contained
HTML or React preview with a keyboard-accessible switcher. Show one design
at a time unless the user requests a side-by-side comparison. Keep the
switcher outside the product. Preserve each option's progress independently
and let the user repeat the task from the same starting point.

Make every visible action work or remove it. Include the result and a
realistic recovery path. Model empty, loading and error states where they
affect the decision. Use readable labels, visible focus and touch targets
that fit a phone. Check narrow, tablet and desktop layouts where relevant.

If the host cannot render an interactive preview, provide a runnable,
self-contained alternative and explain how to open it. In a repository,
use an isolated local example and existing components where practical.
Keep production routes, dependencies and data unchanged during exploration.
Use an external canvas, hosted site or shared link only when requested.

If the user requests Product Design for visual concepts, use it for that
stage. Carry the chosen direction into a working preview. A static image
can show hierarchy, but it cannot demonstrate interaction. Use available
Hooman specialists for specific checks. The comparison must also work
with this skill alone.

## Help the user choose

For a report, check the answer against the underlying records in each
variant. If a count rises while its rate falls, make both changes clear.
Check what the reader can infer and which records the comparison excludes.
For an action, try each primary path and its recovery using the same scenario. Switch
away and back to check isolation. Test keyboard operation and look for
clipping at the requested sizes. Distinguish observed behaviour from
predictions and say which checks you could not run.

Recommend one direction against the user's goal. Give the strongest
trade-off for each and one observation that would change the choice.
For example, compare how often people pick an unsuitable time when their
preferred day is full. Never invent user research or timings.

Keep the options available for revision. Apply follow-up feedback to the
named option and preserve the others. Wait for a choice before integrating
unless the user has delegated the decision and requested implementation.
Carry the selected behaviour, edge cases and acceptance checks into that
handoff. A preference alone does not authorise deployment.
