# Hooman development

The shared skills live in `skills/`. Keep the standalone ChatGPT skill in
`chatgpt/design-explore/` so other hosts retain the same catalogue.
Start with the skill that owns the behaviour being changed. Find the
specialist table in the [suite router](skills/hooman/SKILL.md).

Run `python3 scripts/verify.py` from the root with Python 3.12+ and Node.js.
It checks helpers, installation, fidelity, prose and reproducible archives.
Use [the release guide](docs/releases.md#verification) for visual dependencies,
archive tests and corpus measurements after writing rule or threshold changes.

When adding a shared skill, update the manifests, `cli/hosts.mjs` and
`scripts/package.py`. Exercise changed helpers from an extracted ZIP. The writing,
decision and ChatGPT archives must each work alone.

For discovery changes, run the [selection cases](docs/harness-research.md#selection-cases)
with and without descriptions. For decision or writing changes, use the
[behaviour cases](docs/harness-research.md#behaviour-cases). Keep answers
and scoring criteria out of the respondent's prompt.
