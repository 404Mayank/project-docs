# Turn finished work into its spec

Do this once per feature or stage, from its working docs. Afterwards, edit the spec as things change; don't summarize it again. For its layout, see `references/structure.md`.

Done when an agent who never saw the work could change the feature from the spec and the code, without breaking what the user cares about or retrying what failed.

## Keep

- Intent: what the user wants and why, how it should behave and feel, in their words where the sources have them.
- Behaviour now, precise enough to build against: states, inputs, edge cases, limits, and what it connects to.
- Design: entry-point files and symbols, and what a change must keep true.
- Decisions, with who made them and why, including why each threshold has its value. If the result departs from what the user asked, say so and add it to current state as a question for them.
- Rejected options someone could propose again, and why they failed.
- The dated figure that settled a question, and what has changed since.
- How to verify it. Keep past manual checks as a list to rerun, with their dates.

## Leave out

Plans, status updates, superseded versions, the order things were tried in, and raw results behind a settled question. Keep a doc that holds evidence for an open one. Move open items to current state. If unsure about a fact, keep what the user said and what someone would try again.

## Before deleting a doc

1. Confirm its full text is committed.
2. Reread it for reasons, limits and user statements the spec lacks.
3. Search status, handoff and decision docs, and their Git history (`git log -S'<term>' -- <doc>`), for what the user said about the feature.
4. If it also covers something else, take out only this feature's part.
5. Search the repo, code comments included, for its name and its bare ID. Repoint links; if code cites the ID, name the commit with the full text in the spec.

Whoever closes the work does this without asking, and names the removed docs and the commit in the report. For work closed earlier, go one feature at a time, starting with the one about to change, and ask first: its docs, their fate, and what would be dropped.
