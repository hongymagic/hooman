# Skill review

Reviewers given only Hooman's skill names and paths made the expected
choice in all 24 cases. The 4.1.0 writing tools missed a changed quantity
in a button's accessible name. The screenshot stayed identical. Hooman 4.2.0
keeps the seven skill names and adds checks for what a reader can learn
from an interface.

## Methods

On 20 December 2026 we compared the seven shared skills and the separate
ChatGPT preview skill with public guidance, popular skills and the
[4.1.0 source](https://github.com/hongymagic/hooman/tree/v4.1.0).
We tested selection separately from task results, following the Agent Skills
guides to [triggering](https://agentskills.io/skill-creation/optimizing-descriptions)
and [output evaluation](https://agentskills.io/skill-creation/evaluating-skills).

The value of a skill varies with the work and the tools. On 87 tasks,
[SkillsBench](https://arxiv.org/abs/2602.12670v4) found an average gain
of 16.6 percentage points with curated skills. In a study of 98 public
engineering skills, [SWE-Skills-Bench](https://arxiv.org/abs/2603.15401v2)
reported a change from 76.6% to 76.9%. Neither result estimates the
effect of Hooman.

## Results

### Skill selection

The [Agent Skills specification](https://agentskills.io/specification)
requires a name and description. The host decides what a model sees.
[Codex CLI](https://learn.chatgpt.com/docs/build-skills) lists names and
locations by default from 0.176.0. [Claude Code](https://code.claude.com/docs/en/skills)
can drop descriptions to fit its context budget.

We added 12 requests to the original 12. Four of the 24 need ordinary
engineering tools. Three fresh reviewer sessions saw the names and paths,
and another three also saw descriptions. Each received the same requests
in one batch with the scoring key withheld. All six scored 24/24 on
[first choice](harness-research.md#selection-cases). The exercise asks for
a selection from a short list. It cannot measure automatic invocation
among competing plugins or completion of the task.

### Report comprehension

The delivery example in [hooman-ui](../skills/hooman-ui/SKILL.md) came
from a test in which the on-time count rose from 8 to 12 while the rate
fell from 80% to 60%. All three drafts using the 4.1.0 UI skill gave the correct rates.
None explicitly described both directions in the proposed screen copy.
Three drafts with no skill and three with a general reminder added to the
skill also omitted that comparison.

We then tried a narrower instruction. When a count and rate move in
opposite directions, state both changes on screen. The
[second brief](https://github.com/hongymagic/hooman/blob/v4.2.0/docs/evals/reservations.txt) reverses the directions.
Give only that brief and the version of the UI skill under test to a
fresh reviewer. Keep the scoring table out of the prompt.

| Check on the reservations panel | 4.1.0 | 4.2.0 |
| --- | ---: | ---: |
| Gives both rates, 60% and 80% | 3/3 | 3/3 |
| States that collections fell while the rate rose | 2/3 | 3/3 |
| Shows the six open reservations and accounts for their exclusion | 3/3 | 3/3 |
| Proposes a check of the reader's understanding | 3/3 | 3/3 |

These were short design proposals from one model family. No branch
managers took part. The difference was one draft. For a user study, ask
what changed between August and September without giving away the answer.
The [ONS design guidance](https://service-manual.ons.gov.uk/data-visualisation/guidance/principles)
and [GOV.UK usability testing guide](https://www.gov.uk/service-manual/user-research/using-moderated-usability-testing)
inform that choice. The [ChatGPT skill](https://github.com/hongymagic/hooman/blob/v4.2.0/chatgpt/design-explore/SKILL.md)
now accepts different ways of reading the same report even when none
requires a click.

### Browser checks

In Chromium 161.0.8219.4 a button labelled `Delete` kept every pixel when
its `aria-label` changed from `Delete 1 file` to `Delete 5 files`. A
[role snapshot](https://playwright.dev/python/docs/api/class-locator#locator-aria-snapshot)
showed the changed name. The 4.1.0 comparison found nothing. Version 4.2.0
blocked the changed number and reported the label for review. Labels can
still move between controls, so check each computed name in the browser.

At a width of 320 CSS pixels we applied the [WCAG text spacing settings](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html)
to a single-line error in a fixed-height box. The message needed 48 pixels
in a 24-pixel box. The page stayed 320 pixels wide. Automatic height
restored the second line. The mobile skill now checks spacing and enlarged
text separately from horizontal overflow.

## Discussion

The [skills.sh leaderboard](https://www.skills.sh/) ranks
[installs recorded by its CLI](https://www.skills.sh/docs/faq).
The figures below are rounded readings on 20 December 2026. They say
nothing about repeat use or how often a skill succeeds.

| Skill | Installs | Implication for Hooman |
| --- | ---: | --- |
| [agent-browser](https://www.skills.sh/vercel-labs/agent-browser/agent-browser) | 2.2M | Pair screenshots with role and name checks. |
| [design-mobile-apps](https://www.skills.sh/designed-by-ai/skills/design-mobile-apps) | 2.1M | This integrates a hosted design service. Keep responsive checks usable locally. |
| [frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) | 1.3M | Review the rendered hierarchy against the product brief. |
| [prototype](https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/prototype/UI.md) | 1.2M | Compare alternatives in the surrounding product context. Keep writes local to the preview. |
| [web-design-guidelines](https://raw.githubusercontent.com/vercel-labs/agent-skills/main/skills/web-design-guidelines/SKILL.md) | 1.0M | Keep references local and identify the source revision. |
| [skill-creator](https://www.skills.sh/anthropics/skills/skill-creator) | 469K | Compare results with an earlier version on the same requests. |
| [copy-editing](https://www.skills.sh/coreyhaines31/marketingskills/copy-editing) | 188K | Limit a point edit to the requested passage. |
| [doc-coauthoring](https://www.skills.sh/anthropics/skills/doc-coauthoring) | 116K | Ask a fresh reader to reconstruct the commitments from the revision. |
| [accessibility](https://www.skills.sh/addyosmani/web-quality-skills/accessibility) | 84K | Recheck keyboard behaviour and the rendered state after a fix. |

The [upstream comparison](https://github.com/miqdadbadjuber/anti-slop/compare/aff9f88931fd0b168d4d350e6a94c17cd9682c7e...b55523b626725130996c0b8955fead742b43d0fc)
covered nine commits since Hooman's original source. Two changes apply
directly. Verify the actual result of an [export or filter](https://github.com/miqdadbadjuber/anti-slop/commit/823aa67efe896817bc6699769dd778f0dea04059).
Keep lasting constraints when trimming [edit history in comments](https://github.com/miqdadbadjuber/anti-slop/commit/37bbd153a9b41714acf04772ed0b6cb20660a234).
A stub still needs a separate finding. Verify that [public documentation](https://go.dev/doc/comment)
remains attached to its declaration.

[WCAG 2.2](https://www.w3.org/TR/WCAG22/) remains the W3C Recommendation.
[WCAG 3](https://www.w3.org/TR/wcag-3.0/) is a working draft.
[WCAG-EM 2.0](https://www.w3.org/TR/wcag-em-2/) is a Group Note on
evaluating products. The accessibility skill uses it for broader audits
and keeps individual findings tied to the tested state.

For regression checks, the [capture helper](../skills/hooman-visual/references/tools.md)
can now wait for matching screenshots and document widths after the
requested state appears. [Playwright](https://playwright.dev/docs/test-snapshots)
uses consecutive screenshots for visual baselines. A late update can
still arrive after two matching samples.
