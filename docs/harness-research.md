# Agent harness research

Reviewed 12 December 2026 for the Hooman suite rebuild. The
[20 December review](skill-review.md) adds a test with skill names alone
and checks how readers interpret a report. The original design
choices were what every session should read, how a host selects a specialist,
and what evidence lets a second person check the result.

## Instruction files

In February 2026 OpenAI described a Codex project that replaced a large
instruction file with a short index into versioned repository documents.
Its September follow-up recommends trimming skill descriptions and loading
references only when the current task needs them. Hooman's root guide
therefore contains the repository-specific commands and archive contract.
The installed router holds the specialist map. Individual jobs can start
directly in the relevant skill. [OpenAI, 11 February](https://openai.com/index/harness-engineering/)
and [OpenAI Developers, 11 September](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)

Codex discovers project instructions along the path to its working directory.
Claude Code added support for `AGENTS.md` on 18 September 2026. Whether
Claude also reads it alongside a `CLAUDE.md` depends on the host setting.
This checkout keeps the shared instructions in `AGENTS.md`
and uses a one-line import in `CLAUDE.md`. That gives hosts
which read only the Claude entry point the same maintenance commands.
[Codex instruction discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md),
[Anthropic changelog](https://claude.com/changelog/claude-code-reads-agents-md)
and [Claude Code project memory](https://code.claude.com/docs/en/memory)

Vercel reported that a small documentation index in `AGENTS.md` beat its
optional skill on its Next.js 16 tasks. That experiment covered APIs that
the model had to look up. Hooman uses sample requests
to measure whether the skill descriptions distinguish an interface change,
a wording change and unrelated backend work. [Vercel, 27 January](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)

## Verification

Anthropic's March frontend experiment gave a separate evaluator explicit
criteria. Its December engineering article describes building evaluation
cases from examples of the actual work and checking them against expected
outcomes. In Hooman, a UI review follows a real flow, a contrast check
records the colours and threshold, and a visual comparison uses a specified
state and viewport. A second reviewer can work from the brief and artefact
when taste or interpretation affects the decision.
[Anthropic, 24 March](https://www.anthropic.com/research/harness-design-long-running-apps)
and [Anthropic, 7 December](https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents)

Both vendors test skill selection separately from output quality. OpenAI
also inspects the execution trace to establish what an agent actually ran.
For Hooman, routing a contrast question to `hooman-accessibility` is one
check. Comparing the result with the 4.5:1 normal-text threshold is another.
[OpenAI skill evaluations](https://developers.openai.com/blog/eval-skills)
and [Anthropic skill evaluations](https://claude.com/resources/articles/improving-skill-creator-test-measure-and-refine-agent-skills)

## Selection cases

From the repository root, print the public catalogue and 24 requests.
Give only the first command's output to a fresh session. Save its JSON
answer as `full.json`. Repeat with the second command in a separate session
and save its answer as `names.json`. The scorer prints each disagreement
and exits non-zero for an incorrect selection.

```sh
python3 scripts/evaluate_routing.py prompts
python3 scripts/evaluate_routing.py prompts --names-only
python3 scripts/evaluate_routing.py score full.json
python3 scripts/evaluate_routing.py score names.json
```

The cases include a mixed sign-up review, a reply to a pull request comment,
and a backend service called `mobile`. Four requests should use ordinary
engineering tools. The exercise measures the model's first choice with
and without descriptions. Actual host invocation, helper execution and user-visible
results require separate checks.

On 12 December 2026, a fresh Codex reviewer chose the expected skill or
ordinary tooling for all twelve original requests. It received only the printed
catalogue and prompts. As controls, changing one answer scored 11/12 and
removing one answer caused the scorer to reject the submission.

## Interface review case

Give a fresh reviewer the router and the [profile form](../tests/fixtures/profile.html)
with this brief. “Can someone change their display name from a 390px-wide
phone using a keyboard, and trust what the form tells them?” Keep this
report out of the brief. The form deliberately retains its defects so the
same review can be repeated.

On 12 December 2026, an independent reviewer followed the router and the
mobile, accessibility and writing skills. In Chromium 160 at 390 × 844 CSS
pixels, it changed Robin to Riley and submitted using the keyboard. The
form said “Changes saved.” Reopening it restored Robin. The reviewer also
measured 46 CSS pixels of horizontal overflow and a 4.4781:1 contrast ratio
for the 14px hint on white, just below the 4.5:1 minimum. The Save button
remained visible and keyboard reachable. The writing checker passed all
four strings, including the false confirmation.

This run exercised a single form in Chromium. It did not measure screen
reader speech, a physical phone's on-screen keyboard or skill quality
across other interfaces.

## Upstream coverage

| anti-slop area | Hooman implementation | Evidence to inspect |
| --- | --- | --- |
| Core | `hooman` coordinates work across domains and supports build and review requests | Scope, acceptance condition and observed result |
| Copywriting | `human-writing` retains the writing checker and source comparison | Changed claims, source facts and justified advisories |
| UI | `hooman-ui` works from the product brief and existing components | A real interaction and its states |
| Accessibility | `hooman-accessibility` covers keyboard use, semantics and measured contrast | Focus sequence, accessible name, colour pair and threshold |
| Mobile layout | `hooman-mobile` covers reflow, touch, zoom and keyboard obstruction | Viewport, orientation and the affected task |
| Pixel reference | `hooman-visual` uses supplied references for implementation or design notes | Source dimensions, state and a comparable render |
| Code | `hooman-comments` edits or reviews source comments | Diff, retained contracts and relevant executable checks |

Hooman keeps the author's spelling and documented product conventions.
Upstream's numbered rules, fixed reporting format and visual scoring
scales informed the review criteria. Here a narrow edit can be delivered
with one observation, and the release packages retain a standalone writing
skill. [Pinned anti-slop source](https://github.com/miqdadbadjuber/anti-slop/tree/aff9f88931fd0b168d4d350e6a94c17cd9682c7e)
