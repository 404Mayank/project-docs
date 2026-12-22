# Structure docs

## Spec

Start simple: a few paragraphs, or a section in an existing doc. Put the intent first, then how it behaves, what a change must keep true, and how to verify it.

Leave the layout alone until a part grows too big to find things in. Then reorganize only that part:

- Put what most changes need at the front, with a table of which section to read for which change.
- Give it its own file if it can be used without the rest. Name the file and its headings after what an agent would search for.
- Leave a line and a link where it used to be, saying what's there and when to read it. Add it to the hub's task row, and link it from related specs.
- Repoint every link and code comment that led to the old place. An agent starting at the entry file should reach it by following links.
- Move facts, don't shorten them. Remove one only when it's untrue, replaced or already stated elsewhere.

## Hub

- One line per item: where to go for a task, a part or a doc, and what's in progress, next or open.
- Give a part that needs more its own spec.

## Details

- Name values the code owns, don't copy them: "`MAX_RETRIES` in `config/defaults.json`". Add a rounded size if the behaviour is unclear without it: "after about 2 s (`SPAN`)". A table of options may state their defaults.
- Date values the code doesn't hold.
- Write code paths from the repo root. Say where a command runs and what it needs first.
- Keep agent docs free of narration. Keep a README in its own voice.
- Leave past log and changelog entries as written.

## Ask first

- Ask before deleting or merging docs, removing recorded results, or changing what a decision or convention says, unless the user just did or `references/condense.md` allows it.
- Leave prompts the code loads, scaffolding and shared research as they are. Don't move a file the code opens by path.
