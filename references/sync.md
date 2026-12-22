# Sync docs with the code

When asked only whether docs are current, do steps 1, 2 and 4.

1. **Scope.** Check each doc whose code changed since the doc's last commit, or has uncommitted changes. Check every doc when asked for a full pass, without Git, or when unsure.
2. **Check** each claim against its source:
   - values, paths, symbols and behaviour against the code
   - links against their target and heading
   - current state and TODOs against `git log` and open work
   - docs against each other
   - code comments that cite docs against the doc and section they name
3. **Fix.**
   - Replace a stale value with a pointer, then run `check_docs.py --value '<old value>'` to find other docs that repeat it. If a spec and the code disagree, ask which is right.
   - Keep one home for a repeated fact and link the others.
   - Repoint broken links and dead citations.
4. **Report** what changed or is stale, per doc; what you couldn't verify; and finished work that could be condensed.
