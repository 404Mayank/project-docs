# Set up or reorganize docs

Changing the layout of an existing doc set needs the user's yes. For one part that has grown too big, use `references/structure.md`.

## Target layout

| Layer | File | Holds |
|:---|:---|:---|
| Entry file | `AGENTS.md` at the repo root | What the project is, links to the hub and key docs, guardrails and how the user wants to work (one line each), facts every session needs, the last two paragraphs of `templates/AGENTS.md`. |
| Claude entry | `CLAUDE.md`, only if the repo already has one | `@AGENTS.md` first (`@../AGENTS.md` in `.claude/CLAUDE.md`), then what only Claude Code needs. If a `CLAUDE.local.md` or a parent folder's `CLAUDE.md` stops `AGENTS.md` from loading, tell the user. |
| Hub | `docs/DOCS.md` | Indexes by situation, task, code and doc, plus current state. One line per item. |
| Specs | `docs/<feature>.md` | One per feature or part too big for a section elsewhere, laid out as in `references/structure.md`. |
| Topic docs | `docs/*.md` | One subject each: gotchas, conventions, decisions that span features, implementation notes. |
| Context material | `docs/context/`, or where it already lives | Listed in the hub. |
| README | `README.md` | For people: what it is, setup, links. |

Open the hub, specs and topic docs with a one-line blockquote: what the doc is the source of truth for.

## Steps

1. **Survey** the structure and entry points; how to build, run and test, and from where; every `.md`; decisions stated in commits, config and comments; traps such as version pins and silent setup failures.
2. **Plan** what to create, what moves where, and which docs keep their subject. An existing hub or index stays the index, and an existing doc stays the home for its subject.
3. **Create** from `templates/`, only what has content now:
   - Fill find-by-task with tasks agents will do in this repo, pointing to real code paths.
   - Record only decisions and reasons the sources state; otherwise write "reason not recorded".
   - Write conventions from what the code does or the user said.
   - Move what every agent needs from an existing `CLAUDE.md` into `AGENTS.md` or `docs/`.
4. **Integrate** existing docs: turn repeated facts into links, fix wrong ones in place, list context material in the hub. List finished task docs with the spec each would become, and ask before condensing; until then, name their glob in the hub.
5. **Check:** `check_docs.py` reports nothing in the docs you touched, and no two docs give a read order, a layout table or current state.
6. **Offer once** to commit a copy of this skill, without `.git`, `tests/` and `README.md`, to `.agents/skills/project-docs/`. If the repo is used with Claude Code, also commit a relative symlink to it at `.claude/skills/project-docs`.
