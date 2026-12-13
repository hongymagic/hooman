# Hooman development

The shared skills live in `skills/`. Keep the standalone ChatGPT skill in
`chatgpt/design-explore/` so other hosts retain the same catalogue.
Start with the skill that owns the behaviour being changed. Find the
specialist table in the [suite router](skills/hooman/SKILL.md).

Run `python3 scripts/verify.py` from the checkout for the regression suite,
fidelity cases, documentation checks and archive verification. For a change
to writing rules or thresholds, measure the pinned corpus as described in
[docs/releases.md](docs/releases.md).

The plugin ZIP contains the suite. The standalone writing ZIP must work
without its siblings. Exercise changed helpers from an extracted archive.
For changes to skill descriptions, use the selection cases in
[docs/harness-research.md](docs/harness-research.md). Keep the expected
answers out of the evaluator's prompt.
