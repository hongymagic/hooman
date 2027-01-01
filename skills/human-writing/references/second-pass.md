# A separate model edit

`scripts/cleanse.py` sends a draft to a model of another family for an edit.
Read this before using the helper. The pass is optional. A second model family
has different defaults, so it can catch habits the first one repeats, but no
study has tested that claim directly, and model judges share at least one habit:
they prefer the contrast frame too. Treat its output as a candidate. The
deterministic checker stays in the loop for that reason.

The helper sends the draft to an installed CLI's model provider using the
account already authenticated there. That provider's data handling and usage
charges apply. Use it when the task authorises processing the draft with that
provider. No API key is stored or requested by Hooman.

The helper accepts English drafts and needs Python 3.12 or newer with a current
Codex or Claude Code CLI. It runs from a temporary directory, sends the draft
through stdin and keeps it out of process arguments, and disables session
persistence. The Codex command requests a read-only sandbox, skips saved
memories and user configuration, and disables shell tools, web search,
apps, plugins and subagents. Personal instructions in the Codex home
directory can still reach the reviewer. The Claude command uses safe
and restricted modes with an empty tool list and MCP configuration.
Both CLIs need their own authentication and network access.

Commands below run from the skill directory. Use a draft path that exists and a
new output path:

```sh
python3 scripts/cleanse.py README.md --writer openai --output revised.md
```

| Writer family | Default reviewer |
| --- | --- |
| `openai` | Claude |
| `anthropic` | Codex |
| `google`, `other` | First installed CLI: Codex, then Claude |

Use `--reviewer codex` or `--reviewer claude` to choose explicitly. Same-family
routing fails. Do not label an OpenAI draft `other` to bypass that check. If the
writer's family is unknown, determine it before running an independent pass.
`--model` selects a model supported by that CLI; otherwise the CLI's default
applies. Codex is forced to its OpenAI provider; Claude installations must use
an Anthropic model for this family label to be valid. Use `--audience` and
`--purpose` to carry the brief.

The editorial prompt is [cleanse.txt](../prompts/cleanse.txt). To use it manually
without a model call:

```sh
python3 scripts/cleanse.py README.md --writer openai --prompt-only
```

That command prints instructions and input, and no rewritten draft. Paste it
into a different family's chat and request the specified JSON reply. Save its
`copy`, then run the checker and the comparison on it yourself.

## Result handling

The helper validates a structured reply containing `copy` and `notes`, checks
the returned copy, compares it with the source and saves it atomically to a new
file. It never replaces the source or an existing destination. Standard output
stays empty during a model pass; change notes, checker findings and the
comparison go to stderr. Do not redirect stdout into a draft file.

| Exit | Meaning |
| --- | --- |
| 0 | A candidate was saved with no blocking pattern and no protected token changed, or a manual prompt was printed |
| 1 | A candidate was saved, and it has blocking findings or changed a number, date, link, code span or quotation |
| 2 | Invalid input, a failed CLI, an invalid reply or a save error; no candidate was saved |
| 124 | The call exceeded its timeout or was interrupted; no candidate was saved |
| 127 | No different-family CLI was installed; no candidate was saved |

The default timeout is 180 seconds; `--timeout` accepts a positive finite number
of seconds. A timeout stops the process tree. The helper does not retry or fall
back to another provider after a CLI failure. Resolve authentication, access or
compatibility separately, or use the manual prompt and continue the local edit.

Before using a candidate, account for every line of the comparison and read
both versions as [fidelity.md](fidelity.md) describes. The schema, the pattern
check and the token comparison cannot establish that the meaning survived.
Accept only changes that help the document and preserve the brief.
