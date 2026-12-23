"""Breakage log parsing and read-only repository exploration (wrapping pipeline/scripts/context.py)."""

from __future__ import annotations

import csv
import fnmatch
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from . import resolve_root


class ContextService:
    """Reads BREAKING build logs and provides safe read-only file access for BUMP or local repos."""

    def __init__(self, root: str | os.PathLike | None = None) -> None:
        self.root = resolve_root(root)
        pipe_scripts = str(self.root / "pipeline" / "scripts")
        if pipe_scripts not in sys.path:
            sys.path.insert(0, pipe_scripts)
        import context as _ctx

        self._ctx = _ctx
        self.cases: dict[int, dict[str, Any]] = {
            c["case"]: c
            for c in json.loads((self.root / "fix_mining" / "cases.json").read_text(encoding="utf-8"))
        }
        with open(
            self.root / "results" / "classification_v1.0" / "behavioral_classification.csv",
            encoding="utf-8",
        ) as fh:
            self._cls_by_id = {r["case_id"]: r for r in csv.DictReader(fh)}

    def _case_record(self, case_number: int) -> dict[str, Any]:
        if case_number not in self.cases:
            raise ValueError(f"Unknown behavioral case_number: {case_number}")
        return self.cases[case_number]

    def case_repo_path(self, case_number: int) -> Path:
        c = self._case_record(case_number)
        return self.root / "fix_mining" / "repos" / c["repo"]

    def repo_is_available(self, case_number: int) -> bool:
        p = self.case_repo_path(case_number)
        return p.exists() and (p / ".git").exists()

    def get_case_breakage(
        self,
        case_number: int,
        *,
        include_code_context: bool = True,
        context_budget: int = 60000,
    ) -> dict[str, Any]:
        """Return ONLY raw build-log symptoms (never classification labels or fixes) + optional code context."""
        c = self._case_record(case_number)
        cls_row = self._cls_by_id[c["id"]]
        log_path = self.root / cls_row["breaking_log"]
        dep = f"{c['group']}:{c['artifact']}"
        breakage = self._ctx.breakage_from_log(str(log_path), dep, c["old"], c["new"])
        # Derive project prefixes from the parsed failing test classes themselves (zero KB dependency)
        prefixes = tuple(
            sorted(
                {
                    ".".join(t.split(".")[:3]) + "."
                    for t in breakage["failing_test_classes"]
                    if t.count(".") >= 3
                }
            )
        )
        if prefixes:
            breakage = self._ctx.breakage_from_log(str(log_path), dep, c["old"], c["new"], prefixes)

        result: dict[str, Any] = {
            "case_number": case_number,
            "case_id": c["id"],
            "project": c["slug"],
            "breakage": breakage,
            "repo_available": self.repo_is_available(case_number),
        }

        if include_code_context:
            if result["repo_available"]:
                repo = self._ctx.Repo(str(self.case_repo_path(case_number)), c["id"])
                try:
                    items = self._ctx.code_context(repo, breakage, budget_chars=context_budget)
                finally:
                    repo.close()
                result["context_files"] = [
                    {"path": path, "kind": kind, "chars": len(text), "content": text}
                    for path, kind, text in items
                ]
            else:
                result["context_files"] = []
                result["repo_warning"] = (
                    f"Local mirror fix_mining/repos/{c['repo']} is not cloned yet. "
                    "Clone from fix_mining/fixes_v1.0/repo_snapshot.json to enable repo file context."
                )
        return result

    def parse_arbitrary_log(
        self,
        *,
        dependency: str,
        old_version: str,
        new_version: str,
        log_text: str | None = None,
        log_path: str | None = None,
        repo_path: str | None = None,
        include_code_context: bool = False,
        context_budget: int = 60000,
    ) -> dict[str, Any]:
        """Parse any real-world Maven build failure log (string or file path)."""
        if not log_text and not log_path:
            raise ValueError("Provide either log_text or log_path.")
        tmp_path: str | None = None
        try:
            if log_text is not None:
                fd, tmp_path = tempfile.mkstemp(prefix="semfix_log_", suffix=".log")
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    fh.write(log_text)
                target_log = tmp_path
            else:
                target_log = str(Path(log_path).expanduser().resolve())

            breakage = self._ctx.breakage_from_log(target_log, dependency, old_version, new_version)
            prefixes = tuple(
                sorted(
                    {
                        ".".join(t.split(".")[:3]) + "."
                        for t in breakage["failing_test_classes"]
                        if t.count(".") >= 3
                    }
                )
            )
            if prefixes:
                breakage = self._ctx.breakage_from_log(target_log, dependency, old_version, new_version, prefixes)
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.unlink(tmp_path)

        out: dict[str, Any] = {"breakage": breakage}
        if include_code_context and repo_path:
            rpath = Path(repo_path).expanduser().resolve()
            if (rpath / ".git").exists():
                repo = self._ctx.Repo(str(rpath), "HEAD")
                try:
                    items = self._ctx.code_context(repo, breakage, budget_chars=context_budget)
                finally:
                    repo.close()
                out["context_files"] = [
                    {"path": path, "kind": kind, "chars": len(text), "content": text}
                    for path, kind, text in items
                ]
        return out

    # --- Safe Read-Only Repo Tools (Conditions C/D & Real-World) ---

    def _resolve_repo_and_rev(
        self,
        *,
        case_number: int | None = None,
        repo_path: str | None = None,
        rev: str | None = None,
    ) -> tuple[Path, str | None]:
        if case_number is not None:
            c = self._case_record(case_number)
            p = self.case_repo_path(case_number)
            if not (p.exists() and (p / ".git").exists()):
                raise FileNotFoundError(
                    f"Repository mirror for case {case_number} not found at {p}. "
                    "Clone from fix_mining/fixes_v1.0/repo_snapshot.json."
                )
            return p, c["id"]
        if not repo_path:
            raise ValueError("Provide either case_number or repo_path.")
        p = Path(repo_path).expanduser().resolve()
        if not p.exists():
            raise FileNotFoundError(f"Repository path does not exist: {p}")
        use_rev = rev if rev else ("HEAD" if (p / ".git").exists() else None)
        return p, use_rev

    def list_files(
        self,
        *,
        case_number: int | None = None,
        repo_path: str | None = None,
        glob_pattern: str = "*",
        limit: int = 200,
    ) -> dict[str, Any]:
        p, rev = self._resolve_repo_and_rev(case_number=case_number, repo_path=repo_path)
        if rev is not None:
            proc = subprocess.run(
                ["git", "-C", str(p), "ls-tree", "-r", "--name-only", rev],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=True,
            )
            all_files = proc.stdout.splitlines()
        else:
            all_files = [
                str(f.relative_to(p)).replace("\\", "/")
                for f in sorted(p.rglob("*"))
                if f.is_file() and ".git" not in f.parts and "target" not in f.parts
            ]
        if glob_pattern and glob_pattern != "*":
            matched = [
                f
                for f in all_files
                if fnmatch.fnmatch(f, glob_pattern) or fnmatch.fnmatch(f.rsplit("/", 1)[-1], glob_pattern)
            ]
        else:
            matched = all_files
        return {
            "total_matched": len(matched),
            "truncated": len(matched) > limit,
            "files": matched[:limit],
        }

    def read_file_raw(
        self,
        path: str,
        *,
        case_number: int | None = None,
        repo_path: str | None = None,
    ) -> str | None:
        """Read full raw text of a repository-relative file (safe against path traversal)."""
        rel = path.replace("\\", "/").lstrip("./")
        if rel.startswith("/") or ".." in Path(rel).parts:
            raise ValueError(f"Unsafe repository-relative path: {path}")
        p, rev = self._resolve_repo_and_rev(case_number=case_number, repo_path=repo_path)
        if rev is not None:
            proc = subprocess.run(
                ["git", "-C", str(p), "show", f"{rev}:{rel}"],
                capture_output=True,
            )
            if proc.returncode != 0:
                return None
            return proc.stdout.decode("utf-8", "replace")
        target = (p / rel).resolve()
        if not str(target).startswith(str(p)):
            raise ValueError(f"Path escapes repository root: {path}")
        if not target.is_file():
            return None
        return target.read_text(encoding="utf-8", errors="replace")

    def read_file(
        self,
        path: str,
        *,
        start_line: int = 1,
        end_line: int = 250,
        with_line_numbers: bool = True,
        case_number: int | None = None,
        repo_path: str | None = None,
    ) -> dict[str, Any]:
        """Read a line range from a repository file, prefixed with 1-based line numbers."""
        raw = self.read_file_raw(path, case_number=case_number, repo_path=repo_path)
        if raw is None:
            raise FileNotFoundError(f"File not found in repository: {path}")
        lines = raw.splitlines()
        total = len(lines)
        s = max(1, start_line)
        e = min(total, max(s, end_line))
        slice_lines = lines[s - 1 : e]
        if with_line_numbers:
            width = max(4, len(str(e)))
            content = "\n".join(f"{idx:>{width}} | {ln}" for idx, ln in enumerate(slice_lines, start=s))
        else:
            content = "\n".join(slice_lines)
        return {
            "path": path,
            "total_lines": total,
            "start_line": s,
            "end_line": e,
            "truncated": e < total,
            "content": content,
        }

    def search_repo(
        self,
        pattern: str,
        *,
        path_glob: str = "*",
        max_results: int = 30,
        case_number: int | None = None,
        repo_path: str | None = None,
    ) -> dict[str, Any]:
        """Search files in the breaking commit (git grep) or local working tree."""
        p, rev = self._resolve_repo_and_rev(case_number=case_number, repo_path=repo_path)
        hits: list[dict[str, Any]] = []
        if rev is not None:
            cmd = ["git", "-C", str(p), "grep", "-n", "-I", "-E", pattern, rev]
            if path_glob and path_glob != "*":
                cmd += ["--", path_glob]
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            # git grep returns 1 when no matches
            if proc.returncode not in (0, 1):
                raise RuntimeError(proc.stderr.strip() or f"git grep failed with exit {proc.returncode}")
            prefix = f"{rev}:"
            for ln in proc.stdout.splitlines():
                if ln.startswith(prefix):
                    ln = ln[len(prefix) :]
                parts = ln.split(":", 2)
                if len(parts) == 3 and parts[1].isdigit():
                    hits.append({"path": parts[0], "line": int(parts[1]), "text": parts[2][:240]})
                    if len(hits) >= max_results:
                        break
        else:
            rx = re.compile(pattern)
            for f in self.list_files(repo_path=str(p), glob_pattern=path_glob, limit=5000)["files"]:
                txt = self.read_file_raw(f, repo_path=str(p)) or ""
                for idx, ln in enumerate(txt.splitlines(), start=1):
                    if rx.search(ln):
                        hits.append({"path": f, "line": idx, "text": ln[:240]})
                        if len(hits) >= max_results:
                            break
                if len(hits) >= max_results:
                    break
        return {"pattern": pattern, "match_count": len(hits), "matches": hits}
