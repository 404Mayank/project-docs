---
name: project-docs
description: "Keeps a project's agent-facing docs accurate — records decisions, project rules, fixes and state changes in the right doc as work happens, syncs docs with the code, reorganizes them, writes handoffs, and can set up an on-demand layout (AGENTS.md entry file, docs/DOCS.md hub, topic docs) when a repo has none or the user asks to organize it. Use when the repo's AGENTS.md or CLAUDE.md names this skill; when the task involves documentation — creating, updating, verifying, syncing, organizing or cleaning up docs, AGENTS.md, CLAUDE.md, READMEs or handoffs; or when you're about to record a decision, project rule, fix, gotcha or finished milestone in a repo's docs."
---

# Project docs

Terms: the *entry file* is the doc every session auto-loads: `AGENTS.md`, or `CLAUDE.md` in a repo that only has that. The *hub* is the repo's doc index (`docs/DOCS.md` in the target layout). The *maintenance line* is the "Keep docs current" line in `templates/AGENTS.md`. `<skill-dir>` is this skill's directory; it never goes into repo docs.

## Read before you build

Before implementing or changing a feature, read what the docs say about it, however clear the request sounds: what the user wants from it and why, how it should behave, what it connects to, and what was already tried. A request is often the short version of an intent the docs hold in full; build for that intent, not only for the words. If the two conflict, or the docs leave the intent open, say so before building.

Read only what the task needs. Start at the entry file and the hub row for your task, open the section it points to, then the code. Check a long doc's headings before opening it whole, and follow a link only when the task depends on it. Stop once you know the intent, the current behaviour, the constraints and decisions that bind your change, and how to verify it. A feature's spec says how it works now; task docs and history only explain how it got there, so open them when the spec leaves your question open or you're about to reopen a decision.

## Maintain as you go

Many changes need no doc change: a refactor, or a fix nobody would have to rediscover, that leaves every documented statement true. Don't write one to have something to show.

Record in the same change as the code, in the repo's own docs, layout and style. Send each fact to the doc that owns that kind of fact in this repo; the names below are typical, use the local equivalent. If no doc owns it yet, add it to the closest existing doc that describes the present (not a session log or changelog); create a new one only when nothing fits, and list it wherever the repo indexes its docs. In a repo with no docs, mention the fact in your report instead. A README counts as docs when it tracks the work or documents how the project works, not when it only introduces the project to its users.

| When | Goes to |
|:---|:---|
| The user states a standing rule for this project (it applies beyond this task) | Conventions; gotchas if it's an operational trap. A guardrail every session must respect ("ask before adding a dependency") also gets one line in the entry file; tell the user. Personal preferences about how you work go in your memory if you keep one, not the repo; one-off instructions aren't recorded. |
| The user says what a feature is for, how it should behave or feel, or reacts to a result | That feature's spec, under its intent: what they want and why, close to their words. If they gave no reason, don't supply one. |
| A decision is agreed, including a design change asked for in review | Decisions: what was decided, plus the user's reason and the rejected option only if someone stated them. A revised decision replaces the old text (in a dated log, add a new entry instead). Keep the old choice only if it explains code or data that still exists, and call it superseded, not rejected. If the repo's own data contradicts the reason, tell the user. |
| A bug fix or review fix whose cause a future agent would otherwise have to rediscover | Implementation notes, filed by topic: symptom → cause → fix. |
| Specified behaviour changes (interface, CLI flags, file or data format, config) | That spec's source-of-truth doc, plus every other doc line describing the old behaviour: search for the name of what changed and for the group it belongs to, since lines like "supports all formats" or "the three backends" describe it without naming it. |
| Something took real effort to figure out (build, environment, tooling) | Gotchas. |
| A feature or milestone is done | Its spec (§ Condense finished work) and its line in current state. |
| Work pauses, or reaches a verified checkpoint, and another session may need to continue it | One note in the task's existing doc: the last verified result, what's left or failed, the next step, and any uncommitted files needed to continue. Leave out what the plan already says. Replace the note when work resumes; remove it when work is done. If the task has no doc, don't create one for this. |
| A new file, module or type that agents will touch | The index or file map. |

The hub is an index: a row or a line per item. When a part of the project needs more than a few lines there, move them to its own spec and link it.

Each status fact (done, in progress, next) has one owner, and other docs link to it. When you update one, reread its whole section and fix anything your change made untrue, there and in other docs you may edit. If someone else owns the status, report the change to them.

When you brief another agent, name the doc sections it needs. If it will edit docs, also tell it to load this skill before its first doc edit (shell edits count). An agent given sections starts there and follows links only when its task needs them. Use the hub when the starting point is unclear.

During an ordinary task, touch only the docs covering what changed; mention unrelated stale facts you notice instead of fixing them. Broader cleanup belongs to a sync or an organize request.

Suggest further doc work when it would spare the next agent real effort or a likely mistake, and say once, briefly, what you ran into. For example, it's worth raising when you had to dig through code for something the docs should have pointed to, when a rule every session needs has nowhere they'd see it, or when nothing in the repo tells agents to keep the docs current. It isn't when the repo is simply organized or named differently from the layout in `references/bootstrap.md`, or when the change would only be tidier. On a yes, follow `references/bootstrap.md` to reorganize, or `templates/AGENTS.md` for an entry file and the maintenance line.

After a milestone, check the docs covering its work once and fix what drifted.

Scratch files you made on your own initiative this session (TODO, PLAN, notes) are fine while working; before finishing, move what will stay true into the doc that owns it and delete them. Keep files the user asked for, a handoff included, and leave scratch files you didn't create alone.

## Condense finished work

Building a feature leaves plans, attempts, progress notes and measurements behind. Once it, or a stage of it, is implemented and verified, condense them into one spec in the same change or right after: what the user wants from it, how it works now, how it's built, and the decisions and context worth keeping. The rest stays in Git, not in the docs. Follow `references/condense.md`, which says what to keep and when to ask first.

## Writing rules

These apply to agent-facing docs: the entry file, the hub and `docs/`. Human-facing docs such as a README keep their own voice; keep their facts correct and their links working.

- One home per fact. Elsewhere, one line and a link.
- Values the code owns (versions, counts, constants, test totals) are named, not copied, because a copy goes stale with nothing to flag it: "retry limit: `MAX_RETRIES` in `config/defaults.json`", not "retry limit: 5". This holds when editing an existing line too, whatever its style. A doc that owns a value states it: a format spec defines the maximum record size, and the code is checked against it. A value the code doesn't hold (a timing, an external limit) carries the date it was verified: "full test suite takes ~6 min (verified 2026-03-02)".
- Code paths in backticks are relative to the repo root, so an agent can open them without knowing where the doc sits. Markdown links are relative to the file they're in, so they render.
- Commands say where to run them and what they need first ("`cd tools && ./run-tests`, after the one-time setup in gotchas", not a bare `./run-tests`).
- Record rejected alternatives where a reader will look for them: `### Settings in one config file (NOT environment variables)` in a decisions doc, the doc's own note style elsewhere.
- Point to code paths, not only to other docs; for a decision, to the switch, list or flag that enforces it.
- Living docs describe the present, organized by topic. Chronology (PR or change numbers, session history) stays in Git; a commit cited as the source of a fact is fine. If the repo keeps a log or changelog, its past entries record what was true then: leave them as written.
- Write for an agent: tables and short bullets, no narration.

## Changing existing docs

In a sync or an organize, move, rename and split docs, updating every link to a moved or renamed doc in the same change. Fix wrong facts, rewrite stale passages and turn duplicates into links as the work needs. Before turning a duplicate into a link, condensing a doc or moving content out of it, carry each fact only it had into a doc that keeps it. Apart from condensing work you just finished (above), anything that would lose information asks first: deleting a doc, merging docs, removing recorded results, or substantially rewriting what a doc says. A changed path or limit is a fix; changing what a convention requires, reversing a decision or rewording how a doc describes the product is a rewrite, unless the user made that change in this conversation.

Context material — files kept in the repo that record or feed something rather than describe the current code, such as research notes, scaffolding or prompts the code loads — keeps its content as is. Moving it is organize work. A file that code opens by path stays where it is: search for its name and folder before moving any file.

## Verifying

Check every number, path, symbol and cross-link you write or touch against the code, and confirm every statement of what code does or why something happens by reading the code it describes. Before finishing a task that touched docs:

- Run `python3 <skill-dir>/scripts/check_docs.py <repo> --base <commit the work started from>` (whatever the project's language; leave `--base` out without Git, before the first commit, and in a sync or an organize). It lists the problems added since that commit, including links broken in files you didn't edit, and counts the older ones. It checks links, anchors, paths and doc references, not line numbers or symbol names. A clean run says nothing about whether a description is true or two docs agree: that's yours to check. When you replaced a value, add `--value '<old value>'` with a distinctive value (`1.4.2`, not `5`) to find other docs still repeating it.
- Fix every problem your work added. If other people's changes are in the same checkout, report theirs to them. Say how many older problems there are; fix those only in a sync or an organize.
- After a rename, a doc's old problems are listed as new. "Not compared" means the target isn't in the commit (a submodule, a git-ignored file, a file outside the repo): check whether your work broke it.
- A note means Git ignores the path and it doesn't exist here. Build output is fine; if readers need the file, say so in your report.
- Hits in history, context material, past log entries, and plans, handoffs or prompt templates you aren't working on are expected: leave those files as they are and pass `--exclude '<glob>'`, which counts their findings in one line instead of listing them. The hub names the repo's globs if it has any. Don't exclude a doc you wrote or edited, and if you moved or renamed something, run once without `--exclude` to catch links you broke there.

## Procedures

- Setting up docs, or reorganizing after the user agreed: `references/bootstrap.md`, which has the target layout.
- Asked to sync the docs, or to update them in general: `references/sync.md`. A request that names a file, section or fact is an ordinary edit of that.
- Asked whether docs are current: do the scope and check steps of `references/sync.md` and report what's stale; don't fix it unless asked.
- A feature or stage is finished: `references/condense.md`.
- Asked for a handoff: `references/handoff.md`.
