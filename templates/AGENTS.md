# <Project name>

<One paragraph: what it is, who uses it, the main constraint (target platform, scope, e.g. "runs without network access", "no runtime dependencies").>

**Docs:** [docs/DOCS.md](docs/DOCS.md) — indexes by task, code and doc, plus current state. Open only the sections your task needs. A feature's spec holds what it's for, how it works now and why.
<**Gotchas:** [docs/gotchas.md](docs/gotchas.md) — read before building or running. (If it exists.)>
<**Other key doc:** link — one line each, only docs most tasks need.>

<Standing guardrails, one line each (e.g. "Ask before adding a dependency."). Omit if none.>

<How the user wants work proposed, shown and judged, one line each (e.g. "Show look choices as two or three live variants."). Only what they said. Omit if none.>

<Facts every session needs before reading anything else (e.g. "All commands run from `tools/`.", test accounts or fixtures). Omit if none.>

Before implementing or changing a feature, read what the docs say about it: what the user wants from it and why, how it should behave, and what was already tried. Build for that intent, not only the words of the request, and say so if the two conflict.

Keep docs current: record decisions, project rules, fixes and state changes in the doc that owns each (see docs/DOCS.md), in the same change as the code. Many changes need no doc change. When a feature is finished, condense its working docs into a spec: intent, current behaviour, implementation, and the decisions and context worth keeping. Where the `project-docs` skill is available, load it before recording any of these or editing docs, and tell any agent you brief to edit docs to load it first.
