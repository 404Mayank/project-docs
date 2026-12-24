#!/usr/bin/env python3
"""Check a repo's docs: relative links (Markdown, <a href>, <img src>) and anchors, backticked paths,
doc references in other files.

Usage: check_docs.py [repo] [--base REF] [--value TEXT ...] [--exclude GLOB ...]
  --base     list only problems that aren't in commit REF, and count the older ones (REF: where the work started,
             e.g. HEAD). It catches links broken from unchanged files. Uncommitted and untracked docs are included.
             A problem whose target isn't in the commit (a submodule's file, a git-ignored file, a file outside the
             repo) is listed as "not compared". Notes are compared by their text. After a rename, a doc's old problems
             are listed as new.
             "Not compared" means: check yourself whether your work broke it.
  --value    report every doc line that still contains TEXT as a whole token. Use it after replacing a value, with a
             distinctive one (1.4.2, not 5), to find docs that still repeat it
  --exclude  don't list or fail on findings in files whose repo-relative path matches GLOB (e.g. 'docs/tasks/*',
             'PLAN.md'); they are counted in one line. For history and other docs that describe the past.
Docs checked: every *.md / *.mdx in the repo (tracked or untracked, not git-ignored) outside vendored and
build folders. Anchors follow GitHub's heading slugs.
Backticked paths are checked when they contain a "/"; they should be relative to the repo root. A README may
also point into its own folder (a package README describing its own files).
Skills committed under .agents/skills/ or .claude/skills/ are skipped.
Doc references (*.md, optionally #section) in other text files are checked too, except in folders such as bin/,
build/ and vendor/.
A backticked path that Git ignores and that doesn't exist is listed as a note: it may be build output, or a file
the docs need that was never committed. If readers need the file, say so in your report.
Exit status 2 if REF can't be read. Exit status 1 if any link, anchor, path or doc reference is broken, or any --value is still present.
"""
import argparse
import fnmatch
import os
import re
import shutil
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
SKILL_DIRS = (".agents/skills/", ".claude/skills/")
DOC_EXTS = {".md", ".mdx"}
MAX_BYTES = 2_000_000
TITLE = r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?\s*"""
LINK = re.compile(r"\]\((?:<([^<>]*)>|((?:\\\)|[^)\s<])(?:\\\)|[^)\s])*))" + TITLE + r"\)")
REF_DEF = re.compile(r"^ {0,3}\[(?!\^)[^\]]+\]:\s*(?:<([^<>]*)>|([^\s<]\S*))" + TITLE + "$")
HTML_LINK = re.compile(r"""<(?:a|img)\s(?:[^>]*?\s)?(?:href|src)\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)
SCHEME = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)")
DOC_REF = re.compile(r"(?<![:\w/.-])([\w./-]+\.md)(?:#([\w.-]+))?\b")
DESIGN_TOKEN = re.compile(r"\b(\w+)\.(?:xxs|xs|sm|lg|xl|xxl|xxxl)\b")


def run_git(repo, *args, env=None):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=env)


def repo_files(repo):
    out = run_git(repo, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    paths = [repo / p for p in out.stdout.split("\0") if p] if out.returncode == 0 else repo.rglob("*")
    return [p for p in paths if p.is_file() and not SKIP_DIRS & set(p.relative_to(repo).parts)
            and not p.relative_to(repo).as_posix().startswith(SKILL_DIRS)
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
    parts = re.split(r"(`[^`]*`)", h)
    for i in range(0, len(parts), 2):  # outside code spans: keep a link's text, drop emphasis underscores
        parts[i] = re.sub(r"\[([^\]]*)\](?:\([^)]*\)|\[[^\]]*\])", r"\1", parts[i])
        parts[i] = re.sub(r"(?<!\w)(_{1,3})(?=\S)(.+?)(?<=\S)\1(?!\w)", r"\2", parts[i])
    h = re.sub(r"[^\w\- ]", "", "".join(parts).strip().lower())
    return h.replace(" ", "-")


def headings(text):
    prev_no, prev = 0, ""
    for i, line in prose_lines(text):
        m = re.match(r"#{1,6}\s+(.+?)\s*#*$", line)
        if m:
            yield m.group(1)
        elif (re.match(r" {0,3}(?:=+|-+)\s*$", line) and prev_no == i - 1 and prev.strip()
              and not re.match(r"\s*(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\||[=-]+\s*$)", prev)):
            yield prev
        prev_no, prev = i, line


def anchors(text):
    found, seen = set(), {}
    for heading in headings(text):
        s = slug(heading)
        n = seen.get(s, 0)
        found.add(s if n == 0 else f"{s}-{n}")
        seen[s] = n + 1
    found |= {a.lower() for a in re.findall(r"\{#([^}\s]+)\}", text)}
    found |= {a.lower() for a in re.findall(r"<a\s+(?:id|name)=\"([^\"]+)\"", text)}
    return found


def link_targets(line):
    prose = re.sub(r"`[^`]*`", "", line)
    found = LINK.findall(prose) + HTML_LINK.findall(prose) + REF_DEF.findall(line)
    return [(a or b).replace("\\", "") for a, b in found if a or b]


def link_path(target):
    """The file part of a link target: no anchor, no query string, percent-decoded."""
    return unquote(target.partition("#")[0].partition("?")[0])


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


def collect(repo, top_names, values=()):
    """Return (doc paths, problems, notes, stale); each finding is (file, line number, message, target path or None).

    top_names: the top-level names that make a backticked token count as a path. With --base, both sides use the
    names from the repo and the commit, so deleted folders and git-ignored ones count on both.
    """
    files = repo_files(repo)
    files_by_name = {}
    for f in files:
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
        path, anchor = link_path(target), target.partition("#")[2]
        dest = resolve(repo, base, path).resolve() if path else None
        if dest is not None and not dest.exists():
            return f"broken link {target}"
        if anchor and (dest is None or dest.suffix in DOC_EXTS):
            src = dest or base
            if src not in doc_anchors:
                doc_anchors[src] = anchors(text.get(src) or src.read_text(errors="ignore")) if src.is_file() else set()
            if unquote(anchor).lower() not in doc_anchors[src]:
                return f"missing anchor {target}"
        return None

    for d in docs:
        rel = d.relative_to(repo)
        for i, line in prose_lines(text[d]):
            for target in link_targets(line):
                if SCHEME.match(target):
                    continue
                base = d if target.startswith("#") else d.parent
                p = check_target(base, target)
                if p:
                    path = link_path(target)
                    problems.append((rel, i, p, resolve(repo, base, path).resolve() if path else d))
            for token in re.findall(r"`([^`]+)`", line):
                if " " not in token:
                    p, note = check_path(repo, d, token, files_by_name, top_names)
                    path = (repo / token.split("#")[0].split(":")[0]).resolve()
                    if p:
                        problems.append((rel, i, p, path))
                    if note:
                        notes.append((rel, i, note, path))
        for v in values:
            pat = re.compile(r"(?<![\w.])" + re.escape(v) + r"(?!\w|\.\d)")
            for i, line in enumerate(text[d].splitlines(), 1):
                if pat.search(line):
                    stale.append((rel, i, f"still contains {v!r}: {line.strip()[:110]}", None))

    doc_names = {f.name for f in files if f.suffix in DOC_EXTS}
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
                    problems.append((rel, i, f"cites missing doc {ref}", (repo / ref).resolve()))
                elif anchor and all(check_target(c.parent, f"{c.name}#{anchor}") for c in targets):
                    problems.append((rel, i, f"cites missing section {ref}#{anchor}", targets[0].resolve()))
    return [d.relative_to(repo) for d in docs], problems, notes, stale


def submodules(repo, env=None):
    entries = run_git(repo, "ls-files", "-s", "-z", env=env).stdout.split("\0")
    return [(repo / e.partition("\t")[2]).resolve() for e in entries if e.startswith("160000 ")]


def checkout(repo, ref, dest):
    """Copy commit ref into dest as its own Git repo, leaving the real index and files alone.

    Return (the folder in the copy that matches repo, the real repo's root, submodule paths), or None.
    """
    env = {**os.environ, "GIT_INDEX_FILE": str(dest / "index")}
    if run_git(repo, "read-tree", f"{ref}^{{commit}}", env=env).returncode != 0:
        return None
    tree = dest / "tree"
    tree.mkdir()
    top = Path(run_git(repo, "rev-parse", "--show-toplevel").stdout.strip())
    fmt = run_git(repo, "rev-parse", "--show-object-format").stdout.strip()
    if (run_git(top, "checkout-index", "-a", f"--prefix={tree}/", env=env).returncode != 0
            or run_git(tree, "init", "-q", f"--object-format={fmt}").returncode != 0):
        return None
    # The index keeps the commit's tracked files tracked in the copy, even ones a .gitignore matches.
    shutil.copy(dest / "index", tree / ".git" / "index")
    modules = submodules(top) + submodules(top, env)
    return tree / run_git(repo, "rev-parse", "--show-prefix").stdout.strip(), top.resolve(), modules


def split_new(found, old, comparable):
    """Return (new entries, entries that can't be compared, number of older ones). Line numbers don't matter."""
    left = Counter((rel, msg) for rel, _, msg, _ in old)
    new, unknown, older = [], [], 0
    for entry in found:
        rel, _, msg, path = entry
        if not comparable(path):
            unknown.append(entry)
        elif left[rel, msg]:
            left[rel, msg] -= 1
            older += 1
        else:
            new.append(entry)
    return new, unknown, older


def main():
    ap = argparse.ArgumentParser(usage=argparse.SUPPRESS, description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--base")
    ap.add_argument("--value", action="append", default=[])
    ap.add_argument("--exclude", action="append", default=[])
    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    top_names = {p.name for p in repo.iterdir()}
    unknown, older = [], ""
    if not args.base:
        docs, problems, notes, stale = collect(repo, top_names, args.value)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            found = checkout(repo, args.base, Path(tmp).resolve())
            if found is None:
                ap.error(f"can't read commit {args.base!r} in {repo}")
            base, top, modules = found
            old_problems, old_notes = [], []
            if base.is_dir():
                top_names |= {p.name for p in base.iterdir()}
                _, old_problems, old_notes, _ = collect(base, top_names)
        docs, problems, notes, stale = collect(repo, top_names, args.value)

        def comparable(path):
            return (path.is_relative_to(top) and not any(path.is_relative_to(m) for m in modules)
                    and run_git(top, "check-ignore", "-q", str(path)).returncode != 0)

        problems, unknown, n = split_new(problems, old_problems, comparable)
        notes, _, m = split_new(notes, old_notes, lambda path: True)
        older = f", {len(unknown)} not compared, {n} older problems and {m} older notes not listed"

    def excluded(rel):
        return any(fnmatch.fnmatch(rel.as_posix(), g) for g in args.exclude)

    def counts(problems, stale, notes):
        return f"{problems} problems, " + (f"{stale} stale values, " if args.value else "") + f"{notes} notes"

    listed, hidden = [], []
    for found in (problems, unknown, stale, notes):
        listed.append([f for f in found if not excluded(f[0])])
        hidden.append(len(found) - len(listed[-1]))
    problems, unknown, stale, notes = listed
    for kind, found in (("", problems), ("not compared: ", unknown), ("note: ", notes), ("", stale)):
        for rel, i, msg, _ in found:
            print(f"{kind}{rel}:{i}: {msg}")
    count = sum(not excluded(d) for d in docs)
    print(f"{count} docs checked, {counts(len(problems), len(stale), len(notes))}{older}")
    if args.exclude:
        print(f"excluded files: {len(docs) - count} docs, {counts(hidden[0] + hidden[1], *hidden[2:])} not listed")
    sys.exit(1 if problems or unknown or stale else 0)


if __name__ == "__main__":
    main()
