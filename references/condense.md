# Condense finished work

Turn the working docs of a finished feature into its spec.

The spec is the doc that owns the subject, or a new `docs/<feature>.md` when it needs more than a section. It holds:

- the intent: what the user wants from it and why, how it should behave and feel, and what they rejected, close to their words, with anything you inferred marked as inferred;
- how it behaves now, precisely enough to build against: states, inputs, edge cases, and its known limits;
- what it connects to: the parts that depend on it and the parts it depends on;
- how it's implemented: the design, the entry-point files and symbols, the invariants a change must keep;
- the decisions that shaped it, each with its stated reason;
- context a future agent needs to avoid repeating a mistake or undoing a deliberate choice: a rejected approach and why it failed, a trap, the dated figure that settled a question;
- how to verify it.

Leave out the rest: step plans, status updates, superseded versions, the order things were tried in, and raw results behind a settled conclusion. Git keeps them. Move open items to current state.

Then delete the task doc and repoint its links; no "history" copy stays in the docs. This needs no separate yes when the doc's full text is committed and it's the working doc of the feature you just finished; name what you condensed and the commit that still has the full text in your report. Ask first when the doc isn't committed, covers work you didn't do, or holds evidence for a question that's still open. The test: an agent who never saw this work could change the feature from the spec and the code alone, without breaking what the user cares about or retrying what failed. If you can't tell whether a fact is worth keeping, keep it in one line.
