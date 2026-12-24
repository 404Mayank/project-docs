# project-docs

A skill for coding agents (Claude Code, Codex and others that read `SKILL.md`) that keeps a project's docs useful to the next agent: what each part is for, how it behaves, how it's built, and which decisions shaped it.

> **Personal project, not maintained.** I made this for my own use and put it here in case it's useful to someone. Don't expect support, updates or stable behaviour. Feel free to fork it.

## What it does

- Has agents read a feature's intent in the docs before they change it.
- Records what you say, decisions, fixes and project rules in the doc that owns them.
- Turns a finished feature's plans and notes into one spec, and leaves the history to Git.
- Syncs docs with the code, writes handoffs, and sets up docs in a repo that has none.
- Checks links, anchors and file paths with a small script. Whether the text is true is left to the agent.

## Install

For Claude Code:

```bash
git clone https://github.com/404Mayank/project-docs ~/.claude/skills/project-docs
```

For Codex, and other agents that read `~/.agents/skills`:

```bash
git clone https://github.com/404Mayank/project-docs ~/.agents/skills/project-docs
```

Or let `npx` do it for all of them at once. It keeps one copy in `~/.agents/skills` and links it for Claude Code:

```bash
npx skills add 404Mayank/project-docs -g
```

For anything else, ask your agent to install it.

The checker needs Python 3.9 or later and Git.

## Use

Ask your agent for what you need:

- "Set up docs for this repo"
- "Are the docs up to date?"
- "Write a handoff"

To have agents use it as they work, add the last two paragraphs of [`templates/AGENTS.md`](templates/AGENTS.md) to your project's `AGENTS.md` or `CLAUDE.md`. The setup request does this for you.

It can delete a finished feature's working docs once they're committed and condensed into a spec. It asks first for older docs.

## Contents

| Path | What it is |
|:---|:---|
| `SKILL.md` | The main instructions |
| `references/` | Loaded when needed: structure, finished work, setup, syncing, handoffs |
| `templates/` | Starting points for `AGENTS.md` and `docs/DOCS.md` |
| `scripts/check_docs.py` | The checker; run it with `--help` |
| `tests/` | Tests for the checker: `python3 -m pytest tests` |

## License

[MIT](LICENSE)
