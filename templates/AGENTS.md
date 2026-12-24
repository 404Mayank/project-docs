# <Project name>

<One paragraph: what it is, who uses it, the main constraint.>

**Docs:** [docs/DOCS.md](docs/DOCS.md) — indexes by task, code and doc, plus current state. Open only the sections your task needs.
<**Gotchas:** [docs/gotchas.md](docs/gotchas.md) — read before building or running.>
<**Other key doc:** link — only docs most tasks need.>

<Guardrails, one line each, e.g. "Ask before adding a dependency.">

<How the user wants work proposed, shown and judged, one line each. Only what they said.>

<Facts every session needs, e.g. "All commands run from `tools/`.">

Before changing a feature, read what the docs say it's for, how it should behave and what was tried. Build for that intent, and say so if the request conflicts with it.

Keep docs current in the same change as the code, when something they say changes or is worth keeping. Condense a finished feature's working docs into its spec. Load the `project-docs` skill before editing docs. If you don't have it, read `SKILL.md` in [404Mayank/project-docs](https://github.com/404Mayank/project-docs). Tell agents you brief to do the same.
