# Hooman

Hooman is a plugin for agents that assess decisions, write English prose,
build and review interfaces and maintain code comments. Its eight skills
can be used together or installed individually.

## Skills

| Skill | Use it for |
| --- | --- |
| [hooman](skills/hooman/SKILL.md) | A task spanning several of the areas below |
| [hooman-thinking](skills/hooman-thinking/SKILL.md) | Testing a conclusion against the evidence or choosing between alternatives |
| [human-writing](skills/human-writing/SKILL.md) | Prose, product claims, interface strings and edits that must preserve facts |
| [hooman-ui](skills/hooman-ui/SKILL.md) | Component choice, report comprehension, visual hierarchy and interaction states |
| [hooman-accessibility](skills/hooman-accessibility/SKILL.md) | Keyboard operation, accessible names, focus and colour contrast |
| [hooman-mobile](skills/hooman-mobile/SKILL.md) | Reflow, touch, zoom, virtual keyboards and orientation changes |
| [hooman-visual](skills/hooman-visual/SKILL.md) | Visual references, viewport measurements, design notes and render comparisons |
| [hooman-comments](skills/hooman-comments/SKILL.md) | Comments and docstrings, including caller contracts and tool directives |

For a single job, name the specialist directly. For a mixed review, give
`hooman` a user task such as “Check that I can finish signing up on a phone
using the keyboard.” The review should identify the affected step, the
observed behaviour and any checks the reviewer could not run.

## Decision support

Use `hooman-thinking` when you want advice on a choice. A small question
can take a sentence. A costly commitment calls for a comparison you can
check. For example, “Should we migrate our platform to Kubernetes?” might
get this answer.

> Keep the current service for now, assuming it meets your recovery target.
> A shared deployment process could justify a move if teams spend much of
> their time maintaining separate release tools. Improving the existing
> process may solve that problem with less work for the on-call team.
>
> Try one service in a test environment. Rehearse a failed release on both
> platforms and time the rollback. Compare hosting charges and staff hours
> over the same period, including the cost of running both during the move.
> Reconsider if the trial meets the recovery target and the savings cover
> migration and ongoing support.

If the decision is settled, ask `human-writing` to turn the reasons into
a decision record. For a recommendation and a brief for the board, start
with `hooman`.

## Design exploration in ChatGPT

The optional [design-explore](https://github.com/hongymagic/hooman/blob/main/chatgpt/design-explore/SKILL.md) skill puts
three ways to finish the same task in one interactive preview. Try a flow,
switch to another and come back without losing your place. For example,
ask ChatGPT to compare how students could retry a missed maths question.

> @design-explore Show me three ways to review a mistake. Use the same
> question and previous answer. Let me try each on a tablet before I choose.

Install it separately using the [ChatGPT instructions](docs/installation.md#chatgpt).

## Installation

Hooman 4.4.0 builds the plugin and three standalone skills,
`hooman-thinking`, `human-writing` and `design-explore`. Each standalone
ZIP works on its own. [Published releases](https://github.com/hongymagic/hooman/releases)
include SHA-256 checksums.

To install the published plugin in Codex or Claude Code, use the commands
for that host. The marketplace reads the default branch. For an exact
release, download the versioned ZIP and verify its checksum.

```sh
# Codex
codex plugin marketplace add hongymagic/hooman
codex plugin add hooman@hooman

# Claude Code
claude plugin marketplace add hongymagic/hooman
claude plugin install hooman@hooman
```

From the checkout, install selected skills into a project with Node.js:

```sh
node cli/hooman.mjs install --host codex --project /path/to/project --skill hooman-thinking
```

Claude Code can load the suite for one session from the repository root:

```sh
claude --plugin-dir .
```

Build all four ZIPs with Python 3.12 or newer. Their checksums are in
`dist/SHA256SUMS`.

```sh
python3 scripts/package.py
```

The [installation guide](docs/installation.md) covers host profiles, scope,
updates, removal and instruction files.

## Writing tools

The checker reports phrasing and structure. The comparison reports changed
figures, payment periods, names, links, quotations, button captions,
accessible labels and simple message fields such as `{count}`. Changing
`Pay $25` to `Pay $52` on a submit input changes a protected figure.
Changing `$25/month` to `$25/year` calls for review and fails `--strict`.
Both tools work locally with the Python standard library. The optional
second-model editor uses an installed, signed-in Codex or Claude CLI.

```sh
python3 skills/human-writing/scripts/check.py README.md
python3 skills/human-writing/scripts/check.py strings.txt --profile interface
python3 skills/human-writing/scripts/compare.py draft.md revised.md
python3 skills/human-writing/scripts/compare.py facts.txt draft.md --brief
python3 skills/human-writing/scripts/cleanse.py draft.md --writer openai --prompt-only
```

A checker pass means the text has no blocking finding. Factual accuracy,
preservation of meaning and the author's voice still need a reading. The
existing `human-writing/scripts/` commands also work from a source checkout.
See the [checker](skills/human-writing/references/checker.md),
[comparison](skills/human-writing/references/fidelity.md) and
[second-model guide](skills/human-writing/references/second-pass.md).

## Interface tools

Check a text and background colour from the command line. A contrast result
applies to the supplied pair and text size. Test the rendered interface for
keyboard access, usable names and focus.

```sh
python3 skills/hooman-accessibility/scripts/contrast.py '#202124' '#ffffff' --context text
python3 skills/hooman-visual/scripts/visual.py --help
```

The contrast helper also accepts stdio MCP requests. The visual helper uses
Pillow for raster measurements, Playwright with Chromium for browser captures,
and ffmpeg for recording frames. The visual skill lists the inputs and
prerequisites for each operation. For visual regression checks,
[`capture --stable`](skills/hooman-visual/references/tools.md#browser-captures)
requires a unique `--ready` selector. It checks how much of the target
appears in the capture and waits for two matching samples. A full-page
image can still miss a row in a scrolling list. Use `--scroll-into-view`
when the task calls for that row. Use `--control SELECTOR ROLE NAME` to
check an accessible name on the intended control even if the pixels match.

## Evidence and verification

The [harness research](docs/harness-research.md) compares current model
guidance and host discovery rules. It explains how to repeat the routing,
decision, writing and browser exercises. The [December skill review](docs/skill-review.md)
covers report comprehension and changes that screenshots miss.
The [writing evidence](docs/evidence.md) and [validation notes](docs/validation.md)
record the corpora, measured effects and limitations of the writing tools.

```sh
python3 scripts/verify.py
python3 scripts/evaluate_routing.py prompts
python3 scripts/evaluate_behaviour.py prompts hooman-thinking
```

The [release guide](docs/releases.md) describes the archive checks and
publication process.

## Credits

The original seven skill areas follow Miqdad Badjuber’s anti-slop plugin.
[Upstream source and licence](THIRD_PARTY_NOTICES.md)

The 2.0 rule catalogue followed a study of three MIT-licensed skills:
[blader/humanizer](https://github.com/blader/humanizer),
[hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) and
[conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing).
No text was copied from them.

The catalogue also draws on Wikipedia's
[Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing),
[tropes.fyi](https://tropes.fyi/directory), [sloptells](https://sloptells.com/)
and Simon Willison's
[LLM cliché highlighter](https://tools.simonwillison.net/llm-cliche-highlighter).
Calibration uses the
[HAP-E corpus](https://huggingface.co/datasets/browndw/human-ai-parallel-corpus)
by Reinhart and colleagues. The exemplars are credited in
[exemplars.md](skills/human-writing/references/exemplars.md).

## Licence

[MIT](LICENSE).
