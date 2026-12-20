# Maintaining and releasing Hooman

## Canonical bundle

Maintain the shared skills under `skills/`. Keep the optional ChatGPT
skill under `chatgpt/design-explore/` for separate upload. The standalone
writing archive contains `skills/human-writing/` with its prefix shortened to
`human-writing/`. The plugin archive contains all seven skills, the installer,
host manifests, rules and licences. Its README is the installation guide
from `docs/installation.md`. Runtime paths match the checkout.
The three commands in the checkout's `human-writing/scripts/` directory
forward to the writing skill.

| Asset | Layout |
| --- | --- |
| `human-writing-<version>.zip` | `human-writing/SKILL.md` with its supporting files |
| `design-explore-<version>.zip` | `design-explore/SKILL.md`, its licence and `agents/openai.yaml` |
| `hooman-<version>-plugin.zip` | `skills/`, portable `plugin.json`, host manifests, installer and licences |
| `SHA256SUMS` | SHA-256 digests of the three ZIPs |

The plugin archive uses [Agent Plugins 1.0.0](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json)
with OpenAI metadata in `extensions.com.openai`, plus Codex and Claude compatibility
manifests. Each archived file retains its source bytes. Entries use sorted names, fixed timestamps
and permissions, and stored compression for deterministic archives.

## Verification

```sh
python3 scripts/verify.py
python3 scripts/package.py --check --tag v4.2.0
```

Verification requires Python 3.12+ and Node.js 20+. CI uses Node.js 22.
The Linux job on Python 3.12 installs Pillow, Playwright, Chromium and
ffmpeg to exercise image comparison, browser capture and video frames.
It runs the Python and installer tests, the paired fidelity cases, the prose
checker on the suite and two independent builds for byte comparison. The routing
fixture test checks that every skill has a case and each prompt omits its answer.
Run the [blind selection exercise](harness-research.md) to measure an evaluator's
choices. Packaging checks versions, resources, local links, Python 3.12 syntax
and archive contents. Tests execute helpers from the plugin and writing
archives and compare the ChatGPT upload with its source files.

Revisit editorial cases when changing the instructions or rules. Use real outputs
for any writing-quality claim. A pattern test or package check does not establish
that a model follows the skill, preserves every fact or improves prose for readers.

When a rule, a word list or a threshold changes, measure it before release:

```sh
python3 scripts/calibrate.py fetch
python3 scripts/calibrate.py measure --rules
```

`fetch` downloads the pinned human texts and the parallel corpus into
`.calibration/`, which git ignores. `scripts/calibration-corpus.json` pins
every human text and every cell of the parallel corpus by hash. Nothing reaches
the cache until it matches its pin, and a damaged or partial cache is fetched
again. If the published corpus changes, `fetch` stops with a mismatch: pin the
new cells and measure again on purpose.

`measure` reads exactly what the manifest names and stops if any of it is
missing or changed. `measure` prints the share of documents that fail the gate
and the rate of every rule. Add fresh model drafts with `--extra NAME=DIR`.
Record the figures and the date in the [validation notes](validation.md). Word
habits change with each model generation, so review the stock lists whenever
the model corpus is refreshed.

Validate the Claude marketplace in the checkout. Validate the shipped plugin
from the extracted ZIP. The checkout's `CLAUDE.md` contains contributor
instructions that only apply when working in this repository.

```sh
claude plugin validate --strict .claude-plugin/marketplace.json
python3 scripts/package.py
python3 -m zipfile -e dist/hooman-4.2.0-plugin.zip dist/hooman-4.2.0-plugin
claude plugin validate --strict dist/hooman-4.2.0-plugin/.claude-plugin/plugin.json
```

## Publication

1. Update `VERSION`, `package.json`, the portable and native plugin manifests,
   versioned marketplace entries and current release examples. Keep a stable semantic version; prerelease strings are unsupported.
2. Run verification and inspect the final diff. Run `python3 scripts/package.py`
   to build local assets for inspection.
3. Commit the change and wait for CI. Create an annotated tag matching `VERSION`
   and push it. For this version:

   ```sh
   git tag -a v4.2.0 -m "Release Hooman 4.2.0"
   git push origin v4.2.0
   ```

4. The release workflow repeats verification, checks the tag, builds the archives
   and publishes all three ZIPs with checksums. Confirm the four attached assets.

Verify downloaded assets beside `SHA256SUMS` with
`sha256sum --check SHA256SUMS` on Linux or `shasum -a 256 -c SHA256SUMS` on
macOS. A checksum verifies bytes, not publisher identity.

The workflow uses `GITHUB_TOKEN`. Build jobs have read access; only publishing
receives `contents: write`. Checkout does not retain credentials. Releases do not
submit a public plugin listing or install the package into anyone's host.

## Recovery

If the failure precedes publication, inspect the logs and rerun infrastructure
failures for the same tag. Do not move a published tag. Correct tagged content
in a new version. If an incomplete draft release remains, verify its target and
assets before removing that draft and rerunning. The workflow does not
overwrite an existing release.

## Runtime and action pins

CI runs Python 3.15.0 checks on Linux, macOS and Windows. It also checks the minimum supported
series on Python 3.12.15 on Linux. Supporting 3.12 allows hosts with that
maintained runtime to execute dependency-free helpers; no newer runtime feature
is required.

The workflows pin actions to the following commits. The setup-node pin was verified on 12 December 2026.

| Action | Version | Commit |
| --- | --- | --- |
| checkout | 7.0.1 | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| setup-node | 7.2.0 | `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` |
| setup-python | 7.0.0 | `5fda3b95a4ea91299a34e894583c3862153e4b97` |
| upload-artifact | 7.0.2 | `cf430e030ddbb5b0abf93d22962f4752f3646cd9` |
| download-artifact | 8.0.2 | `9000827ccba6bdab643e8b6fd33ac0654aef8333` |

Dependabot checks action updates monthly.

Hooman does not install or pin the optional model CLIs; their host manages
updates and authentication. The helper uses current documented
structured-output options and a CLI default model unless `--model` is
supplied. Consult the
[Codex non-interactive reference](https://learn.chatgpt.com/docs/non-interactive-mode)
and [Claude CLI reference](https://code.claude.com/docs/en/cli-reference) when
updating those integrations.
