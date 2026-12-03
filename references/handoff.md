# Handoff

Write when the user asks, where the repo already keeps handoffs, otherwise as `HANDOFF.md` at the repo root. If a handoff for this same work exists, update it rather than adding a second; leave handoffs for other work alone. No other doc references it, so deleting it leaves no broken link.

## Opening

> Temporary handoff for the next agent: what's in progress and how to continue. Not project documentation; delete when the work lands.

## Contents

- First line: load the `project-docs` skill, where available, before the first doc edit.
- Goal, and why the work paused.
- Next action, blockers, and what's done but not verified, stated here in full.
- State: link to the exact sections that already hold it, and add only what they lack.
- Plan: if a doc already holds the plan and it's current, link to it and list only what changed since. Otherwise, steps with `file:line` targets, each naming the function or symbol at that line so it can still be found after edits shift the lines.
- Findings, risks and failed approaches that no doc holds yet, with why each failed.
- Open questions for the user, with your recommendation.
- Files the work touches, and whether that overlaps other open work.

Write it so the next agent doesn't re-derive anything already worked out. Durable facts already settled (decisions, gotchas) go in their owning docs, not only here. Changes still in progress stay out of living docs: list the docs to update once they land.
