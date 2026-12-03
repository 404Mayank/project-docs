#!/usr/bin/env python3
"""Check a repo's docs: relative links and anchors, backticked paths, doc references in other files.

Usage: check_docs.py [repo] [--base REF] [--value TEXT ...] [--exclude GLOB ...]
  --base     list only problems that aren't in commit REF, and count the older ones (REF: where the work started,
             e.g. HEAD). It catches links broken from unchanged files. Uncommitted and untracked docs are included.
  --value    report every doc line that still contains TEXT as a whole token (e.g. an old version number)
  --exclude  skip files whose repo-relative path matches GLOB (e.g. 'docs/context/*', 'PLAN.md')
Docs checked: every *.md / *.mdx in the repo (tracked or untracked, not git-ignored) outside vendored and
build folders. Anchors follow GitHub's heading slugs.
Backticked paths are checked when they contain a "/"; they should be relative to the repo root. A README may
also point into its own folder (a package README describing its own files).
Skills committed under .claude/skills/ are skipped.
Doc references (*.md, optionally #section) in any other text file are checked too.
A backticked path that Git ignores and that doesn't exist is listed as a note: it may be build output, or a file
the docs need that was never committed.
Exit status 2 if REF is unknown. Exit status 1 if any link, anchor, path or doc reference is broken, or any --value is still present.
"""
import argparse
import fnmatch
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

FILE_EXTS = set("py ts tsx js jsx mjs cjs json md mdx yaml yml toml txt cfg ini html css scss sh kt kts java scala "
                "go rs rb php cs dart vue svelte sql csv lock xml gradle example ipynb swift c cc h cpp hpp env "
                "proto tf lua ex exs hs".split())
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "build", "dist", "vendor", "third_party", "__pycache__",
             ".gradle", "target", "Pods", "bin", "obj", ".dart_tool", "_build", "deps", ".tox", ".next"}
DOC_EXTS = {".md", ".mdx"}
MAX_BYTES = 2_000_000
LINK = re.compile(r"\]\(((?:\\\)|[^)\s])+)(?:\s+\"[^\"]*\")?\)")
REF_DEF = re.compile(r"^ {0,3}\[(?!\^)[^\]]+\]:\s*<?([^\s>]+)>?(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*$")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
DOC_REF = re.compile(r"(?<![:\w/.-])([\w./-]+\.md)(?:#([\w.-]+))?\b")
DESIGN_TOKEN = re.compile(r"\b(\w+)\.(?:xxs|xs|sm|lg|xl|xxl|xxxl)\b")


def run_git(repo, *args, env=None):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=env)


def repo_files(repo):
    out = run_git(repo, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    paths = [repo / p for p in out.stdout.split("\0") if p] if out.returncode == 0 else repo.rglob("*")
    return [p for p in paths if p.is_file() and not SKIP_DIRS & set(p.relative_to(repo).parts)
            and not p.relative_to(repo).as_posix().startswith(".claude/skills/")
            and p.stat().st_size < MAX_BYTES]


def prose_lines(text):
    """Yield (line_no, line) outside fenced code blocks."""
    fence = None
    for i, line in enumerate(text.splitlines(), 1):
        m = re.match(r"\s*(```|~~~)", line)
        if m:
            fence = None if fence == m.group(1) else (fence or m.group(1))
            continue
        if fence is None:
            yield i, line


def slug(heading):
    h = re.sub(r"\{#[^}]*\}", "", heading)
    h = re.sub(r"[`*]", "", h.strip().lower())
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


def anchors(text):
    found, seen = set(), {}
    for _, line in prose_lines(text):
        m = re.match(r"#{1,6}\s+(.+?)\s*#*$", line)
        if m:
            s = slug(m.group(1))
            n = seen.get(s, 0)
            found.add(s if n == 0 else f"{s}-{n}")
            seen[s] = n + 1
    found |= {a.lower() for a in re.findall(r"\{#([^}\s]+)\}", text)}
    found |= {a.lower() for a in re.findall(r"<a\s+(?:id|name)=\"([^\"]+)\"", text)}
    return found


def resolve(repo, base, path):
    return (repo / path.lstrip("/")) if path.startswith("/") else (base / path)


def check_path(repo, doc, token, files_by_name, top_names):
    """Return (problem, note), each None if there is nothing to report."""
    t = token.rstrip("/").split("#")[0].split(":")[0]
    if (not t or "/" not in t or any(c in t for c in "*<>{}()") or "..." in t
            or t.startswith(("http", "-", "$", "@", "/", "~"))):
        return None, None
    name = Path(t).name
    ext = Path(t).suffix.lstrip(".").lower() or (name[1:].split(".")[-1] if name.startswith(".") else "")
    if not (t.split("/")[0] in top_names or ext in FILE_EXTS):
        return None, None
    if (repo / t).exists():
        return None, None
    if run_git(repo, "check-ignore", "-q", t).returncode == 0:
        return None, None if (doc.parent / t).exists() else f"git-ignored and missing here `{token}`"
    if (doc.parent / t).exists():
        if doc.stem.lower() == "readme" and not t.startswith(".."):
            return None, None
        return f"path not relative to repo root `{token}` (resolves from the doc)", None
    elsewhere = [f for f in files_by_name.get(name, []) if f.as_posix().endswith("/" + t)]
    if elsewhere:
        return f"path not relative to repo root `{token}` (found at {elsewhere[0].relative_to(repo)})", None
    return f"path not found `{token}`", None


def collect(repo, exclude, top_names, values=()):
    """Return (doc count, problems, notes, stale); problems and notes are (file, line number, message).

    top_names: the top-level names that make a backticked token count as a path. The --base copy uses the real
    repo's names, because the copy has no git-ignored folders.
    """
    all_files = repo_files(repo)
    files = [f for f in all_files
             if not any(fnmatch.fnmatch(f.relative_to(repo).as_posix(), g) for g in exclude)]
    files_by_name = {}
    for f in all_files:
        files_by_name.setdefault(f.name, []).append(f)
    text = {}
    for f in files:
        raw = f.read_bytes()
        if b"\0" not in raw[:8192]:
            text[f] = raw.decode("utf-8", errors="ignore")
    docs = [f for f in text if f.suffix in DOC_EXTS]
    doc_anchors = {}
    problems, notes, stale = [], [], []

    def check_target(base, target):
        path, _, anchor = target.partition("#")
        dest = resolve(repo, base, unquote(path)).resolve() if path else None
        if dest is not None and not dest.exists():
            return f"broken link {target}"
        if anchor and (dest is None or dest.suffix in DOC_EXTS):
            src = dest or base
            if src not in doc_anchors:
                doc_anchors[src] = anchors(text.get(src) or src.read_text(errors="ignore"))
            if unquote(anchor).lower() not in doc_anchors[src]:
                return f"missing anchor {target}"
        return None

    for d in docs:
        rel = d.relative_to(repo)
        for i, line in prose_lines(text[d]):
            for target in LINK.findall(re.sub(r"`[^`]*`", "", line)) + REF_DEF.findall(line):
                target = target.replace("\\", "")
                if SCHEME.match(target):
                    continue
                p = check_target(d if target.startswith("#") else d.parent, target)
                if p:
                    problems.append((rel, i, p))
            for token in re.findall(r"`([^`]+)`", line):
                if " " not in token:
                    p, note = check_path(repo, d, token, files_by_name, top_names)
                    if p:
                        problems.append((rel, i, p))
                    if note:
                        notes.append((rel, i, note))
        for v in values:
            pat = re.compile(r"(?<![\w.])" + re.escape(v) + r"(?!\w|\.\d)")
            for i, line in enumerate(text[d].splitlines(), 1):
                if pat.search(line):
                    stale.append(f"{rel}:{i}: still contains {v!r}: {line.strip()[:110]}")

    doc_names = {f.name for f in all_files if f.suffix in DOC_EXTS}
    tokens = set()
    for f, t in text.items():
        if f.suffix not in DOC_EXTS:
            tokens |= set(DESIGN_TOKEN.findall(t))
    for f, t in text.items():
        if f.suffix in DOC_EXTS:
            continue
        rel = f.relative_to(repo)
        for i, line in enumerate(t.splitlines(), 1):
            for ref, anchor in DOC_REF.findall(line):
                if "/" not in ref and Path(ref).stem in tokens:
                    continue
                if "/" in ref:
                    targets = [c for c in (repo / ref, f.parent / ref) if c.exists()][:1]
                else:
                    targets = files_by_name.get(ref, []) if ref in doc_names else []
                if not targets:
                    problems.append((rel, i, f"cites missing doc {ref}"))
                elif anchor and all(check_target(c.parent, f"{c.name}#{anchor}") for c in targets):
                    problems.append((rel, i, f"cites missing section {ref}#{anchor}"))
    return len(docs), problems, notes, stale


def checkout(repo, ref, dest):
    """Write commit ref's files to dest as a new Git repo, without touching the repo's own index or files."""
    env = {**os.environ, "GIT_INDEX_FILE": str(dest / "index")}
    if run_git(repo, "read-tree", f"{ref}^{{commit}}", env=env).returncode != 0:
        return None
    tree = dest / "tree"
    tree.mkdir()
    top = run_git(repo, "rev-parse", "--show-toplevel").stdout.strip()
    run_git(top, "checkout-index", "-a", f"--prefix={tree}/", env=env)
    run_git(tree, "init", "-q")
    return tree / run_git(repo, "rev-parse", "--show-prefix").stdout.strip()


def split_new(found, old):
    """Return the entries of found that aren't in old, and how many are. Line numbers don't matter."""
    left = Counter((rel, msg) for rel, _, msg in old)
    new = []
    for rel, i, msg in found:
        if left[rel, msg]:
            left[rel, msg] -= 1
        else:
            new.append((rel, i, msg))
    return new, len(found) - len(new)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--base")
    ap.add_argument("--value", action="append", default=[])
    ap.add_argument("--exclude", action="append", default=[])
    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    top_names = {p.name for p in repo.iterdir()}
    count, problems, notes, stale = collect(repo, args.exclude, top_names, args.value)
    older = ""
    if args.base:
        with tempfile.TemporaryDirectory() as tmp:
            base = checkout(repo, args.base, Path(tmp))
            if base is None:
                ap.error(f"can't read commit {args.base!r} in {repo}")
            _, old_problems, old_notes, _ = collect(base, args.exclude, top_names) if base.is_dir() else (0, [], [], [])
        problems, n = split_new(problems, old_problems)
        notes, m = split_new(notes, old_notes)
        older = f", {n} older problems and {m} older notes not listed"
    for kind, found in (("", problems), ("note: ", notes)):
        for rel, i, msg in found:
            print(f"{kind}{rel}:{i}: {msg}")
    for line in stale:
        print(line)
    print(f"{count} docs checked, {len(problems)} problems, {len(stale)} stale values, {len(notes)} notes{older}")
    sys.exit(1 if problems or stale else 0)


if __name__ == "__main__":
    main()
