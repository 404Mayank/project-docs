#!/usr/bin/env python3
"""Check a repo's docs: relative links and anchors, backticked paths, doc references in other files.

Usage: check_docs.py [repo] [--value TEXT ...] [--exclude GLOB ...]
  --value    report every doc line that still contains TEXT as a whole token (e.g. an old version number)
  --exclude  skip files whose repo-relative path matches GLOB (e.g. 'docs/context/*', 'PLAN.md')
Docs checked: every *.md / *.mdx in the repo (tracked or untracked, not git-ignored) outside vendored and
build folders. Anchors follow GitHub's heading slugs.
Backticked paths are checked when they contain a "/"; they should be relative to the repo root. A README may
also point into its own folder (a package README describing its own files).
Skills committed under .claude/skills/ are skipped.
Doc references (*.md, optionally #section) in any other text file are checked too.
Exit status 1 if any link, anchor, path or doc reference is broken, or any --value is still present.
"""
import argparse
import fnmatch
import re
import subprocess
import sys
from pathlib import Path

FILE_EXTS = set("py ts tsx js jsx mjs cjs json md mdx yaml yml toml txt cfg ini html css scss sh kt kts java scala "
                "go rs rb php cs dart vue svelte sql csv lock xml gradle example ipynb swift c cc h cpp hpp env "
                "proto tf lua ex exs hs".split())
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "build", "dist", "vendor", "third_party", "__pycache__",
             ".gradle", "target", "Pods", "bin", "obj", ".dart_tool", "_build", "deps", ".tox", ".next"}
DOC_EXTS = {".md", ".mdx"}
MAX_BYTES = 2_000_000
LINK = re.compile(r"\]\(((?:\\\)|[^)\s])+)(?:\s+\"[^\"]*\")?\)")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
DOC_REF = re.compile(r"(?<![:\w/.-])([\w./-]+\.md)(?:#([\w.-]+))?\b")
DESIGN_TOKEN = re.compile(r"\b(\w+)\.(?:xxs|xs|sm|lg|xl|xxl|xxxl)\b")


def run_git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def repo_files(repo):
    out = run_git(repo, "ls-files", "--cached", "--others", "--exclude-standard")
    paths = [repo / p for p in out.stdout.splitlines()] if out.returncode == 0 else repo.rglob("*")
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


def check_path(repo, doc, token, files_by_name):
    """Return None if fine, else a problem description."""
    t = token.rstrip("/").split("#")[0].split(":")[0]
    if (not t or "/" not in t or any(c in t for c in "*<>{}()") or "..." in t
            or t.startswith(("http", "-", "$", "@", "/", "~"))):
        return None
    name = Path(t).name
    ext = Path(t).suffix.lstrip(".").lower() or (name[1:].split(".")[-1] if name.startswith(".") else "")
    if not ((repo / t.split("/")[0]).exists() or ext in FILE_EXTS):
        return None
    if (repo / t).exists() or run_git(repo, "check-ignore", "-q", t).returncode == 0:
        return None
    if (doc.parent / t).exists():
        if doc.stem.lower() == "readme" and not t.startswith(".."):
            return None
        return f"path not relative to repo root `{token}` (resolves from the doc)"
    elsewhere = [f for f in files_by_name.get(name, []) if f.as_posix().endswith("/" + t)]
    if elsewhere:
        return f"path not relative to repo root `{token}` (found at {elsewhere[0].relative_to(repo)})"
    return f"path not found `{token}`"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--value", action="append", default=[])
    ap.add_argument("--exclude", action="append", default=[])
    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    all_files = repo_files(repo)
    files = [f for f in all_files
             if not any(fnmatch.fnmatch(f.relative_to(repo).as_posix(), g) for g in args.exclude)]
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
    problems, stale = [], []

    def check_target(where, base, target):
        path, _, anchor = target.partition("#")
        dest = resolve(repo, base, path).resolve() if path else None
        if dest is not None and not dest.exists():
            return f"{where}: broken link {target}"
        if anchor and (dest is None or dest.suffix in DOC_EXTS):
            src = dest or base
            if src not in doc_anchors:
                doc_anchors[src] = anchors(text.get(src) or src.read_text(errors="ignore"))
            if anchor.lower() not in doc_anchors[src]:
                return f"{where}: missing anchor {target}"
        return None

    for d in docs:
        rel = d.relative_to(repo)
        for i, line in prose_lines(text[d]):
            for target in LINK.findall(re.sub(r"`[^`]*`", "", line)):
                target = target.replace("\\", "")
                if SCHEME.match(target):
                    continue
                p = check_target(f"{rel}:{i}", d if target.startswith("#") else d.parent, target)
                if p:
                    problems.append(p)
            for token in re.findall(r"`([^`]+)`", line):
                if " " not in token:
                    p = check_path(repo, d, token, files_by_name)
                    if p:
                        problems.append(f"{rel}:{i}: {p}")
        for v in args.value:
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
        for i, line in enumerate(t.splitlines(), 1):
            for ref, anchor in DOC_REF.findall(line):
                if "/" not in ref and Path(ref).stem in tokens:
                    continue
                where = f"{f.relative_to(repo)}:{i}"
                if "/" in ref:
                    target = next((c for c in (repo / ref, f.parent / ref) if c.exists()), None)
                    if target is None:
                        problems.append(f"{where}: cites missing doc {ref}")
                    elif anchor:
                        p = check_target(where, target.parent, f"{target.name}#{anchor}")
                        if p:
                            problems.append(p.replace("missing anchor", "cites missing section"))
                elif Path(ref).name not in doc_names:
                    problems.append(f"{where}: cites missing doc {ref}")


    for line in problems + stale:
        print(line)
    print(f"{len(docs)} docs checked, {len(problems)} problems, {len(stale)} stale values")
    sys.exit(1 if problems or stale else 0)


if __name__ == "__main__":
    main()
