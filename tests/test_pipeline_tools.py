"""Unit tests for the agentic tool, the optional guards, the A-D presets and the prompt changes (handbook Phase 6).

No Docker, no LLM, no network. Run:  .venv/Scripts/python -m pytest tests/test_pipeline_tools.py -q
"""
import os, shutil, subprocess, sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline", "scripts"))
import tools  # noqa: E402
from prompt import AGENTIC_SUFFIX, SYSTEM, build_prompt  # noqa: E402


class FakeRepo:
    """Stands in for context.Repo: a file list and a show() that returns text, or None for a non-file."""
    def __init__(self, files):
        self.files = list(files)
        self._t = files

    def show(self, f):
        return self._t.get(f)


BREAKAGE = dict(dependency="g:a", old_version="1", new_version="2", failing_test_classes=["T"], exception_types=[],
                error_lines=[], slf4j_console=[], project_frames=[])


# ---------------------------------------------------------------- READ_FILE
def test_parse_requests_only_exact_lines_deduped_and_capped():
    text = "I need files.\nREAD_FILE: a/B.java\nREAD_FILE: a/B.java\nREAD_FILE:  c/D.xml  \nREAD_FILE: e\nREAD_FILE: f\nthe READ_FILE: x"
    assert tools.parse_file_requests(text) == ["a/B.java", "c/D.xml", "e"]       # dedup, strip, at most 3
    assert tools.parse_file_requests("no request here") == []
    assert tools.parse_file_requests(None) == []


@pytest.mark.parametrize("bad", ["../secret", "a/../../b", "/etc/passwd", "C:/Windows/x", "a\\b.java", "", "a//b.java"])
def test_safe_path_refuses_anything_that_could_leave_the_repo(bad):
    assert tools.safe_path(bad) is None


def test_safe_path_normalises_good_paths():
    assert tools.safe_path("./src/main/A.java") == "src/main/A.java"
    assert tools.safe_path("`pom.xml`") == "pom.xml"


def test_read_files_serves_refuses_and_never_touches_unknown_paths():
    repo = FakeRepo({"src/A.java": "class A {}", "pom.xml": "<project/>", "img.bin": "\x00\x01\x02", "dir": None})
    served, refused, used = tools.read_files(repo, ["src/A.java", "../x", "missing.txt"])
    assert [p for p, _ in served] == ["src/A.java"]
    why = {p: w for p, w in refused}
    assert "not allowed" in why["../x"] and "no such file" in why["missing.txt"]
    assert used == len("class A {}")
    _, refused2, _ = tools.read_files(repo, ["img.bin", "dir"])
    why2 = {p: w for p, w in refused2}
    assert why2["img.bin"] == "binary file" and why2["dir"] == "not a regular file"


def test_a_request_serves_at_most_three_files():
    repo = FakeRepo({c: "x" for c in "abcde"})
    served, refused, _ = tools.read_files(repo, list("abcde"))
    assert [p for p, _ in served] == ["a", "b", "c"] and refused == []


def test_read_files_enforces_per_file_and_per_case_budgets():
    big = "x" * (tools.MAX_FILE_CHARS * 3)
    repo = FakeRepo({"a": big, "b": big, "c": big})
    served, refused, used = tools.read_files(repo, ["a", "b", "c"])
    assert all(len(t) <= tools.MAX_FILE_CHARS + 60 for _, t in served)            # + the "file cut" note
    assert used <= tools.MAX_TOTAL_CHARS + 120
    served2, refused2, _ = tools.read_files(repo, ["a"], used_chars=tools.MAX_TOTAL_CHARS)   # budget already used up
    assert served2 == [] and "budget" in refused2[0][1]


def test_tool_feedback_names_served_and_refused():
    note = tools.tool_feedback([("a.java", "x")], [("b.java", "no such file at the breaking commit")])
    assert "a.java" in note and "b.java" in note and "no such file" in note


# ---------------------------------------------------------------- guards and edit flags
PATCH_SRC = "diff --git a/src/main/A.java b/src/main/A.java\n--- a/src/main/A.java\n+++ b/src/main/A.java\n@@ -1 +1 @@\n-a\n+b\n"
PATCH_TEST = PATCH_SRC.replace("src/main", "src/test")
PATCH_POM = "--- a/pom.xml\n+++ b/pom.xml\n@@ -1 +1 @@\n-<v>1</v>\n+<v>2</v>\n"
PATCH_SUBPOM = PATCH_POM.replace("pom.xml", "module/pom.xml")


def test_edit_flags_mark_tests_and_build_files():
    assert tools.edit_flags(PATCH_SRC) == dict(edits_tests=False, edits_build=False, files=["src/main/A.java"])
    assert tools.edit_flags(PATCH_TEST)["edits_tests"] is True
    assert tools.edit_flags(PATCH_POM)["edits_build"] is True and tools.edit_flags(PATCH_SUBPOM)["edits_build"] is True


def test_strict_guards_block_tests_build_files_deletion_and_bad_paths():
    assert tools.check_guards(PATCH_SRC) is None
    assert tools.check_guards(PATCH_TEST)["error_type"] == "TEST_EDIT_BLOCKED"
    assert tools.check_guards(PATCH_POM)["error_type"] == "BUILD_FILE_BLOCKED"
    assert tools.check_guards(PATCH_SUBPOM)["error_type"] == "BUILD_FILE_BLOCKED"
    assert tools.check_guards("not a diff")["error_type"] == "INVALID_DIFF"
    deletion = "--- a/src/main/A.java\n+++ /dev/null\n@@ -1 +0,0 @@\n-a\n"
    assert tools.check_guards(deletion)["error_type"] == "FILE_DELETION_BLOCKED"
    trav = PATCH_SRC.replace("src/main/A.java", "../x/A.java")
    assert tools.check_guards(trav)["error_type"] == "UNSAFE_PATH_BLOCKED"


def test_a_new_source_file_is_allowed_by_strict_guards():
    new = "--- /dev/null\n+++ b/src/main/New.java\n@@ -0,0 +1 @@\n+class New {}\n"
    assert tools.check_guards(new) is None


# ---------------------------------------------------------------- presets
def test_presets_match_the_handbook_design():
    assert tools.PRESETS == {
        "A": dict(condition="no_rag", attempts=1, agentic=False),
        "B": dict(condition="rag", attempts=1, agentic=False),
        "C": dict(condition="no_rag", attempts=5, agentic=True),
        "D": dict(condition="rag", attempts=5, agentic=True)}


# ---------------------------------------------------------------- prompt
def test_single_shot_never_mentions_the_tool_but_agentic_does():
    sys_single, user_single = build_prompt(BREAKAGE, [], [], None, agentic=False, attempts_left=1)
    sys_agentic, user_agentic = build_prompt(BREAKAGE, [], [], None, agentic=True, attempts_left=5)
    assert "READ_FILE" not in sys_single and "READ_FILE" not in user_single and "Attempts left" not in user_single
    assert sys_single == SYSTEM
    assert sys_agentic == SYSTEM + AGENTIC_SUFFIX and "READ_FILE" in sys_agentic
    assert "Attempts left, including this one: 5" in user_agentic


def test_system_prompt_is_fixed_per_condition_so_it_can_be_cached():
    a = build_prompt(BREAKAGE, [], [], None, agentic=True, attempts_left=5)[0]
    b = build_prompt(dict(BREAKAGE, dependency="x:y"), [("f", "k", "t")], [], dict(failed_checks=[], build=dict(status="F", tests=1, failures=1, errors=0)),
                     agentic=True, attempts_left=2)[0]
    assert a == b


def test_requested_files_and_the_tool_note_reach_the_next_prompt():
    _, user = build_prompt(BREAKAGE, [], [], None, agentic=True, extra_files=[("src/A.java", "class A {}")],
                           attempts_left=4, tool_note="Provided: src/A.java.")
    assert "Additional files you requested" in user and "class A {}" in user and "Provided: src/A.java." in user


# ---------------------------------------------------------------- the real script, dry run (no LLM, no Docker, no money)
def _dry_run(preset, label):
    r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "pipeline", "scripts", "repair.py"), ROOT, "--cases", "13",
                        "--preset", preset, "--provider", "manual", "--label", label, "--dry-run"],
                       capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=300)
    prompt = os.path.join(ROOT, "pipeline", "runs", label, "prompts", "case13_attempt1.md")
    return r, prompt


@pytest.mark.skipif(not os.path.isdir(os.path.join(ROOT, "fix_mining", "repos")), reason="needs the local project clones")
@pytest.mark.parametrize("preset,tool", [("A", False), ("C", True)])
def test_repair_script_dry_run_applies_the_preset(preset, tool):
    label = f"_pytest_dry_{preset}"
    r, prompt = _dry_run(preset, label)
    try:
        assert r.returncode == 0, r.stderr[-800:]
        text = open(prompt, encoding="utf-8").read()
        assert ("READ_FILE" in text) is tool
        assert ("Attempts left, including this one: 5" in text) is tool
    finally:
        shutil.rmtree(os.path.join(ROOT, "pipeline", "runs", label), ignore_errors=True)
