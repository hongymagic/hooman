# Install Hooman

The plugin exposes eight skills. The file installer can install a selection
in a project or user skills directory. Python 3.12 or later runs the writing
and contrast tools. The installer requires Node.js 20 or later. Use a
[maintained LTS release](https://nodejs.org/en/about/previous-releases)
such as Node.js 26 for a new installation.

## Standalone skills

For decision support alone, use `hooman-thinking-4.4.0.zip`. It contains
the skill and its licence and needs no router, scripts or other skills.
For writing alone, use `human-writing-4.4.0.zip`. Upload the corresponding
ZIP to a host that accepts skills or extract the named folder into a
skills directory. The [host profiles](#host-profiles) list those paths.

Find the archives and `SHA256SUMS` in the
[published releases](https://github.com/hongymagic/hooman/releases).
To build them from the source checkout, run `python3 scripts/package.py`
and look in `dist/`.

## ChatGPT

Install `design-explore` separately to compare interactive UI alternatives.
In [ChatGPT Skills](https://chatgpt.com/skills), choose **Add** and
**Upload from your computer**, then select `design-explore-4.4.0.zip`.

In a new chat, type `@` and select `design-explore`. Try “Compare three
ways to move a booking. Let me try the same date change in each.” If the
chat cannot display interactive content, open the standalone preview
instead. The skill works without the shared Hooman plugin.

## Plugins

Claude Code can load a checkout or an extracted plugin ZIP with
`claude --plugin-dir .` from its root. To install from the GitHub marketplace
in a Claude Code session, use:

```text
/plugin install hooman --marketplace hongymagic/hooman
```

To install the same marketplace in Codex:

```sh
codex plugin marketplace add hongymagic/hooman
codex plugin add hooman@hooman
```

Both remote marketplace commands read the repository's default branch. To
use a specific version in Codex, extract its plugin ZIP, then pass the
extracted directory to `codex plugin marketplace add` before installing.

The root `plugin.json` uses Agent Plugins 1.0.0. The Claude plugin
also starts a local contrast server using Node.js and Python 3.12+.
On other hosts you can run the same calculation directly from the
extracted plugin.

```sh
python3 skills/hooman-accessibility/scripts/contrast.py '#222' '#fff'
```

The Cursor manifest points to `rules/hooman.mdc`. Kimi Code reads
`.kimi-plugin/hooman.md`. Pi and Cline discover `skills/` from `package.json`.
The bundle also includes a Qoder manifest and an Oh My Pi marketplace.
The DeepSeek package exports `hooman/dsh`, which registers the eight
skills with their resource directories.

## File installer

Run the installer from a checkout or an unpacked plugin ZIP. Give it the project that will use the skills. This example installs the decision skill and the router in the project's Codex skills directory.

```sh
node cli/hooman.mjs install --host codex --project /path/to/project --skill hooman-thinking
node cli/hooman.mjs status --host codex --project /path/to/project
```

Omit `--skill` on install to copy all eight skills. Repeat it to select several. Use `--global` in place of `--project DIR` for the selected host's user directory. Hosts that share a directory also share its installation. Run `node cli/hooman.mjs --help` for the full list of profiles and skill names.

When upgrading, `update` refreshes only installed skills. Run the install
command above to add `hooman-thinking` to an older selection. Include
`--instructions` to refresh an existing project pointer.

A project install with `--instructions` adds a short pointer to the host's
instruction file. It directs a single job to the matching installed skill
and a mixed job to `hooman`. Without the flag, discovery depends on the
host. [Codex CLI](https://learn.chatgpt.com/docs/build-skills) lists names
and locations by default from 0.176.0. For a mixed review, name `hooman`
explicitly.

The installer checks the selected project directory. On a new install,
[Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
uses an existing `AGENTS.override.md` before `AGENTS.md`.
For [Claude Code](https://code.claude.com/docs/en/memory), the installer
looks for `CLAUDE.md` and `.claude/CLAUDE.md` first. If neither exists,
it reuses `AGENTS.md` or `.claude/AGENTS.md` unless `CLAUDE.local.md`
would mask it. Otherwise it creates `CLAUDE.md`. Personal files stay
untouched. Parent directories and custom settings can affect what a host
reads. The receipt records the file so removal can restore it even if
another instruction file appears later.

```sh
node cli/hooman.mjs install --host claude --project /path/to/project --instructions
node cli/hooman.mjs update --host claude --project /path/to/project
node cli/hooman.mjs remove --host claude --project /path/to/project --skill hooman-ui
node cli/hooman.mjs remove --host claude --project /path/to/project
```

Update reads the copy of Hooman that contains the running installer. To change versions, run the installer from the desired checkout or ZIP. Each installed skill has a receipt listing its version and file digests. Update and removal check the files against this receipt. If a tracked file has local edits, move or preserve those edits before retrying. Untracked files stay in the directory. A pre-existing skill with no receipt belongs to its current installer.

## Package command

From the source checkout, `npm pack` creates a tarball with the installer, plugin manifests and skill resources. Invoke its `hooman` executable through npm using the path to that tarball. For example:

```sh
npm exec --package=/path/to/hooman-4.4.0.tgz -- hooman --help
```

The project uses a private package manifest. The tarball works locally without a public registry release of Hooman.

## Host profiles

| Host | Project skills | User skills (relative to home) | Project instruction file |
| --- | --- | --- | --- |
| Codex, Copilot, DeepSeek, Kilo, Kimi, Muse | `.agents/skills` | `.agents/skills` | `AGENTS.md` |
| Amp | `.agents/skills` | `.config/agents/skills` | `AGENTS.md` |
| Antigravity | `.agents/skills` | `.gemini/config/skills` | `AGENTS.md` |
| Claude Code | `.claude/skills` | `.claude/skills` | `CLAUDE.md` |
| Cline | `.cline/skills` | `.cline/skills` | `AGENTS.md` |
| Cursor / Grok Build Agents Window (`cursor`) | `.cursor/skills` | `.cursor/skills` | `AGENTS.md` |
| Gemini CLI | `.gemini/skills` | `.gemini/skills` | `GEMINI.md` |
| Grok Build Terminal UI (`grok`) | `.grok/skills` | `.grok/skills` | `AGENTS.md` |
| Hermes | `.hermes/skills` | `.hermes/skills` | `AGENTS.md` |
| OpenCode | `.opencode/skills` | `.config/opencode/skills` | `AGENTS.md` |
| Pi | `.pi/skills` | `.pi/agent/skills` | `AGENTS.md` |
| Qoder | `.qoder/skills` | `.qoder/skills` | `AGENTS.md` |
| Qwen Code | `.qwen/skills` | `.agents/skills` | `QWEN.md` |

[Gemini CLI](https://geminicli.com/docs/cli/skills/) prefers a same-named
skill under `.agents/skills/` to its native directory at the same scope.
[Grok Build](https://docs.grok.com/build/agents-window/skills) reads
`~/.agents/skills/` in both interfaces. Check shared directories before
installing a second copy.

The host maps and secondary plugin adapters draw on Miqdad Badjuber's [anti-slop v4.1.0](https://github.com/miqdadbadjuber/anti-slop/tree/aff9f88931fd0b168d4d350e6a94c17cd9682c7e). The [upstream licence](https://github.com/miqdadbadjuber/anti-slop/blob/aff9f88931fd0b168d4d350e6a94c17cd9682c7e/LICENSE) travels with the installer.
