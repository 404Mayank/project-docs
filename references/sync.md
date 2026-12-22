# Sync pass

Bring the docs back in line with the code.

## 1. Scope

- For each doc, find its last change (`git log -1 --format=%H -- <doc>`) and the code it covers (the hub's find-by-task and file map, or the paths it mentions).
- Check the doc when that code changed since (`git diff --stat <sha>..HEAD -- <paths>`) or has uncommitted changes.
- Without git, or when unsure, check every doc.
- When asked for a full check, cover every doc, not just the changed areas.

## 2. Check each claim

| Claim | How |
|:---|:---|
| Number or constant (version, timeout, count) | Find the value in code; compare. |
| Path or file | Confirm it exists. |
| Type, function, setting | Search the code for it. |
| Relative link | Confirm the target and the heading exist. |
| Current-state line | Compare with `git log` and open work. |
| "Outstanding" / TODO items | Drop or move the ones already done. |
| Code comments citing docs | Every `.md` they name still exists, at the section they name. |

Example: a doc says "minimum supported version 3.10" and the build manifest declares `>=3.12`. Replace the number with a pointer to the manifest, then run `check_docs.py --value '3.10'` and fix every other living doc that repeats it.

## 3. Fix

- Stale values: replace with a pointer. Where a doc owns the value (a spec) and the code differs, ask which is right.
- Repeated facts: keep one home, turn the others into links.
- Broken links and dead doc references in code comments: repoint them to the right doc and section. The checker finds most of them, not all: fix every one it lists and any others you see.
- Past log entries and context material: leave as written.

## 4. Report

List docs of finished work that could be condensed into a spec (`references/condense.md`), without condensing them. List what changed, per doc, and anything you could not verify (needs hardware, a running service, credentials, or a full run you didn't do).
