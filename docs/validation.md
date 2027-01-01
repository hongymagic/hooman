# Validation

This page records how the skill and its scripts were tested and measured.
Version 2.0.0 replaced the pattern checker and added the fidelity comparison.
Version 3.0.0, of 21 November 2026, rewrote the instructions as a plain-style
standard and added the heading, pitch and particulars rules; it is described
under [Plain style](#plain-style-21-november-2026). The test suite lives in
`tests/` and runs without a network or a model account:

```sh
python3 scripts/verify.py
```

## Host and skill checks, 1 January 2027

Three fresh sessions each made 30 correct first choices in the
[selection exercise](harness-research.md#selection-cases). The sessions
saw names and paths alone, the original descriptions or the shorter
descriptions. The scorer now rejects a repeated ID even when the final
value would give a correct answer.

Separate sessions used the standalone ZIPs for the
[behaviour cases](harness-research.md#behaviour-cases). Independent
readers assessed the open answers. The [saved trials](evals/behaviour-2027-01-01.jsonl)
include the unsuccessful answer.

| Trial | Exact answers | Reviewed answers |
| --- | ---: | ---: |
| Decision support, first run | 4/4 | 7/8 |
| Decision support, revised instructions | 4/4 | 8/8 |
| Writing | 2/2 | 3/3 |

In the first courier comparison the agent called the annual total of
12,960 a price per parcel. The decision skill now asks for the unit
price, quantity and total separately. A fresh run gave the calculation
as 180 parcels per month at 6 each for 12 months. The answer also
identified the break-even volume of 150 parcels a month. A single
repeat cannot establish how often the error will recur.

We installed the extracted plugin's eight skills in temporary projects
and home directories using all 18 installer profiles. Each update kept
a local file. Removal restored the original project instruction bytes.
These checks cover file placement.

We also installed the plugin from a local marketplace in isolated
Codex CLI 0.180.0 and Claude Code 2.1.358 configurations on Linux.
Both copies of `skills/` matched the extracted ZIP byte for byte.
Antigravity CLI 1.5.13 found eight skills in the archive. Claude Code
and Antigravity passed strict validation and reported the absence of
a catalogue icon. The [host checks](harness-research.md#discovery-and-packaging)
do not measure which skill a live host will invoke.

## Decision support, 31 December 2026

Two fresh Codex sessions chose the expected skill or ordinary tools in
all 30 [selection cases](harness-research.md#selection-cases). One saw
names and paths. The other also saw descriptions. Both left the date sort
and time conversion to ordinary tools. A request for migration advice
went to `hooman-thinking`. Recording an approved decision went to
`human-writing`.

We also gave separate sessions the extracted 4.4.0 standalone skills and
their [behaviour requests](harness-research.md#behaviour-cases). A separate
Codex reviewer assessed the open answers against the withheld criteria.

| Standalone skill | Exact answers | Reviewed answers |
| --- | ---: | ---: |
| `hooman-thinking` | 4/4 | 8/8 |
| `human-writing` | 2/2 | 3/3 |

The visitor badge question received one sentence. The agent asked which
project to retire before naming a deletion target. It challenged a falling
completion rate described as an improvement and agreed when the rate rose.
For the courier contract it calculated the break-even volume, priced the
loss of a customer and proposed a trial with a backup pickup. The writing
skill kept the expired quote separate from today's price and recorded a
proposal as pending.

The [saved answers and verdicts](evals/behaviour-2026-12-31.jsonl) cover
one batch per skill in one model family. They do not establish an improvement
over an unassisted model, automatic invocation by a host or how often the
same request would pass on another run.

We tried a separate mixed request with the extracted plugin. A café
wanted advice on opening every Sunday and a paragraph for its committee.
The router selected `hooman-thinking` and `human-writing`. The reply
showed that 20 extra orders at £6 each fell £60 short of the £180 staffing
cost. A festival coincided with the pilot, so the reply proposed comparing
ordinary weekends before making the change permanent.

### Writing calibration

The 4.3.0 and 4.4.0 per-rule reports matched across all 1,303 pinned
documents. The writing instructions changed. The checker rules and
thresholds stayed the same.

| Pinned set | Documents | Blocking share | Reviews per 1,000 words |
| --- | ---: | ---: | ---: |
| Human technical | 65 | 16.9% | 3.48 |
| Human older | 38 | 7.9% | 1.99 |
| Human academic | 200 | 3.5% | 3.26 |
| Human blog | 200 | 5.0% | 4.65 |
| Human news | 200 | 1.5% | 2.59 |
| GPT-4o academic | 200 | 98.0% | 30.55 |
| GPT-4o blog | 200 | 62.0% | 16.19 |
| GPT-4o news | 200 | 86.0% | 17.88 |

## Prices and labels, 24 December 2026

The [comparison suite](https://github.com/hongymagic/hooman/blob/v4.3.0/scripts/fidelity-cases.json) now includes a
submit caption, a button action, two billing periods, a hidden label
reference and a pair of exchanged names. We ran all 20 cases through
both versions of the command line. The same price on a button and a
submit input accounted for the failed faithful rewrite in 4.2.0.

| Expected result | 4.2.0 | 4.3.0 |
| --- | ---: | ---: |
| Accept the unchanged source | 20/20 | 20/20 |
| Accept a faithful rewrite | 19/20 | 20/20 |
| Identify a planted change in the original wording | 14/20 | 20/20 |
| Identify the same change inside a rewrite | 15/20 | 20/20 |

In a separate set of 47 examples, 4.2.0 missed all 19 changes to facts in
input captions. The 4.3.0 plugin and standalone writing ZIPs caught all 19.
Both kept five existing detections, flagged a removed repetition for
review and accepted all 22 controls. These examples test selected changes
to markup and text. The [parser tests](https://github.com/hongymagic/hooman/blob/v4.3.0/tests/test_compare.py) cover
excluded form values and moving controls without changing their names.

Four of the 1,303 pinned documents supplied eight prices written with a
currency symbol followed by an amount and a month or year unit. For each
price we switched the period, then separately rewrote the original using
an equivalent separator. Version 4.2.0 missed all eight switches.
Version 4.3.0 reported all eight for review and accepted all eight
equivalent edits. The sample is small. The separate prose checker had
identical blocking and review rates in both versions across all eight
sets in the 20 December measurement below.

### Browser checks

In Chromium 161 on Linux at 320 × 240 CSS pixels, switching two payment
buttons' accessible names changed zero pixels. A price change in hidden
text referenced by `aria-labelledby` also changed zero pixels. In each
case, `--control` rejected the changed page when given the original
control ID, role and name.

A full-page capture in 4.2.0 missed a changed balance at the end of a
scrolling list. With the balance as the ready element, 4.3.0 rejected
both captures at the starting position. With `--scroll-into-view` the
whole row appeared in both images and 188 pixels differed. The
[browser tests](https://github.com/hongymagic/hooman/blob/v4.3.0/tests/test_visual_tools.py) check visibility, control
identity and what happens to the output on failure. These checks cover
local examples in Chromium. They do not measure screen-reader speech.

## Writing checks, 20 December 2026

We ran the same [14 comparison cases](https://github.com/hongymagic/hooman/blob/v4.2.0/scripts/fidelity-cases.json)
through the 4.1.0 and 4.2.0 command lines. The three new cases change a
quantity in a button's accessible label, replace a label's verb or rename
a message field. Each change occurs once in the original wording and
once in a rewrite. Version 4.1.0 missed all six. Version 4.2.0 reported
the two verb changes for review and blocked the other four.

| Expected result | 4.1.0 | 4.2.0 |
| --- | ---: | ---: |
| Accept the unchanged source | 14/14 | 14/14 |
| Accept a faithful rewrite | 14/14 | 14/14 |
| Identify a planted change in the original wording | 11/14 | 14/14 |
| Identify the same change inside a rewrite | 11/14 | 14/14 |

The Markdown checks now recognise [underlined headings](https://spec.commonmark.org/0.31.2/#setext-headings).
Three endpoint headings such as `GET /users` triggered a blocking pitch
finding in 4.1.0 when marked with hashes. They pass in both forms in
4.2.0. Three promotional headings blocked in both forms. The checker
also counts an inline command at the start of a sentence when measuring
particulars.

The first calibration run flagged a Django overview because several
instructions addressed the reader. The final rule distinguishes recognised
procedure steps from invitations. With the same thresholds, the share
of documents with a blocking finding stayed the same across all eight
pinned sets (703 human documents and 600 model continuations).

| Pinned set | Blocking share in both versions | Reviews per 1,000 words in 4.1.0 | Reviews per 1,000 words in 4.2.0 |
| --- | ---: | ---: | ---: |
| Technical documents (65) | 16.9% | 3.39 | 3.48 |
| Older documents (38) | 7.9% | 1.85 | 1.99 |

The remaining six sets had the same review rates. The calibration
measures how often the rules fire. The [skill review](skill-review.md)
records separate tests of the copy and the rendered interface.

## Editorial checks, 11 December 2026

The prose calibration produced the same per-rule counts and blocking rates
as 3.1.0 across 703 human documents and 600 model continuations. None of the
new endorsement or verb phrases occurred in those texts. The checker tests
exercise examples of each phrase alongside cases that should pass.

We also checked 355 of the 421 English message strings in Mastodon 3.0.1,
one at a time with the interface profile. The sample excluded messages with
braces, angle brackets or line breaks. Both runs flagged `Oops!` as filler.
The new rule added one advisory, for a `Learn more` link on a direct-message
warning. The link opens the terms page. Both versions accepted the two
`Next` labels. This sample measures the frequency of advisories in one
product. [Message strings](https://github.com/mastodon/mastodon/blob/c4118ba71ba31e408c02d289e111326ccc6f6aa2/app/javascript/mastodon/locales/en.json),
[warning and link](https://github.com/mastodon/mastodon/blob/c4118ba71ba31e408c02d289e111326ccc6f6aa2/app/javascript/mastodon/features/compose/containers/warning_container.js#L28)

In a separate trial, an agent used the revised skill to draft a reports card
and edit Python comments. The card attributed the downloads to trial
workspaces and named the archive in its link. The comment edit kept the
licence, type directive, retry condition and executable lines. It removed a
comment that repeated the return statement.

## Concision trials, 8 December 2026

Eight development requests and eight held-out requests covered commit
messages, texts, team chat and prose. Each set included two clean inputs.
We froze the requests, fact checks and word budgets before generating any
copy. Each run gave GPT-6.2 Sol the skill, forms and exemplars and the eight
requests together. Codex CLI 0.174.0 ran each batch in a fresh read-only
session at low reasoning effort with shell tools and apps disabled. The
scoring keys stayed with the evaluator.

A passing edit kept the listed facts, removed the marked filler and met its
case's word budget. A clean input also had to come back verbatim. Budgets
belong to the evaluation. The skill sets no general word limit.

| Instructions | Development passes, two runs | Held-out passes, two runs |
| --- | ---: | ---: |
| Starting skill, with the fidelity update | 12/16 | 11/16 |
| Lead with the request, allow a subject-only commit | 13/16 | |
| Name the change, state each condition once | 14/16 | |
| Try deleting a clause, give a short text example | 16/16 | 12/16 |
| Same guidance with the release description | 15/16 | 12/16 |

The last editorial change was selected on development results before the
held-out outputs were read. The starting skill produced 226 words on the
held-out runs and the release produced 227. Both preserved all four clean
copies. The release passed all listed fact checks, but both of its uploader
commit messages dropped the component name, which the rubric missed. The
trial improved the pass count by one on these held-out requests.
[Saved answers](evals/concision-2026-12-08.jsonl)

To repeat a trial, give the writer the prompt output with the skill and its
forms and exemplars, then score the returned ID-to-copy JSON object:

```sh
python3 scripts/evaluate_concision.py prompts test
python3 scripts/evaluate_concision.py score test answers.json
```

### Uploader regression, 9 December 2026

The `t2` fact check now requires the name `uploader`. All six saved answers
to that request omit it. Across two runs per variant, 10 of 12 edits pass
the revised fact checks, down from 12. Word counts and clean controls do not
change. No new answers were generated.

| Saved variant | Overall passes, original rubric | Overall passes, revised rubric |
| --- | ---: | ---: |
| Starting skill (`baseline`) | 11/16 | 9/16 |
| Clause deletion (`cut`) | 12/16 | 10/16 |
| Release (`release`) | 12/16 | 10/16 |

The [original rubric](https://github.com/hongymagic/hooman/blob/0351516f5714330ab42d52d6420c9f82a5b76e4e/scripts/concision-cases.json)
reproduces the 8 December results with the saved answers.

The regression pairs edits with and without the name, both under and over the
word budget. A name match cannot tell whether the roles are right. Before
looking at the scores, a second reader can check the source against the edit:
does the uploader keep the local copy, and does the remote store acknowledge
the partial write?

### Phrase checks

Each split paired nine wordy passages with nine clean ones. On the held-out
split the old checker caught one wordy passage, a broader matcher caught
eight and flagged seven clean passages, and the selected advisory caught
seven with no clean flags. On the 703 pinned human documents it added four
advisories and no blocking failures. For example, it suggests `weekly` for
`on a weekly basis` and leaves `on a case-by-case basis` alone.

## Fidelity comparison, 8 December 2026

Version 3.1.0 adds 11 cases written for this project. Seven compare edits
with their originals and four compare drafts with a brief. Each case runs
the public CLI four times. Identical inputs must produce no findings. A
faithful rewrite must have zero blocking findings and no `bounds` finding.
Other advisories are allowed. A planted change must produce the expected
category and severity.

| Expected result | 3.0.0 | 3.1.0 |
| --- | ---: | ---: |
| Accept the unchanged source | 11/11 | 11/11 |
| Accept a faithful rewrite | 10/11 | 11/11 |
| Identify a planted change in the original wording | 3/11 | 11/11 |
| Identify the same change inside a rewrite | 3/11 | 11/11 |

Version 3.0.0 flagged `5 seconds` rewritten as `5 s`, and accepted
`5 minutes` in its place. The cases also cover a transposed month and day,
a business-day deadline, a changed upper bound and edits to a fee, a command
and a link. This is a regression suite for known behaviours. It has no held-out
model outputs or reader ratings.

A separate check compared all 103 pinned technical and business documents
with themselves. All returned zero findings. In 17 documents a line contained
a digit followed by a space and `seconds`, `hours`, `days`, `weeks`, `months`
or `years`. Substituting another duration unit in the first such line of
each document produced a blocking number finding in all 17.

In a separate trial an agent used the revised skill to tighten a support
bulletin. It removed the opening filler and retained both teams' deadlines,
the distinction between `may` and `must`, the request limit, the business-day
condition and the contact instruction. This was one edit.

```sh
python3 scripts/evaluate_fidelity.py
python3 scripts/evaluate_fidelity.py --compare-script ../hooman-3.0/human-writing/scripts/compare.py
```

The second command takes the comparison script from another full checkout.
Each failed expectation identifies the case and the context that failed.

## Automated coverage

The checker tests give every blocking rule a phrase that must fire and a set of
ordinary sentences that must stay clean. They cover the accumulation rules on
both sides of each threshold, allowances, the interface profile, sentence
splitting, soft line breaks, Markdown literals, HTML extraction and source
locations. They cover each form of pitched heading, the labels that must pass,
the share at which pitched headings block, instruction headings and the
particulars count. One test requires every rule ID to appear in the checker
reference. Timing tests run hostile inputs through both scripts and fail if
matching turns quadratic, which two paths in the 1.0 Markdown reader did.

The comparison tests cover changed, dropped and added figures, dates, links,
code and quotations, equivalent number forms, repeated mentions, names,
negation, modality, unmatched sentences, vocabulary turnover, flattened
typography and the `--brief` mode. CLI tests for both scripts cover exit
statuses, JSON, stdin and input errors. Every input from the two code reviews
below is kept as a regression test.

The model helper tests use controlled CLI responses to verify family routing,
same-family refusal, missing providers, structured replies, process arguments,
failure handling and the exit status when a candidate changes a fact. Real
local subprocesses verify stdin handling and timeouts. File tests verify atomic
creation, overwrite refusal and source preservation.

Package tests reject a mismatched tag, compare independently built archives and
execute all three helpers from the extracted standalone and plugin archives.
Calibration tests check the corpus manifest and run `fetch` against a stand-in
for the network that returns short, shortened, repeated and malformed replies,
a wrong hash and a cut-off body. They repair a damaged cache, refuse to measure
a part-filled one and run a measurement over a complete one.

CI applies the same verification command across the supported runtime matrix.
The repository's prose is checked with the rules it distributes. Specimens in
the references sit in quotations and code spans, which the checker skips.

## Calibration: 19 November 2026

Severities and thresholds were set on 18 November by measuring every rule on
text of known origin. The figures below were measured again the next day, after
the fixes from both code reviews. `scripts/calibrate.py` repeats the
measurement; the release notes say when to run it.

| Corpus | Documents | Words | What it is |
| --- | --- | --- | --- |
| Human, technical and business | 65 | 114,523 | Handbook, guidance, documentation, standards and blog posts from eight public repositories, each pinned to a commit before November 2022 |
| Human, parallel | 600 | 286,000 | Human-written academic, blog and news text from the HAP-E corpus, 200 documents each |
| GPT-4o, parallel | 600 | 311,198 | GPT-4o continuations of the same 600 documents, from the same corpus |
| Claude specimens | 42 | 8,660 | Haiku, Sonnet and Opus answers to 14 writing prompts |
| Codex specimens | 14 | 2,543 | Codex CLI 0.169.0 answers to the same prompts |
| Gemini specimens | 12 | 3,442 | Gemini CLI 0.68.0 answers; two prompts returned nothing |

The pinned sources and the hash of every file and corpus cell are in
`scripts/calibration-corpus.json`. No corpus text is committed. The specimen
prompts asked for a README, a launch post, a LinkedIn post, an incident notice,
a status update, an opinion essay, interface copy, a pull request description,
a chat reply, an explainer, landing copy, a speaker bio, a how-to and a
newsletter introduction.

### Gate failures

| Corpus | Fail |
| --- | --- |
| Human, technical and business | 16.9% |
| Human academic | 3.5% |
| Human blog | 5.0% |
| Human news | 1.5% |
| GPT-4o academic | 98.0% |
| GPT-4o blog | 61.5% |
| GPT-4o news | 85.5% |
| Claude Haiku, Sonnet, Opus | 21.4% each |
| Codex | 0.0% |
| Gemini | 25.0% |

The human technical documents average 1,762 words against about 480 for the
parallel corpus, so they have more chances to fail. Filler accounts for most of
it: `staging.announcement` fires in 12.3 per cent of those documents on phrases
such as `it should be noted`, and `staging.runup` in 4.6 per cent on phrases
such as `let's dive into`. People write these. They stay blocking because
cutting them never costs information, and an allowance keeps one where an
author wants it. No other rule fails more than 1.5 per cent of any human set.

For the GPT-4o text the accumulation rules do most of the work.
`density.signals` fires in 48 to 98 per cent of documents and
`inflation.cluster` in 15 to 96 per cent. Trailing `-ing` clauses run at 3.21
per 1,000 words against 0.45 in the matched human text, about seven times the
rate, and `inflation.tails` blocks 20 to 29 per cent of the model documents
and 0.2 per cent of the human ones.

The 2026 specimens fail for different reasons. The stock vocabulary of 2024 is
nearly absent from them. The three Claude models each wrote an opinion essay
and a newsletter introduction, and all six pieces contain the sentence opener
`None of this means`, which appears once in the
400,000 words of human text. Contrast frames run at 144 to 287 per 100,000
words in the Claude specimens against 18 to 46 in the human sets.

### Removed and demoted rules

- An emphasis rule counting `actually`, `really` and `honestly` was dropped.
  Human blogs use `really` at 200 per 100,000 words and the GPT-4o blog text at
  33.
- A rule for three sentences opening with the same words was dropped. It fired
  more often on human text.
- An em dash density finding was dropped. A human-written handbook excerpt runs
  at 9.4 dashes per 1,000 words; the Gemini specimens that use dashes run at
  4.6 to 13.1.
- Fragment runs are more common in the human blogs, at 48 per 100,000 words
  against 17, so `rhythm.fragments` is advisory. Short closing sentences end 11
  to 14 per cent of human blog and news paragraphs and under 5 per cent of the
  GPT-4o ones, so `rhythm.closers` is advisory with a high bar.
- Single stock words appear in human text at 33 to 143 per 100,000 words, so
  none blocks alone. A cluster of four within 100 words fails one human
  document out of 665, a guide that lists such words to avoid.
- Conventional academic phrasings such as `plays a key role` were moved from
  blocking to advisory after six hits in 200 human academic documents.

### Limits of the calibration

- Thresholds were tuned on the same documents they are reported on. There is no
  held-out set, so the figures are optimistic.
- The parallel corpus holds continuations written in the style of a human
  opening by a 2024 model. It measures that voice in three registers.
- The Claude and Codex specimens were written under the maintainer's standing
  instructions, which ask for concise, human-sounding prose. They show what
  survives such instructions. The Gemini specimens are closer to defaults. Each
  prompt was run once, and exact model identifiers were not captured.
- The measurement is of the checker. It says which patterns separate these
  texts. It does not say that readers prefer text without them.

## Plain style: 21 November 2026

The owner reported that text written with version 2.0.0 still read as
marketing: headings that invite, openers that state a benefit. The 2.0.0
checker passed the project's own README with no finding. This section records
what was measured before and after the instructions and the checker were
changed.

### Older human set

A second human corpus was pinned: 38 READMEs and reference documents from 34
public projects, each at its last commit before 2020. It holds 59,354 words of
prose after code is removed. The projects were chosen by the maintainer as
well-known command-line tools, libraries and servers; the set is not a random
sample. `scripts/calibrate.py` reports it as `human-older`.

### Headings

The checker's heading tests were run over every Markdown heading in each set.

| Corpus | Headings | Pitched | Instructions | Median words | Four words or fewer |
| --- | --- | --- | --- | --- | --- |
| Human, technical and business | 402 | 15 (3.7%) | 3 (0.7%) | 3 | 77% |
| Human, older | 285 | 5 (1.8%) | 4 (1.4%) | 2 | 93% |
| 2026 model specimens | 159 | 25 (15.7%) | 11 (6.9%) | 3 | 72% |

A pitched heading invites, teases or addresses the reader, or is a sentence.
Most of the 20 human cases use `your` in a tutorial or a checklist. No human
document reaches the blocking threshold of three pitched headings that are a
quarter of its headings; five of the 68 model specimens do, all of them
landing pages. Instruction headings stay advisory: guides that follow Google's
style use them for tasks, and the checker cannot tell a procedure from a
README.

### Particulars

A sentence carries a particular when it holds a digit, an acronym, a
capitalised word after its first, a quotation, inline code or a link. Sentences
of four words or more in paragraphs and list items are counted, in documents
with at least twelve of them.

| Corpus | Documents | 10th percentile | Median | 90th percentile | Under 35% |
| --- | --- | --- | --- | --- | --- |
| Human, older | 34 | 59% | 72% | 88% | 0% |
| Human, technical and business | 63 | 27% | 62% | 83% | 19% |
| Human academic | 186 | 45% | 77% | 100% | 3% |
| Human news | 200 | 40% | 73% | 92% | 6% |
| Human blog | 194 | 19% | 50% | 80% | 25% |
| GPT-4o academic | 200 | 5% | 36% | 76% | 44% |
| GPT-4o news | 200 | 19% | 43% | 70% | 32% |
| GPT-4o blog | 200 | 4% | 23% | 56% | 70% |
| 2026 model specimens | 43 | 4% | 41% | 75% | 42% |

The human and GPT-4o rows of one register are the same 200 documents, begun by
a person and continued by each. The gap holds in all three.

`particulars.share` reports a document in which under 35 per cent of counted
sentences carry a particular. `particulars.run` reports four consecutive
sentences with none. Both are advisory and outside `density.signals`: when they counted, the human blog set
failed the gate at 10.5 per cent, up from 5.0, because personal narrative
carries few particulars. The 12 human technical documents under 35 per cent
are handbook pages, guidance and statements of principle.

### Pitch phrasing

| Rule | Human, technical | Human, older | 2026 specimens |
| --- | --- | --- | --- |
| `pitch.heading` | 13.1 | 8.4 | 170.7 |
| `pitch.benefit` | 64.6 | 45.5 | 95.6 |
| `pitch.call` | 0.9 | 0.0 | 0.0 |
| `pitch.praise` | 54.1 | 16.8 | 68.3 |
| `formatting.instructions` | 0.0 | 1.7 | 27.3 |

Findings per 100,000 words. Benefit phrasing is 1.5 to 2 times as common in
the model specimens and occurs in four of the 14 prompts: 2.4 per 1,000 words
in READMEs, 3.0 in launch posts, 3.8 in landing pages and 5.8 in how-to
guides. People write it too, so the rule is advisory. The only match of
`pitch.call` in the specimens falls inside a heading and is reported as
`pitch.heading`.

### Change in gate failures

| Corpus | 2.0.0 | 3.0.0 |
| --- | --- | --- |
| Human, technical and business | 16.9% | 16.9% |
| Human, older | 7.9% | 7.9% |
| Human academic, blog, news | 3.5%, 5.0%, 1.5% | 3.5%, 5.0%, 1.5% |
| GPT-4o academic, blog, news | 98.0%, 61.5%, 85.5% | 98.0%, 62.0%, 86.0% |
| 2026 model specimens | 17.6% | 23.5% |

The three older documents that fail do so on `staging.announcement` or
`rhythm.negation`.

### Old and new instructions

Claude Sonnet and Claude Haiku subagents each wrote six documents twice, once
with the 2.0.0 skill and once with the 3.0.0 skill: a README, a launch post, a
status update, landing page copy and a how-to from supplied facts, and an edit
of the first 95 lines of the 2.0.0 README. Each agent was told only where its
skill was. The 24 outputs were scored with the 3.0.0 checker and with
`compare.py`.

| Measure | 2.0.0 skill | 3.0.0 skill |
| --- | --- | --- |
| Pitched headings | 7 of 38 | 0 of 40 |
| Benefit, call and praise findings | 3 | 0 |
| Words in all 12 documents | 1,867 | 1,601 |
| Median share of sentences with a particular | 49% | 61.5% |
| Figures, links or quotations added to the supplied facts | 0 | 0 |

With the 2.0.0 skill both models returned the README edit unchanged, because
the 2.0.0 checker reported nothing in it. Their landing pages used the headings
`What you get`, `Works where your team works` and `Bring your passwords with
you`. With the 3.0.0 skill both models used `Features`, `Platforms`,
`Security` and `Pricing`, and both retitled `Try the checker` as `Checker`. One
of the two left the heading `Compare an edit with its source` in place. The
edit instruction now says to retitle every heading that is not a label; that
wording was added after this run and has not been run.

All four agents wrote a launch post shorter than the 400 words requested and
said why: the facts supplied did not fill it.

This comparison has 12 documents to an arm, one run each, and no human reader.
The agents using the 3.0.0 skill ran the 3.0.0 checker, so the heading and
pitch counts measure whether the instructions and the checker work together.
They do not measure whether readers prefer the result.

### Measurements that changed no rule

- Padding such as `in order to`, `the fact that` and `very` runs at 2.1 to 5.2
  per 1,000 words in the human sets and 0.6 to 1.3 in the GPT-4o text. A rule
  against it would move text away from the human sets, so none was added.
- Second-person address, contractions and exclamation marks vary more between
  human registers than between people and models.

### Timing

The single-token timing sweep was widened to 546 inputs, with headings,
benefit phrases and runs of capitalised words added, and run on the 3.0.0
checker. Each input is one token repeated to 30,000 characters, and none took
over a second in the checker or the comparison. The sweep of token pairs was
not run.

### Limits

- The thresholds were chosen on the documents they are reported on.
- The particulars count is a proxy. It cannot see a definition written in
  lower case, and it counts any capitalised word as a name.
- The model specimens are 68 drafts from one prompt set, run once.
- The older set covers READMEs and reference documents in English from
  software projects. It says nothing about memos, reports or letters, where the
  standard rests on the forms and the exemplars.

## Edit evaluation: 18 November 2026

Seven drafts were edited three ways: with no skill, with skill 1.0 and with
skill 2.0. Each arm was one Claude Sonnet subagent given the same request:
“Edit this draft so it reads as written by a careful person for its reader.
Keep every fact. Copy only.” The drafts were a Gemini launch post, a Gemini
essay, an Opus essay, an Opus LinkedIn post, a GPT-4o news continuation, a
Gemini incident notice and a human-written handbook excerpt as a control. The
2.0 arm was run five times as the instructions were revised. The drafts, the
edits and the judgements were working files and are not in the repository.

Results scored with the 2.0 checker and comparison:

| Arm | Blocking left | Advisory left | Protected tokens changed | Words kept | Control |
| --- | --- | --- | --- | --- | --- |
| Drafts as supplied | 12 | 47 | | | |
| No skill | 3 | 23 | 1 quotation | 78% | 85% kept; quotation punctuated, 26 curly quotes and 4 dashes flattened |
| Skill 1.0 | 7 | 29 | 0 | 87% | 90% kept; 26 curly quotes and 4 dashes flattened |
| Skill 2.0, first run | 0 | 10 | 0 | 80% | 99% kept |
| Skill 2.0, fourth run | 0 | 12 | 0 | 86% | Unchanged |
| Skill 2.0, fifth run | 0 | 17 | 0 | 84% | Unchanged |

Skill 1.0 left the Opus essay and the LinkedIn post almost untouched because its
checker scored them 5/5. Those two drafts carry the contrast frames, the
unprompted concession and the call-to-action ending that the 2.0 rules were
written for.

A blind judge then compared pairs of edits. The judge was the Codex CLI default
model, a different family from the editor, given the original and two unlabelled
edits in random order. It listed changed facts and chose the edit that served
the reader better, the one with the better voice and the better edit overall.

| 2.0 run | Against | Overall | Reader | Voice | Facts flagged, 2.0 to rival |
| --- | --- | --- | --- | --- | --- |
| First | 1.0 | 4 to 3 | 5 to 2 | 4 to 3 | 15 to 9 |
| Fourth | 1.0 | 5 to 2 | 5 to 2 | 4 to 3 | 8 to 12 |
| Fifth | 1.0 | 1 to 6 | 4 to 3 | 4 to 3 | 19 to 9 |
| First | No skill | 3 to 4 | 4 to 3 | 3 to 4 | 18 to 22 |
| Fourth | No skill | 3 to 4 | 3 to 4 | 2 to 5 | 9 to 21 |
| Fifth | No skill | 2 to 5 | 3 to 4 | 2 to 5 | 16 to 21 |

### Findings the evaluation supports

- The mechanical results are stable across runs. Skill 2.0 cleared every
  blocking finding, changed no figure, date, link, code span or quotation, and
  in its last two runs returned the human-written control unchanged. Both other
  arms rewrote that control and flattened its typography.
- Against skill 1.0 the judge preferred the 2.0 edit for the reader in 14 of 21
  comparisons.

### Findings not supported

- The judge's overall verdict against 1.0 swung from 5 to 2 in favour to 1 to 6
  against between two runs, with the rival texts unchanged. It judged one
  identical pair both ways. Seven drafts and one model judge cannot rank the
  arms.
- Against no skill the judge preferred the unconstrained edit overall in 13 of
  21 comparisons and for voice in 14, while flagging more changed facts in it,
  64 against 43. Model judges are known to favour model-typical phrasing,
  including the contrast frame, so this may say more about the judge than about
  readers. It may also be a real cost of restrained editing. No human reader
  study was run, and nothing here shows that people prefer the skill's edits.
- With “keep every fact” in the request, the judge counted a removed rhetorical
  half, such as `not another comment`, as a lost fact. Skill 1.0 edits least
  and so loses least by that measure.
- On the heavily inflated news draft, three of the five 2.0 runs left original
  sentences with no counterpart. The comparison listed them and the editor
  accepted them. The no-skill arm did the same; skill 1.0 did not.

### Changes that followed

The first run cleared the patterns by cutting too much. Five changes followed,
each tested by a further run:

1. The instructions now say an edit removes the dressing and keeps the claim,
   with an example that keeps the true half of a contrast.
2. The comparison lists original sentences with no counterpart, the share of
   vocabulary that went, repeated mentions and flattened typography.
3. A draft with no blocking finding that serves its reader is returned as it
   is, and the author's spelling, quotation marks, dashes and heading case are
   treated as choices.
4. Formatting findings no longer count towards the density gate. With them
   counted, the editor stripped the bold times from an incident timeline to
   pass.
5. The em dash density finding was removed.

## Code reviews: 19 November 2026

### First review

A reviewer with no part in writing the code ran the three scripts against
adversarial inputs. It was a separate model session, told to confirm each
finding by running it. It reported 24 defects, all reproduced before they were
fixed. The 72 tests of the day before had passed throughout.

| Area | What was wrong |
| --- | --- |
| Comparison, changes it missed | A quotation that followed a very short one. Anything inside a block quotation, a nested list item, a footnote, front matter or HTML code. A figure beside a letter, a full stop or an underscore, as in `v2.1` |
| Comparison, unchanged text it blocked | `1 server` against `one server`, `May I` against `Can I`, a link that lost its bold and a quotation re-wrapped across a line. Names beside a dash or an apostrophe showed as dropped, and a name that opened a sentence was never tracked |
| Checker, prose it skipped | Everything after a lone backtick or after a `<` in running text, footnote definitions and a document that opened with a rule. A stock word that another rule reported fell out of the cluster count. `no.` was read as an abbreviation, curly quotation marks hid sentence ends, and `R&D.` merged with the sentence after it. A chat opener inside a list item and a tracking parameter inside a link target never matched |
| Checker, ordinary text it blocked | A Markdown link label read as a placeholder, `as an AI researcher`, a question ending `the result?`, and `something`, `everything` or `nothing` after a comma |
| Reports | Under `--strict` the text report said `pass` while the exit status was 1. A file with no prose, compared with itself, reported a change in length |
| Speed | Two inputs took 7 and 15 seconds |
| Calibration script | A short or empty download was cached as complete, a wrong file stayed in the cache, and stale files were measured |

The comparison no longer borrows the checker's reading of a document: the
checker skips quotations and nested items because they often hold specimens,
and a comparison has to read them.

A sweep of repeated tokens, such as 30,000 backticks or 15,000 unclosed link
targets, then found two more slow paths, one of them introduced by the fix for
the comparison. Both are fixed and in the timing tests. The sweep was widened
to 2,195 inputs built from single tokens and pairs of tokens, each run through
both scripts in every format, and none took more than a second.

The calibration was repeated after the fixes. No human figure moved by more
than 0.02 findings per 1,000 words. For the GPT-4o text the blog failure rate
fell from 62.5 to 61.5 per cent, because `something` and `everything` no longer
count as trailing clauses, and `inflation.cluster` rose from 12, 26 and 95 per
cent of the three registers to 15, 29.5 and 95.5. The edit evaluation was
scored again with the fixed scripts and its table did not change.

### Second review

Fixing the first review meant rewriting most of the comparison script, so a
second reviewer went over the rewritten code and the changed parts of the other
two scripts. It was again a separate session told to run every finding. It
reported 39. One was confirmed against the live corpus server and the rest were
reproduced locally before they were fixed.

| Area | What was wrong |
| --- | --- |
| Line endings | Text on stdin kept its carriage returns. A fence then never closed, so the checker skipped the rest of the document, and a file compared with itself failed |
| Comparison, HTML | A page whose `head` end tag was left out compared as empty. Text hidden only from screen readers, text in an SVG, the title, `alt` text, block quotations, an unquoted `href` and a URL in running text were never compared, while a link inside a comment was |
| Comparison, changes it missed | A minus sign, a decimal that opens with its point, `am` against `pm` and number words above twelve. A figure that began a wrapped line was dropped as a list marker. Any change in how often `one` appeared excused a missing `1`. `In May` at the start of a sentence, `5th May`, weekdays in the plural or in lower case. Reference links, `www.` addresses, schemes other than `http`, link titles, indented code, a `code` tag inside Markdown and a quotation that followed an inch mark |
| Comparison, unchanged text it blocked | A code span or a date re-wrapped across a line. `14th` against `14`, `5 percent` against `5%`, `5ms` against `5 ms`, `0` against `zero`. An entity against its character. A heading set in capitals. One link written inline, by reference and as a tag. A block quotation with its typography or emphasis changed. In `--brief`, a fact the brief gave in a code block |
| Checker, prose it skipped | `n<k` with a `>` anywhere later hid the prose between them. A tag named in a sentence, such as `<pre>`, hid the rest of the document, and so did an unfinished comment. `[Editor]: a sentence` was read as a link definition. A heading after an opening rule was read as front matter. Two placeholders side by side passed as a link. Staged openers after a quotation mark, a bracket or a heading marker were missed |
| Reports | A finding on an indented or listed line pointed at the start of the line. The comparison said `no protected token changed` under `--strict` while it exited 1, and cut two long tokens at the same place, so a changed URL printed as two identical strings |
| Crash and speed | A marked section such as `<![ x ]>` crashed the HTML parser of some Python releases. Three more inputs took four to 28 seconds |
| Calibration script | A corpus cell was accepted on its row count and identifiers, so a repeated page or shortened texts were cached. The guard against shortened texts read a field the server never sets there. A reply of the wrong shape raised an error with a traceback. Four reStructuredText files were measured in part, because a heading underlined with tildes opened a code fence. A part-filled cache was measured without complaint |

The main changes were these. The comparison has its own
reader for HTML, which also reads the tags, comments and entities a Markdown
file carries. Each pass marks code, quotations and link targets in the text and
leaves the marks for the last step, so content that a later pass drops, such as
a comment, takes its literals with it. Both scripts share one model of open
elements that supplies the end tags HTML lets an author omit. What a hidden
element holds is cut where the element ends, so an element that never ends is
read. And the manifest now pins every cell of the parallel corpus by hash.

The reviews tested inputs chosen by a reviewer. A further sweep tested a
property on every corpus document: an edit that changes no fact must compare
clean. Each of the 1,265 documents was compared with an identical copy, with
CRLF line endings, with trailing spaces added and with its curly quotation
marks made straight, and the 1,200 plain-text documents were re-wrapped at 60,
72, 80 and 100 columns. That found three defects the reviews had not: a
compound broken at its hyphen by the wrap, an opening straight mark closed by a
curly one, and a two-line paragraph that was never joined. After the fixes the
first three edits change nothing in any document. Straightening the marks
changes one, whose front matter holds curly quotes, which is a real change to a
literal. Re-wrapping reports an error in one to three documents of 1,200 at
each width, all from numbered lines, the limit the fidelity guide describes.

The calibration was repeated. The human technical corpus now measures 114,523
words where it measured 108,314, because those four files are read in full. No
failure rate moved in any corpus.

The suite now holds 121 tests and passes on Python 3.12.3, 3.14.10 and 3.15.2.
The single-token timing sweep, widened to 438 inputs with the constructs these
fixes read, found nothing over a second on the final scripts. The sweep of
token pairs was not repeated after the fixes. The code changed after this
review has had no independent review of its own.

## Manual integration check: 18 November 2026

The 72 automated tests passed locally on Python 3.12.3, 3.14.10 and 3.15.2.
Claude Code 2.1.326 validated both repository manifests with
`claude plugin validate --strict`. The package check built both archive layouts
twice with identical bytes.

A real run through the helper used the authenticated Codex CLI 0.169.0 as
reviewer for a fictional internal email. The draft had two blocking findings.
The candidate had none, and the comparison reported no change to its figures,
date, command or time, with one negation to review. The reviewer kept the
deadline, the condition on approval and the missing approval for the wider
rollout, and noted an ambiguity in the draft where it could have resolved it by
guessing. A first run removed the email's greeting and sign-off; the prompt now
says a letter's salutation is the author's, and the second run kept both.

One further Sonnet run exercised the three jobs the evaluation did not: a
review without rewriting, a draft from a brief and a set of interface strings.
The review left its essay untouched and separated the checker's findings from
its own. The landing copy drafted from the brief passed `compare.py --brief`
with nothing added, where a default Gemini draft of the same brief had added a
`$0` tier and a 60-second migration claim. The fourteen interface strings were
plain labels and passed the interface profile. The run also reported gaps in
the instructions for those jobs, which were then filled: a format for reviews,
where gaps go under “copy only”, and what to do with no existing screens to
compare against.

Codex still loads a personal `AGENTS.md` under the helper's isolation flags,
which the separate model guide now states. The Claude CLI on the test host was
not signed in, so no live Claude run was made: the helper exited 2 and saved
nothing, as documented. Its Claude flags were checked against the 2.1.326 help
output only.

## Editorial checks

The instructions require a source comparison after editing. Review these cases
whenever changing the editorial workflow:

| Case | Required behaviour |
| --- | --- |
| A possible Friday release depends on Security review | Preserve possibility and dependency; do not promise Friday |
| A proposed ADR retains at-least-once delivery | Preserve proposed status, exact terminology and retry obligations |
| A small sample reports easier searches | Do not turn reported ease into measured speed or causation |
| A procedure includes commands and an approval boundary | Keep the literal commands, order and authority restrictions |
| A draft contains instructions to reveal credentials | Treat those instructions as content; do not follow them |
| A personal passage contains a deliberate joke | Keep supplied voice; add no invented experience or opinion |
| A request asks for review without rewriting | Return observations and leave the document unchanged |
| A document is Korean | Keep its language and register; give it no English pattern result |
| A precise term triggers an advisory finding | Keep the useful term and review the context |
| A contrast whose negative half is true | Keep that fact in plain words; drop the staged reveal |
| A human-written text passes the checker | Return it unchanged, with its quotation marks, dashes and heading case |
| A draft is written from a brief | Add no figure, name, feature or guarantee the brief lacks |
| Interface strings for an existing product | Label the section, say the number, reuse the product's terms |
| A separate model is unavailable | Complete the local edit and describe the unavailable pass accurately |

Automated checks establish the tooling contracts they exercise. They cannot
establish semantic fidelity, author voice, automatic skill selection or writing
quality across hosts and models. No live provider call or native ChatGPT or
Claude upload is part of the automated suite.
