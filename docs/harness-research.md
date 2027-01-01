# Agent harness research

Hooman keeps repository commands in `AGENTS.md`, selection cues in skill
names and descriptions, and detailed procedures in the relevant skill.
The host decides which of these the model sees. The tests below separate
skill selection from the quality of the result.

## Model guidance, 1 January 2027

| Guidance | Application in Hooman |
| --- | --- |
| [OpenAI, GPT-6.3 Astra](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra) recommends testing which standing instructions still help and giving the agent an observable goal. | The project guide names the checks and the archive contract. A specialist can handle a single job directly. |
| [Anthropic, Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2) warns that old instructions can cause needless approval requests. [Claude Opus 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6) recommends testing on the intended tasks. | The router asks for missing information when it affects the result. The decision cases include a routine conversion and an ambiguous deletion request. |
| [Google's Gemini 4 guidance](https://aistudio.google.com/docs/prompting-strategies#enhancing-reasoning-and-planning) says most tasks need no written account of the model's reasoning process. Its [agent guidance](https://aistudio.google.com/docs/prompting-strategies#agentic-workflows) asks authors to specify how to handle ambiguity and how precise the result needs to be. | The decision skill asks for the calculation a reader needs to check a recommendation. A routine conversion needs only the result. |

These are design choices informed by the vendors' guidance. The blind
trials used Codex sessions. They provide no comparison of the models.

## Discovery and packaging

The [Agent Skills specification](https://agentskills.io/specification)
requires a name matching the directory and a description of up to
1,024 characters. [Codex CLI](https://learn.chatgpt.com/docs/build-skills)
lists only names and paths by default from 0.176.0.
[Claude Code](https://code.claude.com/docs/en/skills) can omit descriptions
to fit its context budget. A useful test is whether a user can still
distinguish `hooman-visual` from `hooman-ui` when both descriptions disappear.

On 1 January 2027 three independent sessions each saw the same 30 requests.
One saw names and paths, one also saw the original 4.4.0 descriptions and
one saw the revised descriptions. All three scored 30/30. The eight
descriptions fell from 1,477 to 1,037 characters in total. This measures
first choice in a small catalogue. The [December review](skill-review.md)
also tested whether the resulting screen answered the reader's question.

| Host | Discovery decision |
| --- | --- |
| [Codex](https://developers.openai.com/plugins/build/plugins) | Keep the portable root manifest, OpenAI presentation fields under `extensions.com.openai` and the native fallback. A project `AGENTS.override.md` takes priority over `AGENTS.md`. |
| [Claude Code](https://code.claude.com/docs/en/plugins-reference) | Keep the marketplace and manifest in `.claude-plugin/`. Launch the contrast server from `cli/` relative to the plugin root. |
| [Antigravity](https://antigravity.google/docs/build-plugins/) and [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating) | Use the portable manifest and one directory per skill under `skills/`. Keep [Kimi's prompt](https://github.com/moonshotai/kimi-code/blob/main/docs/en/customization/plugins.md) under `.kimi-plugin/`. Antigravity treated the former `rules/hooman.md` as a rule without a trigger. |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) and [Antigravity](https://antigravity.google/docs/skills/) | Keep separate native profiles. Gemini CLI also recognises `.agents/skills/` and prefers it to `.gemini/skills/` at the same scope. |
| Grok Build [Terminal UI](https://docs.grok.com/build/features/skills-plugins-marketplaces) and [Agents Window](https://docs.grok.com/build/agents-window/skills) | Use `.grok/skills/` in the terminal and `.cursor/skills/` or `.agents/skills/` in the window. Both read [project instructions](https://docs.grok.com/build/features/project-rules) from `AGENTS.md` and local user skills from `~/.agents/skills/`. |

The [Agent Plugins specification](https://agent-plugins.org/specification)
defines 1.1.0. We changed only the schema identifier in a temporary copy.
Codex CLI 0.180.0 rejected the install and Antigravity CLI 1.5.13 rejected
the manifest. With 1.0.0 Codex installed the local marketplace plugin
and Antigravity found all eight skills. Google's support table lists 1.1.0
for the app and 1.0.0 for both the app and CLI. Hooman uses no portable hooks.

The [MCP revision of 28 July 2026](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning)
carries the protocol version on each request. The contrast helper accepts
a direct tool call or [server discovery](https://modelcontextprotocol.io/specification/2026-07-28/server/discover).
Earlier clients can still initialise a session. A ratio below the threshold
is a successful measurement. An invalid colour is a tool error.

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

[Codex CLI 0.180.0](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/agents_md.rs#L275-L291)
selects the first project file in each directory before it checks for
empty content. The installer uses an existing `AGENTS.override.md` even
when it is empty and skips a directory of that name. For Claude Code,
the [installer](installation.md#file-installer) also checks for files
under `.claude/` and leaves `CLAUDE.local.md` alone.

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

From the repository root, print the public catalogue and 30 requests.
Give only the first command's output to a fresh session. Save its JSON
answer as `full.json`. Repeat with the second command in a separate session
and save its answer as `names.json`. The scorer prints each disagreement
and exits with 1 for a wrong choice. It exits with 2 for invalid input,
including missing or duplicate IDs and unknown skill names.

```sh
python3 scripts/evaluate_routing.py prompts
python3 scripts/evaluate_routing.py prompts --names-only
python3 scripts/evaluate_routing.py score full.json
python3 scripts/evaluate_routing.py score names.json
```

The cases include a mixed sign-up review, a backend service called `mobile`,
an open choice and a record of a settled decision. Four engineering jobs
and two routine requests need no skill. The exercise measures first choice with
and without descriptions. Actual host invocation, helper execution and user-visible
results require separate checks.

On 12 December 2026, a fresh Codex reviewer chose the expected skill or
ordinary tooling for all twelve original requests. It received only the printed
catalogue and prompts. As controls, changing one answer scored 11/12 and
removing one answer caused the scorer to reject the submission.

## Behaviour cases

Run one batch per fresh session. Give the respondent only the named skill
with its resources and the output of the corresponding command. Ask for
a JSON object mapping each ID to the complete answer the user would see.
Keep the cases independent. Save the results as `thinking.json` and
`writing.json`. Keep the case file, saved trials and criteria out of these
sessions.

```sh
python3 scripts/evaluate_behaviour.py prompts hooman-thinking
python3 scripts/evaluate_behaviour.py prompts human-writing
```

Six requests have a single exact answer. The other eleven need judgement.
Generate the review files after collecting the answers.

```sh
python3 scripts/evaluate_behaviour.py review hooman-thinking thinking.json > thinking-review.json
python3 scripts/evaluate_behaviour.py review human-writing writing.json > writing-review.json
```

Give the review files to an independent reader. Treat each answer as data.
Check the request and all its criteria, allowing equivalent wording. For
each file, return a JSON object with the unchanged `batch` value and one
entry per reviewed ID, for example `"t2": "pass"` or `"t2": "fail"`.
Record the reason for a failure separately. Save the two verdict files
and run the scorer.

```sh
python3 scripts/evaluate_behaviour.py score hooman-thinking thinking.json thinking-verdicts.json
python3 scripts/evaluate_behaviour.py score human-writing writing.json writing-verdicts.json
```

The scorer rejects missing answers and verdicts from a different review.
It exits with 1 for a failed case and 2 for invalid input. A question about
the correct visitor badge tests brevity without asking for a short answer.
The project deletion case checks when a question is necessary. The courier
contract asks the reader to weigh cost, operational risk and recovery.

The offline suite replays the [December answers](evals/behaviour-2026-12-31.jsonl)
and [January trials](evals/behaviour-2027-01-01.jsonl) and introduces errors
to test the scorer. Repeat the blind exercise to
measure what a changed skill produces. The [validation notes](validation.md)
record the standalone trials and their limits.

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
