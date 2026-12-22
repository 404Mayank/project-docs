# Bootstrap

Set up the target layout in a repo with no docs, scattered `.md` files, or an existing doc set built differently. Restructuring existing docs needs the user's yes: a request to set up or organize docs, or a yes to your offer.

## Target layout

The shape to build when setting up docs or reorganizing them. During ordinary work, keep the repo's existing layout.

| Layer | File | Holds |
|:---|:---|:---|
| Entry file | `AGENTS.md` (repo root, auto-loaded every session by agy, Codex and most coding agents, and by Claude Code when there is no `CLAUDE.md`) | What the project is, links to the hub and key docs, standing guardrails one line each, facts every session needs before reading anything, the maintenance line. Anything else moves to the hub or a topic doc. |
| Claude entry | `CLAUDE.md`, only if the repo already has one | A line `@AGENTS.md` first (`@../AGENTS.md` in `.claude/CLAUDE.md`), then content specific to Claude Code. By default Claude Code skips `AGENTS.md` where one of these exists, so without the import it misses the shared rules. A `CLAUDE.local.md`, or a `CLAUDE.md` in a parent folder, has the same effect: tell the user if you find one. |
| Hub | `docs/DOCS.md` (read on demand) | The indexes: situation → doc, find-by-task → doc section + code path, key code, every doc with what it is authoritative for, read order, file map. Also the home of current state, one line per item. Detail lives in specs and topic docs. |
| Specs | `docs/<feature>.md` | One per feature or subsystem too big for a section elsewhere: what the user wants from it, how it works now, how it's built, the decisions and context worth keeping (`references/condense.md`). |
| Topic docs | `docs/*.md` | One subject each. Typical: gotchas, conventions, decisions, implementation notes. A topic grown large gets its own index doc or a section index, or splits. |
| Context material | `docs/context/` or where it already lives | Listed in the hub with a few words on what each file is. |
| README | `README.md` | Human landing page: what it is, setup, links. Keep it correct; agent-facing material goes in `docs/`. |

The hub and topic docs open with a one-line blockquote: what the doc is the source of truth for, and where neighbouring material lives. Create a topic doc only when there is content for it.

## 1. Survey

- Structure: top-level layout, modules/packages, entry points.
- How to build, run and test: package manifests, build files, CI config, scripts — and from which directory.
- Existing docs: README, `AGENTS.md`/`CLAUDE.md`, every `.md`, code comments that explain design. Note which give a read order, a layout, current state or setup steps, and which are context material rather than docs.
- Decisions already made: commit history (`git log` or equivalent), config choices, comments with "because"/"instead of". Record only decisions whose source states them, and write "reason not recorded" rather than inferring one.
- Traps: version pins, required env vars, setup steps that fail silently.

## 2. Plan

Fit the target to what the repo already has: an existing hub, index or docs-site nav stays the index, and an existing doc stays the home for its subject. List the files you'll create, what moves where, and which docs keep their subject. Carry the plan out and include it in your report.

## 3. Create

1. `AGENTS.md` from `templates/AGENTS.md`. If one exists, reshape it into the entry file and move the rest of its content into the hub or topic docs.
2. `docs/DOCS.md` from `templates/DOCS.md`, unless an existing hub or index stays: then add what it lacks there, and point the entry file at it. Fill find-by-task with tasks an agent will actually do in this repo, each pointing to real code paths. Drop sections that would be empty or repeat another; a small repo may need only find-by-task and the doc list.
3. Topic docs only for subjects with content now, named in lowercase: typically `gotchas.md`, `decisions.md` when the survey surfaced decisions, and `conventions.md` when the code consistently follows patterns worth stating. A convention describes what the code already does or what the user stated, never a rule you'd like the code to follow. Where an existing doc already owns a subject, keep it as that subject's home and link it from the hub.
4. If a `CLAUDE.md` exists, move what every agent needs (environment, layout, read order) into `AGENTS.md` or `docs/`, leaving the `@AGENTS.md` import and Claude-specific content. Don't create a `CLAUDE.md` otherwise.
5. Offer once to commit a copy of this skill (without its `.git` and `tests/`) to `.claude/skills/project-docs/`, so collaborators' Claude Code sessions have it.

## 4. Integrate existing docs

- Replace read orders, layout tables, current-state lines and environment facts in existing docs with links to their one home.
- Fix wrong facts in place, README included. Where a fact's home is elsewhere, correct it with a link rather than restating it.
- Move context material where it fits, except files that code opens by path, and list it in the hub; ask when unsure.
- Anything that would lose information asks first, as listed in SKILL.md § Changing existing docs.
- Docs of finished work (task cards, plans, progress notes): list them with the spec each would condense into, and ask before condensing. Until then, name their glob in the hub.

## 5. Check

- `check_docs.py` reports no problems in the docs you created or restructured. List anything left elsewhere in your report.
- The entry file holds only what every session needs, and a `CLAUDE.md` beside it imports it.
- No version numbers or counts copied from code; values the code doesn't hold carry the date they were verified.
- No two docs give a read order, a layout table or current state.
