# Condense finished work

Turn the working docs of a finished feature into its spec: the doc that owns the subject, or a new `docs/<feature>.md` when it needs more than a section.

The spec holds:

- the intent: what the user wants from it and why, how it should behave and feel. Quote them where the sources have their words, with the date and what they were looking at, then your reading, marked as yours. A paraphrase never gets quotation marks;
- how it behaves now, precisely enough to build against: states, inputs, edge cases, known limits;
- what it connects to, in both directions;
- how it's implemented: the design, the entry-point files and symbols, the invariants a change must keep;
- the decisions, each with its stated reason and who made it: the user, an agent, an agent's proposal the user accepted, or unknown. If the result departs from what the user asked for, say so and add it to current state as a question for them;
- why each threshold or limit has its value, and what moving it does; where a code comment already says so, name the constant and point there;
- rejected options someone could propose again, with why they failed, and proposals nobody accepted, marked as such;
- the dated figure that settled a question, and what has changed since it was taken;
- how to verify it.

If it's long, put what most changes need first: the intent, the behaviour in brief, the invariants, how to verify, and which section to read for which change. Move facts there instead of repeating them; the brief only names what a section below explains. Leave to code comments what only someone editing that line needs.

Leave out step plans, status updates, superseded versions, the order things were tried in, and raw results behind a settled conclusion. Git keeps them. Move open items and unrun checks to current state.

Before deleting a doc, reread it once for reasons, limits and user statements the spec lacks. If it also covers something else, take out only this feature's part. Then search the repo, code comments included, for its name and its bare ID: the checker sees only links and paths. If code cites the ID, one line in the spec names the commit with the full text.

Whoever closes the work may delete its docs without asking, once their full text is committed; the report names them and the commit. For docs of work closed earlier, ask once for the whole batch: each doc, its fate, and what would be dropped. Keep a doc that holds evidence for an open question.

The test: an agent who never saw this work could change the feature from the spec and the code alone, without breaking what the user cares about or retrying what failed. If you can't tell whether a fact is worth keeping, keep it in one line.
