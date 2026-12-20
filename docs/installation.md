# Install Hooman

The plugin exposes seven skills. The file installer can install a selection in a project or user skills directory. Python 3.12 or later runs the writing and contrast tools. The installer requires Node.js 20 or later.

## ChatGPT

Install `design-explore` separately to compare interactive UI alternatives.
Download `design-explore-4.2.0.zip` from the
[Hooman 4.2.0 release](https://github.com/hongymagic/hooman/releases/tag/v4.2.0),
or run `python3 scripts/package.py` from the checkout to build
`dist/design-explore-<version>.zip`. In [ChatGPT Skills](https://chatgpt.com/skills),
choose **Add** and **Upload from your computer**, then select the ZIP.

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

The checkout also carries discovery metadata for Cursor, Kimi Code, Cline, Qoder, Pi, Oh My Pi and DeepSeek Harness. Cursor reads the routing rule in `rules/hooman.mdc`. Kimi reads `rules/hooman.md`. Pi and Cline discover `skills/` from `package.json`. The Oh My Pi marketplace points to the plugin in this repository. The DeepSeek package exports `hooman/dsh`, which registers the seven bundled skills with their resource directories. Use the file installer when a host accepts skills but cannot install a local plugin package.

## File installer

Run the installer from a checkout or an unpacked plugin ZIP. Give it the project that will use the skills. This example installs the writing skill and the router in the project's Codex skills directory.

```sh
node cli/hooman.mjs install --host codex --project /path/to/project --skill human-writing
node cli/hooman.mjs status --host codex --project /path/to/project
```

Omit `--skill` on install to copy all seven skills. Repeat it to select several. Use `--global` in place of `--project DIR` for the selected host's user directory. Hosts that share a directory also share its installation. Run `node cli/hooman.mjs --help` for the full list of profiles and skill names.

A project install with `--instructions` adds a short pointer to the router in the host's instruction file. Without this flag, discovery depends on the host. [Codex CLI](https://learn.chatgpt.com/docs/build-skills) lists names and locations by default from 0.176.0. For a mixed review, name `hooman` explicitly. For Claude Code, an existing `AGENTS.md` receives the pointer when the project has no `CLAUDE.md`. The installation receipt records the chosen file. Removing the router removes that pointer and keeps the rest of the file.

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
npm exec --package=/path/to/hooman-4.2.0.tgz -- hooman --help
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
| Cursor | `.cursor/skills` | `.cursor/skills` | `AGENTS.md` |
| Gemini CLI | `.gemini/skills` | `.gemini/skills` | `GEMINI.md` |
| Hermes | `.hermes/skills` | `.hermes/skills` | `AGENTS.md` |
| OpenCode | `.opencode/skills` | `.config/opencode/skills` | `AGENTS.md` |
| Pi | `.pi/skills` | `.pi/agent/skills` | `AGENTS.md` |
| Qoder | `.qoder/skills` | `.qoder/skills` | `AGENTS.md` |
| Qwen Code | `.qwen/skills` | `.agents/skills` | `QWEN.md` |

The host maps and secondary plugin adapters draw on Miqdad Badjuber's [anti-slop v4.1.0](https://github.com/miqdadbadjuber/anti-slop/tree/aff9f88931fd0b168d4d350e6a94c17cd9682c7e). The [upstream licence](https://github.com/miqdadbadjuber/anti-slop/blob/aff9f88931fd0b168d4d350e6a94c17cd9682c7e/LICENSE) travels with the installer.
