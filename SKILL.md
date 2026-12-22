---
name: project-docs
description: "Keeps a project's agent-facing docs accurate — records decisions, project rules, fixes and state changes in the right doc as work happens, syncs docs with the code, reorganizes them, writes handoffs, and can set up an on-demand layout (AGENTS.md entry file, docs/DOCS.md hub, topic docs) when a repo has none or the user asks to organize it. Use when the repo's AGENTS.md or CLAUDE.md names this skill; when the task involves documentation — creating, updating, verifying, syncing, organizing or cleaning up docs, AGENTS.md, CLAUDE.md, READMEs or handoffs; or when you're about to record a decision, project rule, fix, gotcha or finished milestone in a repo's docs."
---

# Project docs

Terms: the *entry file* is the doc every session auto-loads: `AGENTS.md`, or `CLAUDE.md` in a repo that only has that. The *hub* is the repo's doc index (`docs/DOCS.md` in the target layout). The *maintenance line* is the "Keep docs current" line in `templates/AGENTS.md`. `<skill-dir>` is this skill's directory; it never goes into repo docs.

## Read before you build

Before implementing or changing a feature, read what the docs say about it, however clear the request sounds: what the user wants from it and why, how it should behave, what it connects to, and what was already tried. A request is often the short version of an intent the docs hold in full; build for that intent, not only for the words. If the two conflict, or the docs leave the intent open, say so before building.

Read only what the task needs. Start at the entry file, a handoff if one covers your work, and the hub row for your task; open the section it points to, then the code. Check a long doc's headings before opening it whole, and follow a link only when the task depends on it. Stop once you know the intent, the current behaviour, the constraints and decisions that bind your change, and how to verify it. A feature's spec holds its intent, current behaviour and reasons; open its task docs only when it leaves your question open. If there's no spec, the task docs are the only record: find what the user said and the latest result, and check any plan in them against the code, since it may have been replaced.

## Maintain as you go

Many changes need no doc change: a refactor, or a fix nobody would have to rediscover, that leaves every documented statement true. Don't write one to have something to show.

Record in the same change as the code, in the repo's own docs, layout and style. Send each fact to the doc that owns that kind of fact in this repo; the names below are typical, use the local equivalent. If no doc owns it yet, add it to the closest existing doc that describes the present (not a session log or changelog); create a new one only when nothing fits, and list it wherever the repo indexes its docs. In a repo with no docs, mention the fact in your report instead. A README counts as docs when it tracks the work or documents how the project works, not when it only introduces the project to its users.

| When | Goes to |
|:---|:---|
| The user states a standing rule for this project (it applies beyond this task) | Conventions; gotchas if it's an operational trap. A guardrail every session must respect ("ask before adding a dependency") also gets one line in the entry file; tell the user. So does how the user wants work on this project proposed, shown and judged. Preferences that would hold in any project go in your memory if you keep one; one-off instructions aren't recorded. |
| The user says what a feature is for, how it should behave or feel, or reacts to a result | That feature's spec, under its intent: a short quote of the words that carry the judgement (one or two per decision, not a transcript), the date and what they were looking at, then your reading, marked as yours. Quotation marks are for their exact words only; otherwise say it's a paraphrase. If they gave no reason, don't supply one. |
| A decision is agreed, including a design change asked for in review | The feature's spec, or the decisions doc if it spans features: what was decided, who decided it (the user, or an agent on its own), and the reason and rejected option if someone stated them. A revised decision replaces the old text (in a dated log, add a new entry instead); keep the old choice in one line, with the stated reason it was dropped, if someone could propose it again. Until the user agrees to something, write it as a proposal. If your choice departs from what the user asked for, or the repo's own data contradicts their reason, tell them. |
| A bug fix or review fix whose cause a future agent would otherwise have to rediscover | Implementation notes, filed by topic: symptom → cause → fix. |
| Specified behaviour changes (interface, CLI flags, file or data format, config) | That spec's source-of-truth doc, plus every other doc line describing the old behaviour: search for the name of what changed and for the group it belongs to, since lines like "supports all formats" or "the three backends" describe it without naming it. Include plans for work not built yet. |
| Something took real effort to figure out (build, environment, tooling) | Gotchas. |
| A feature or milestone is done | Its spec (§ Condense finished work) and its line in current state. |
| Work pauses, or reaches a verified checkpoint, and another session may need to continue it | One note in the task's existing doc: the last verified result, what's left or failed, the next step, and any uncommitted files needed to continue. Leave out what the plan already says. Replace the note when work resumes; remove it when work is done. If the task has no doc, don't create one for this. |
| A new file, module or type that agents will touch | The index or file map. |

The hub is an index: a row or a line per item. When a part of the project needs more than a few lines there, move them to its own spec and link it.

Each status fact (done, in progress, next) has one owner, and other docs link to it. When you update one, reread its whole section and fix anything your change made untrue, there and in other docs you may edit. If someone else owns the status, report the change to them.

When you brief another agent, name the doc sections it needs. If it will edit docs, also tell it to load this skill first (shell edits count).

During an ordinary task, touch only the docs covering what changed; mention unrelated stale facts you notice instead of fixing them. Broader cleanup belongs to a sync or an organize request.

If the docs cost you real effort or nearly misled you, say so once, briefly, with the fix you'd suggest; a layout that's only different from this skill's isn't a reason. On a yes, follow `references/bootstrap.md`.

After a milestone, check the docs covering its work once and fix what drifted.

Before finishing, move what stays true out of scratch files you made on your own initiative (TODO, PLAN, notes) and delete them. Leave files the user asked for and files you didn't create.

## Condense finished work

Once a feature, or a stage of it, is implemented and verified, condense its plans, logs and measurements into one spec, in the same change or right after: what the user wants from it, how it works now, how it's built, and the decisions and context worth keeping. Git keeps the rest. Follow `references/condense.md`.

## Writing rules

These apply to agent-facing docs: the entry file, the hub and `docs/`. Human-facing docs such as a README keep their own voice; keep their facts correct and their links working.

- One home per fact. Elsewhere, one line and a link.
- Values the code owns (versions, counts, constants, test totals) are named, not copied, because a copy goes stale with nothing to flag it: "retry limit: `MAX_RETRIES` in `config/defaults.json`", not "retry limit: 5". This holds when editing an existing line too, whatever its style. A doc that owns a value states it: a format spec defines the maximum record size, and the code is checked against it. A value the code doesn't hold (a timing, an external limit) carries the date it was verified: "full test suite takes ~6 min (verified 2026-03-02)". Beside the name, a spec may give a value the user picked, or a rounded size the behaviour can't be understood without ("steps down after about 2 s (`SPAN`)").
- Code paths in backticks are relative to the repo root, so an agent can open them without knowing where the doc sits. Markdown links are relative to the file they're in, so they render.
- Commands say where to run them and what they need first ("`cd tools && ./run-tests`, after the one-time setup in gotchas", not a bare `./run-tests`).
- Record rejected alternatives where a reader will look for them: `### Settings in one config file (NOT environment variables)` in a decisions doc, the doc's own note style elsewhere.
- Point to code paths, not only to other docs; for a decision, to the switch, list or flag that enforces it.
- Living docs describe the present, organized by topic. Chronology (PR or change numbers, session history) stays in Git; a commit cited as the source of a fact is fine. If the repo keeps a log or changelog, its past entries record what was true then: leave them as written.
- Write for an agent: tables and short bullets, no narration.

## Changing existing docs

In a sync or an organize, move, rename and split docs, updating every link to a moved or renamed doc in the same change. Fix wrong facts, rewrite stale passages and turn duplicates into links as the work needs. Before turning a duplicate into a link, condensing a doc or moving content out of it, carry each fact only it had into a doc that keeps it. Apart from condensing work that's being closed now (above), anything that would lose information asks first: deleting a doc, merging docs, removing recorded results, or substantially rewriting what a doc says. A changed path or limit is a fix; changing what a convention requires, reversing a decision or rewording how a doc describes the product is a rewrite, unless the user made that change in this conversation.

Context material — files kept in the repo that record or feed something rather than describe the current code, such as scaffolding, prompts the code loads or research that outlives one feature — keeps its content as is. Moving it is organize work. A file that code opens by path stays where it is: search for its name and folder before moving any file.

## Verifying

Check every number, path, symbol and cross-link you write or touch against the code, and confirm every statement of what code does or why something happens by reading the code it describes. Before finishing a task that touched docs:

- Run `python3 <skill-dir>/scripts/check_docs.py <repo> --base <commit the work started from>`, without `--base` when there is no such commit and in a sync or an organize. `--help` explains the output and the options for replaced values and for files to leave out. It finds broken links, anchors, paths and doc references and nothing else: whether a statement is true, or two docs agree, is yours to check.
- Fix every problem your work added, and say how many older ones there are; fix those only in a sync or an organize. Report problems from other people's changes to them.
- Pass `--exclude '<glob>'` for history, context material and other people's plans (the hub names the repo's globs if it has any), and leave those files as they are. Never exclude a doc you wrote or edited, and after moving or renaming something run once without it.

## Procedures

- Setting up docs, or reorganizing after the user agreed: `references/bootstrap.md`, which has the target layout.
- Asked to sync the docs, or to update them in general: `references/sync.md`. A request that names a file, section or fact is an ordinary edit of that.
- Asked whether docs are current: do the scope and check steps of `references/sync.md` and report what's stale; don't fix it unless asked.
- Asked for a handoff: `references/handoff.md`.
