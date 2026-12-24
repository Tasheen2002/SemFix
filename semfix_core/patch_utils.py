"""Diff extraction, unified-diff hunk recounting, static patch inspection, and fast git apply pre-flight."""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Callable

DIFF_BLOCK_RE = re.compile(r"```(?:diff|patch)?\s*\n(.*?)```", re.S)
HUNK_HDR_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(.*)$")


def extract_patch(text: str | None) -> str | None:
    """Extract a unified diff from fenced markdown or raw diff text."""
    if not text:
        return None
    blocks = [b for b in DIFF_BLOCK_RE.findall(text) if ("--- " in b and "+++ " in b) or "diff --git " in b]
    if blocks:
        raw = blocks[-1]
    elif "diff --git " in text or ("--- a/" in text and "+++ b/" in text):
        idx = text.find("diff --git ")
        if idx == -1:
            idx = text.find("--- a/")
        raw = text[idx:]
    else:
        return None
    return normalize_unified_diff(raw)


def normalize_unified_diff(patch_text: str) -> str:
    """Normalize a/b path prefixes, line endings, and recalculate @@ hunk line counts."""
    p = patch_text.replace("\r\n", "\n")
    p = re.sub(
        r"^(?!diff --git)(---|\+\+\+) (?!a/|b/|/dev/null)(\S+)",
        lambda m: f"{m.group(1)} {'a' if m.group(1) == '---' else 'b'}/{m.group(2)}",
        p,
        flags=re.M,
    )
    lines = p.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        m = HUNK_HDR_RE.match(lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        old_start = int(m.group(1))
        new_start = int(m.group(3))
        trailer = m.group(5)
        body: list[str] = []
        i += 1
        while i < len(lines):
            ln = lines[i]
            if (
                ln.startswith("diff --git ")
                or ln.startswith("--- ")
                or ln.startswith("+++ ")
                or HUNK_HDR_RE.match(ln)
            ):
                break
            body.append(ln)
            i += 1
        # Strip trailing blank lines that aren't part of the hunk if next section starts a new file
        while body and body[-1] == "" and i < len(lines) and lines[i].startswith(("diff --git ", "--- ")):
            body.pop()
        old_count = sum(1 for ln in body if not ln.startswith("+") and not ln.startswith("\\"))
        new_count = sum(1 for ln in body if not ln.startswith("-") and not ln.startswith("\\"))
        out.append(f"@@ -{old_start},{old_count} +{new_start},{new_count} @@{trailer}")
        out.extend(body)
    res = "\n".join(out)
    return res if res.endswith("\n") else res + "\n"


def touched_files(patch_text: str) -> list[str]:
    """Return repository-relative paths referenced by a unified diff."""
    files = re.findall(r"^diff --git a/(\S+) b/", patch_text, re.M)
    if not files:
        for m in re.finditer(r"^(?:--- a/|^\+\+\+ b/)(\S+)", patch_text, re.M):
            if m.group(1) not in files:
                files.append(m.group(1))
    return files


def inspect_patch_stats(patch_text: str) -> dict[str, Any]:
    """Static metadata about a candidate patch (files, test edits, POM touches)."""
    files = touched_files(patch_text)
    deleted = re.findall(
        r"^diff --git a/(\S+) b/\S+\n(?:old mode .*\n|new mode .*\n)*deleted file mode",
        patch_text,
        re.M,
    )
    test_files = [f for f in files if "/src/test/" in "/" + f]
    pom_files = [f for f in files if f == "pom.xml" or f.endswith("/pom.xml")]
    removed_tests = len(re.findall(r"^-\s*@Test\b", patch_text, re.M)) - len(
        re.findall(r"^\+\s*@Test\b", patch_text, re.M)
    )
    ignored_added = len(re.findall(r"^\+\s*@(?:Ignore|Disabled)\b", patch_text, re.M))
    return {
        "files_changed": files,
        "pom_files_changed": pom_files,
        "test_files_changed": test_files,
        "test_files_deleted": [f for f in deleted if "/src/test/" in "/" + f],
        "net_test_annotations_removed": max(removed_tests, 0),
        "ignore_or_disabled_added": ignored_added,
    }


def check_patch_applies_via_reader(
    patch_text: str,
    file_reader: Callable[[str], str | None],
) -> dict[str, Any]:
    """Fast (<1s) read-only `git apply --check` by materializing only touched files in a temp dir."""
    norm = normalize_unified_diff(patch_text)
    files = touched_files(norm)
    if not files:
        return {
            "applies": False,
            "normalized_patch": norm,
            "files_checked": [],
            "error": "No diff file headers found (expected `diff --git a/... b/...` or `--- a/...` / `+++ b/...`).",
        }
    missing_existing: list[str] = []
    # Determine which files are new (`--- /dev/null`)
    new_files: set[str] = set()
    lines = norm.splitlines()
    for idx, ln in enumerate(lines):
        if ln.strip() == "--- /dev/null" and idx + 1 < len(lines) and lines[idx + 1].startswith("+++ b/"):
            new_files.add(lines[idx + 1][6:].strip())

    with tempfile.TemporaryDirectory(prefix="semfix_apply_") as tmp:
        tmp_path = Path(tmp)
        for rel in files:
            if rel in new_files:
                continue
            if rel.startswith("/") or ".." in Path(rel).parts:
                return {
                    "applies": False,
                    "normalized_patch": norm,
                    "files_checked": files,
                    "error": f"Unsafe path in diff: {rel}",
                }
            content = file_reader(rel)
            if content is None:
                missing_existing.append(rel)
                continue
            dest = tmp_path / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")

        if missing_existing:
            return {
                "applies": False,
                "normalized_patch": norm,
                "files_checked": files,
                "error": f"Patch edits files not found at target revision: {missing_existing}",
            }

        patch_file = tmp_path / ".candidate.patch"
        patch_file.write_text(norm, encoding="utf-8", newline="\n")
        subprocess.run(["git", "init", "-q"], cwd=tmp, capture_output=True)
        proc = subprocess.run(
            ["git", "apply", "--check", "-v", str(patch_file)],
            cwd=tmp,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        ok = proc.returncode == 0
        output = (proc.stdout + "\n" + proc.stderr).strip()
        return {
            "applies": ok,
            "normalized_patch": norm,
            "files_checked": files,
            "stats": inspect_patch_stats(norm),
            "output": output,
            "error": "" if ok else output,
        }
