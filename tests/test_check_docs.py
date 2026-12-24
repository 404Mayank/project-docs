"""Tests for project-docs/scripts/check_docs.py. Run from the repo root: python3 -m pytest tests"""
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_docs.py"


def make_repo(tmp_path, files):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    for rel, content in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
    return tmp_path


def check(repo, *args):
    r = subprocess.run([sys.executable, str(SCRIPT), str(repo), *args], capture_output=True, text=True)
    return r.returncode, r.stdout


def test_broken_link_fails(tmp_path):
    repo = make_repo(tmp_path, {"docs/a.md": "[x](gone.md)\n"})
    code, out = check(repo)
    assert code == 1 and "broken link gone.md" in out


def test_exclude_skips_problems_in_matching_files(tmp_path):
    repo = make_repo(tmp_path, {
        "PLAN.md": "Will add `src/future.py`.\n",
        "docs/context/old.md": "[x](missing.md)\n",
        "docs/a.md": "# A\n",
    })
    code, out = check(repo)
    assert code == 1 and "src/future.py" in out and "missing.md" in out
    code, out = check(repo, "--exclude", "PLAN.md", "--exclude", "docs/context/*")
    assert code == 0, out


def test_exclude_keeps_excluded_docs_as_link_and_citation_targets(tmp_path):
    repo = make_repo(tmp_path, {
        "docs/context/notes.md": "# Notes\n",
        "docs/a.md": "[n](context/notes.md#notes)\n",
        "src/m.py": "# see notes.md\n",
    })
    code, out = check(repo, "--exclude", "docs/context/*")
    assert code == 0, out


def test_value_hits_in_excluded_files_are_not_reported(tmp_path):
    repo = make_repo(tmp_path, {"docs/a.md": "Version 2.0.1\n", "CHANGELOG.md": "Released 1.4.2\n"})
    code, out = check(repo, "--value", "1.4.2")
    assert code == 1 and "CHANGELOG.md" in out
    code, out = check(repo, "--value", "1.4.2", "--exclude", "CHANGELOG.md")
    assert code == 0, out


def test_package_readme_may_use_paths_into_its_own_folder(tmp_path):
    repo = make_repo(tmp_path, {"frontend/src/types.ts": "", "frontend/README.md": "Types live in `src/types.ts`.\n"})
    code, out = check(repo)
    assert code == 0, out


def test_parent_relative_path_is_still_flagged(tmp_path):
    repo = make_repo(tmp_path, {"src/main.py": "", "docs/a.md": "Entry point: `../src/main.py`.\n"})
    code, out = check(repo)
    assert code == 1 and "not relative to repo root `../src/main.py`" in out


def test_path_relative_to_a_subproject_is_flagged(tmp_path):
    repo = make_repo(tmp_path, {"app/feature/x.kt": "", "docs/a.md": "See `feature/x.kt`.\n"})
    code, out = check(repo)
    assert code == 1 and "found at app/feature/x.kt" in out


def test_agent_doc_path_relative_to_its_folder_is_flagged(tmp_path):
    repo = make_repo(tmp_path, {"docs/specs/format.md": "# F\n", "docs/DOCS.md": "Format: `specs/format.md`.\n"})
    code, out = check(repo)
    assert code == 1 and "not relative to repo root `specs/format.md`" in out


@pytest.mark.parametrize("skills", [".agents/skills", ".claude/skills"])
def test_committed_skill_copy_is_skipped(tmp_path, skills):
    repo = make_repo(tmp_path, {
        "docs/a.md": "# A\n",
        f"{skills}/project-docs/templates/DOCS.md": "[g](./gotchas.md) `config/defaults.json`\n",
    })
    code, out = check(repo)
    assert code == 0, out


def test_skill_copy_linked_for_claude_code_is_skipped(tmp_path):
    repo = make_repo(tmp_path, {
        "docs/a.md": "[x](gone.md)\n",
        ".agents/skills/project-docs/templates/DOCS.md": "[g](./gotchas.md) `config/defaults.json`\n",
    })
    link = repo / ".claude/skills/project-docs"
    link.parent.mkdir(parents=True)
    link.symlink_to("../../.agents/skills/project-docs")
    commit(repo)
    code, out = check(repo)
    assert code == 1 and "docs/a.md:1: broken link gone.md" in out and "1 docs checked, 1 problems" in out
    code, out = check(repo, "--base", "HEAD")
    assert code == 0 and "0 problems" in out and "1 older" in out


def commit(repo):
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c"], check=True)


def test_doc_with_non_ascii_name_is_checked(tmp_path):
    repo = make_repo(tmp_path, {"café.md": "[x](gone.md)\n"})
    commit(repo)
    code, out = check(repo)
    assert code == 1 and "café.md:1: broken link gone.md" in out


def test_percent_encoded_link_resolves(tmp_path):
    repo = make_repo(tmp_path, {"My Guide.md": "# G\n", "a.md": "[g](My%20Guide.md#g) [b](No%20Guide.md)\n"})
    code, out = check(repo)
    assert code == 1 and "My%20Guide" not in out and "broken link No%20Guide.md" in out


def test_reference_style_links_are_checked(tmp_path):
    repo = make_repo(tmp_path, {
        "ok.md": "# Ok\n",
        "a.md": "[x][r] [y][s]\n\n[r]: gone.md\n[s]: ok.md \"Title\"\n[^1]: footnote\n[TODO]: fix this\n[w]: https://x.y/z\n",
    })
    code, out = check(repo)
    assert code == 1 and "broken link gone.md" in out and "1 problems" in out


def test_code_citing_missing_section_of_bare_doc_name(tmp_path):
    repo = make_repo(tmp_path, {
        "README.md": "# Root\n", "pkg/README.md": "# Setup\n",
        "x.py": "# see README.md#absent\n# see README.md#setup\n",
    })
    code, out = check(repo)
    assert code == 1 and "x.py:1: cites missing section README.md#absent" in out and "1 problems" in out


def test_base_reports_only_new_problems_and_counts_old(tmp_path):
    repo = make_repo(tmp_path, {"old.md": "[x](gone.md)\n", "b.md": "# Old\n", "a.md": "[b](b.md#old)\n"})
    commit(repo)
    # The heading is renamed here, so the link breaks in a file that did not change. old.md's problem moves down a line.
    (repo / "b.md").write_text("# New\n")
    (repo / "old.md").write_text("intro\n[x](gone.md)\n")
    (repo / "untracked.md").write_text("[y](nope.md)\n")
    code, out = check(repo, "--base", "HEAD")
    assert code == 1
    assert "a.md:1: missing anchor b.md#old" in out and "broken link nope.md" in out
    assert "gone.md" not in out and "2 problems" in out and "1 older" in out


def test_base_passes_when_nothing_is_new(tmp_path):
    repo = make_repo(tmp_path, {"old.md": "[x](gone.md)\n"})
    commit(repo)
    code, out = check(repo, "--base", "HEAD")
    assert code == 0 and "1 older" in out


def test_base_sees_a_second_copy_of_an_old_problem(tmp_path):
    repo = make_repo(tmp_path, {"old.md": "[x](gone.md)\n"})
    commit(repo)
    (repo / "old.md").write_text("[x](gone.md)\n[x](gone.md)\n")
    code, out = check(repo, "--base", "HEAD")
    assert code == 1 and "old.md:2: broken link gone.md" in out


def test_base_works_in_a_subfolder_and_leaves_the_index_alone(tmp_path):
    repo = make_repo(tmp_path, {"sub/old.md": "[x](gone.md)\n", ".gitattributes": "*.md export-ignore\n"})
    commit(repo)
    (repo / "staged.txt").write_text("s")
    subprocess.run(["git", "-C", str(repo), "add", "staged.txt"], check=True)
    before = subprocess.run(["git", "-C", str(repo), "status", "--short"], capture_output=True, text=True).stdout
    code, out = check(repo / "sub", "--base", "HEAD")
    after = subprocess.run(["git", "-C", str(repo), "status", "--short"], capture_output=True, text=True).stdout
    assert code == 0 and "1 older" in out and before == after


def test_unknown_base_is_an_error(tmp_path):
    repo = make_repo(tmp_path, {"a.md": "# A\n"})
    commit(repo)
    assert check(repo, "--base", "nope")[0] == 2


def test_missing_ignored_path_is_a_note_not_a_problem(tmp_path):
    repo = make_repo(tmp_path, {".gitignore": "out/\n", "out/here.py": "", "a.md": "`out/gone.py` `out/here.py`\n"})
    code, out = check(repo)
    assert code == 0 and "a.md:1: git-ignored and missing here `out/gone.py`" in out and "here.py`" not in out


def test_base_counts_old_notes_about_an_ignored_folder_as_older(tmp_path):
    repo = make_repo(tmp_path, {".gitignore": "out/\n", "a.md": "`out/gone/`\n"})
    commit(repo)
    (repo / "out").mkdir()
    (repo / "out" / "x").write_text("")
    code, out = check(repo, "--base", "HEAD")
    assert code == 0 and "note:" not in out and "1 older notes" in out


def git(repo, *args):
    subprocess.run(["git", "-c", "protocol.file.allow=always", "-C", str(repo), *args], check=True, capture_output=True)


def test_base_reports_path_into_a_deleted_top_level_folder(tmp_path):
    repo = make_repo(tmp_path, {"config/defaults": "x\n", "d.md": "See `config/defaults`.\n"})
    commit(repo)
    git(repo, "rm", "-qr", "config")
    code, out = check(repo, "--base", "HEAD")
    assert code == 1 and "d.md:1: path not found `config/defaults`" in out


def test_base_does_not_subtract_a_broken_link_into_a_submodule(tmp_path):
    sub = make_repo(tmp_path / "sub", {"t.md": "# T\n"})
    commit(sub)
    repo = make_repo(tmp_path / "main", {"README.md": "[t](mod/t.md)\n"})
    git(repo, "submodule", "add", str(sub), "mod")
    commit(repo)
    assert check(repo, "--base", "HEAD")[0] == 0
    (repo / "mod" / "t.md").unlink()
    code, out = check(repo, "--base", "HEAD")
    assert code == 1 and "not compared: README.md:1: broken link mod/t.md" in out and "0 older problems" in out


def test_base_does_not_subtract_a_link_through_a_symlink_out_of_the_repo(tmp_path):
    (tmp_path / "out.md").write_text("x\n")
    repo = make_repo(tmp_path / "main", {"a.md": "[l](l.md)\n"})
    (repo / "l.md").symlink_to("../out.md")
    commit(repo)
    (tmp_path / "out.md").unlink()
    code, out = check(repo, "--base", "HEAD")
    assert code == 1 and "not compared: a.md:1: broken link l.md" in out


def test_base_does_not_subtract_a_link_to_a_deleted_ignored_file(tmp_path):
    repo = make_repo(tmp_path, {".gitignore": "out/\n", "out/x.txt": "x\n", "a.md": "[x](out/x.txt)\n"})
    commit(repo)
    (repo / "out" / "x.txt").unlink()
    code, out = check(repo, "--base", "HEAD")
    assert code == 1 and "not compared: a.md:1: broken link out/x.txt" in out


def test_base_keeps_tracked_files_that_are_later_ignored(tmp_path):
    repo = make_repo(tmp_path, {"a.md": "[x](gone.md)\n"})
    commit(repo)
    (repo / ".gitignore").write_text("a.md\n")
    commit(repo)
    code, out = check(repo, "--base", "HEAD")
    assert code == 0 and "1 older problems" in out


def test_base_without_commits_is_an_error(tmp_path):
    assert check(make_repo(tmp_path, {"a.md": "# A\n"}), "--base", "HEAD")[0] == 2


def test_link_with_anchor_to_a_folder_named_like_a_doc(tmp_path):
    repo = make_repo(tmp_path, {"t.md/x": "x\n", "a.md": "[x](t.md#ok)\n[y](gone.md)\n"})
    code, out = check(repo)
    assert code == 1 and "a.md:1: missing anchor t.md#ok" in out and "broken link gone.md" in out


def test_anchors_use_the_rendered_heading_text(tmp_path):
    repo = make_repo(tmp_path, {"a.md": (
        "# See [Foo](https://x.y/z) and [Bar][b]\n## _Emph_ and __bold__\n## Use snake_case and `_raw_`\n"
        "[1](#see-foo-and-bar) [2](#emph-and-bold) [3](#use-snake_case-and-_raw_) [4](#see-foohttpsxyz-and-barb)\n")})
    code, out = check(repo)
    assert code == 1 and "missing anchor #see-foohttpsxyz-and-barb" in out and "1 problems" in out, out


def test_underlined_headings_are_anchors(tmp_path):
    repo = make_repo(tmp_path, {"a.md": (
        "Top\n===\n\nSame\n---\n\n# Same\n\n- item\n---\n\ntext\n\n---\n\n"
        "[1](#top) [2](#same) [3](#same-1) [4](#item) [5](#text)\n")})
    code, out = check(repo)
    assert "#top" not in out and "#same" not in out
    assert "missing anchor #item" in out and "missing anchor #text" in out and "2 problems" in out, out


def test_angle_bracket_and_titled_links_are_checked(tmp_path):
    repo = make_repo(tmp_path, {"my file.md": "# F\n", "a.md": (
        "[ok](<my file.md#f>) [ok](<my file.md> 'T') [b](<no file.md>) [c](gone1.md 'T') [d](gone2.md (T))\n\n"
        "[r]: <no ref.md>\n[s]: <my file.md> \"T\"\n")})
    code, out = check(repo)
    for gone in ("no file.md", "gone1.md", "gone2.md", "no ref.md"):
        assert f"broken link {gone}" in out
    assert code == 1 and "4 problems" in out, out


def test_html_links_and_images_are_checked(tmp_path):
    repo = make_repo(tmp_path, {"ok.png": "", "a.md": (
        "# A\n<img width=\"9\" src=\"ok.png\"> <img src='gone.png'> <a class=\"x\" href=\"gone.md\">g</a>\n"
        "<a href=\"#a\">a</a> <a href=\"//x.y/z\">w</a> <a href=\"https://x.y\">w</a> `<img src=\"code.png\">`\n")})
    code, out = check(repo)
    assert code == 1 and "broken link gone.png" in out and "broken link gone.md" in out and "2 problems" in out, out


def test_query_string_is_not_part_of_the_file_name(tmp_path):
    repo = make_repo(tmp_path, {"ok.png": "", "a.md": "![o](ok.png?raw=true) ![g](gone.png?raw=true)\n"})
    code, out = check(repo)
    assert code == 1 and "broken link gone.png?raw=true" in out and "1 problems" in out, out


def test_excluded_problems_are_counted_but_not_listed(tmp_path):
    repo = make_repo(tmp_path, {
        ".gitignore": "out/\n", "docs/a.md": "# A\n",
        "docs/tasks/old/t.md": "[x](gone.md) `src/gone.py` `out/x.txt`\nVersion 1.4.2\n"})
    code, out = check(repo, "--exclude", "docs/tasks/*", "--value", "1.4.2")
    assert code == 0 and "gone" not in out and "x.txt" not in out, out
    assert "1 docs checked, 0 problems, 0 stale values, 0 notes" in out
    assert "excluded files: 1 docs, 2 problems, 1 stale values, 1 notes not listed" in out


def test_excluded_count_with_base_covers_only_new_problems(tmp_path):
    repo = make_repo(tmp_path, {"b.md": "# B\n", "tasks/t.md": "[x](gone.md) [b](../b.md)\n"})
    commit(repo)
    (repo / "b.md").unlink()
    code, out = check(repo, "--base", "HEAD", "--exclude", "tasks/*")
    assert code == 0 and "excluded files: 1 docs, 1 problems, 0 notes not listed" in out, out


def test_stale_values_are_only_reported_when_asked_for(tmp_path):
    repo = make_repo(tmp_path, {"a.md": "# A\n"})
    assert "stale" not in check(repo)[1]
    assert "0 stale values" in check(repo, "--value", "1.4.2")[1]
