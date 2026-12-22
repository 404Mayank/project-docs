---
name: project-docs
description: "Keeps a project's agent-facing docs accurate and lean: records what the user wants, decisions, rules, fixes and state in the right doc, condenses finished features into specs, syncs docs with the code, writes handoffs, and sets up or reorganizes docs. Use when AGENTS.md or CLAUDE.md tells you to load it; when creating, updating, checking, organizing or cleaning up docs, AGENTS.md, CLAUDE.md, READMEs or handoffs; or when you're about to record a decision, project rule, fix, gotcha or finished milestone in a repo's docs."
---

# Project docs

Goal: an agent who never saw the earlier work can build what the user means from the docs and the code.

- **Entry file:** loaded every session. `AGENTS.md`, or `CLAUDE.md` in a repo that only has that.
- **Hub:** the doc index, `docs/DOCS.md` by default.
- **Spec:** the doc that owns one feature or part: its intent, behaviour, design and decisions.

Use the repo's own docs, layout and style, and its rules on who edits what. If a doc isn't yours to edit, send its owner the text.

## Before building

1. Read what the docs say about the feature: what the user wants from it and why, how it should behave, what was tried.
2. Read only what the task needs: entry file, any handoff, hub row, the section it points to, then the code. Without a spec, use the task docs and check their plans against the code.
3. Build for the intent, not only the words of the request. If they conflict, say so first. If the docs give no intent, state your reading and go on.

## While working

Record in the same change as the code. If every documented statement is still true and nobody would have to rediscover anything, change no docs.

| When | Do |
|:---|:---|
| The user says what a feature is for or how it should feel, or reacts to a result | Put it in the spec, or the task's doc until there is one; never only in a status line or handoff. Give a short quote, the date and what they were looking at, then your reading, marked as yours. Quotation marks are for exact words only. Don't supply a reason they didn't give. |
| A decision is made | Put it in the spec, or the decisions doc if it spans features: what, who decided (the user, an agent, or an agent's proposal the user accepted) and the stated reason. Replace the old text. Keep a dropped option in one line if someone could propose it again. Mark anything not agreed as a proposal. Tell the user if your choice departs from what they asked. |
| The user sets a rule for the project, including how they want work proposed, shown or judged | Conventions, plus one line in the entry file if every session needs it. |
| Behaviour changes | Update its spec and every other line describing the old behaviour, unbuilt plans included. Search for its name and its group ("all formats", "the three backends"). |
| A cause or trap took real effort to find | Gotchas or implementation notes: symptom, cause, fix. |
| Work pauses | A note in the task's doc: last verified result, what's left, next step, uncommitted files. Remove it when work resumes. |
| A feature, or a stage of it, is finished and verified | Condense its working docs into its spec: `references/condense.md`. |

- Keep the hub to one line per item. Give a part that needs more its own spec.
- Fix what your change made untrue. Mention other stale facts instead of fixing them.
- When briefing an agent, name the doc sections it needs and pass on what the user said in their words.
- Delete your own scratch files once their lasting facts have a home.

## Writing

- One home per fact; elsewhere, one line and a link.
- Describe the present. Leave past log and changelog entries as written.
- Name values the code owns, don't copy them: "`MAX_RETRIES` in `config/defaults.json`". Add a rounded size if the behaviour is unclear without it: "after about 2 s (`SPAN`)". Date values the code doesn't hold.
- Write code paths from the repo root. Say where a command runs and what it needs first.
- Keep agent docs short, without narration. Keep a README in its own voice.

## Ask first

- Deleting or merging docs, removing recorded results, or changing what a decision or convention says, unless the user just did or `references/condense.md` allows it.
- Leave prompts the code loads, scaffolding and shared research as they are. Don't move a file the code opens by path.

## Before finishing

1. Check what you wrote against the code, and what you attribute to the user against its source.
2. Run `python3 <skill-dir>/scripts/check_docs.py <repo> --base <commit the work started from>`. Fix what your work broke; report how many older problems there are. Options, such as `--exclude '<glob>'` for history, are in `--help`.

## Other jobs

| Job | Follow |
|:---|:---|
| Set up docs, or reorganize them once the user agrees | `references/bootstrap.md` |
| Sync the docs, or check whether they're current (report only) | `references/sync.md` |
| Write a handoff | `references/handoff.md` |
