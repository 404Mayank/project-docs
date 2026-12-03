# <Project name>

<One paragraph: what it is, who uses it, the main constraint (target platform, scope, e.g. "runs without network access", "no runtime dependencies").>

**Docs:** [docs/DOCS.md](docs/DOCS.md) — indexes by task, code and doc, plus current state. Read it first when your task doesn't already name the section to start from.
<**Gotchas:** [docs/gotchas.md](docs/gotchas.md) — read before building or running. (If it exists.)>
<**Other key doc:** link — one line each, only docs most tasks need.>

<Standing guardrails, one line each (e.g. "Ask before adding a dependency."). Omit if none.>

<Facts every session needs before reading anything else (e.g. "All commands run from `tools/`.", test accounts or fixtures). Omit if none.>

Keep docs current: record decisions, project rules, fixes and state changes in the doc that owns each (see docs/DOCS.md), in the same change as the code. Where the `project-docs` skill is available, load it once per session, before changing code here or recording any of these, and tell any agent you brief to edit docs to load it first.
