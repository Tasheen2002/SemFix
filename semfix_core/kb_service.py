"""Leakage-safe Knowledge Base & hybrid RRF retrieval service wrapping kb/scripts/retrieve.py."""

from __future__ import annotations

import contextlib
import json
import os
import sys
from pathlib import Path
from typing import Any

from . import resolve_root

DEFAULT_DENSE_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


class KBService:
    """In-memory, stdio-safe facade over the frozen SemFix KB (kb-v1.0) and RRF retriever."""

    def __init__(
        self,
        root: str | os.PathLike | None = None,
        enable_dense: bool = True,
        dense_model: str = DEFAULT_DENSE_MODEL,
    ) -> None:
        self.root = resolve_root(root)
        kb_scripts = str(self.root / "kb" / "scripts")
        if kb_scripts not in sys.path:
            sys.path.insert(0, kb_scripts)

        # Ensure HuggingFace / PyTorch never pollute stdout or stall on hf-xet (critical for stdio MCP).
        os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
        os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
        os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

        with contextlib.redirect_stdout(sys.stderr):
            import retrieve as _retrieve

            self._retrieve = _retrieve
            self.entries: list[dict[str, Any]] = _retrieve.load(str(self.root))
            self.fingerprint: str = _retrieve.kb_fingerprint(str(self.root))
            self.frozen: dict[str, Any] | None = _retrieve.verify_frozen(str(self.root))
            self.by_case: dict[int, dict[str, Any]] = {e["case_number"]: e for e in self.entries}
            self.by_id: dict[str, dict[str, Any]] = {e["kb_id"]: e for e in self.entries}
            self.dense_model_name: str | None = dense_model if enable_dense else None
            self._index: Any | None = None
            self._dense_error: str | None = None

    def _ensure_index(self, need_dense: bool) -> Any:
        """Lazily initialize the lexical (+ optional dense) index without writing to stdout."""
        if self._index is not None and (not need_dense or self._index.dense is not None):
            return self._index

        model_to_load = self.dense_model_name if (need_dense and self.dense_model_name) else None
        with contextlib.redirect_stdout(sys.stderr):
            try:
                self._index = self._retrieve.Index(
                    self.entries,
                    dense_model=model_to_load,
                    root=str(self.root),
                )
                self._dense_error = None
            except Exception as exc:
                if need_dense:
                    self._dense_error = str(exc)
                    raise
                self._index = self._retrieve.Index(self.entries, dense_model=None, root=str(self.root))
        return self._index

    @property
    def default_gate(self) -> dict[str, float]:
        return dict(self._retrieve.DEFAULT_GATE)

    def status(self) -> dict[str, Any]:
        manifest_path = self.root / "kb" / "kb_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
        return {
            "kb_version": self.frozen["version"] if self.frozen else "unfrozen",
            "frozen_on": self.frozen["frozen_on"] if self.frozen else None,
            "entries": len(self.entries),
            "entries_sha256": self.fingerprint,
            "fingerprint_verified": self.frozen is not None and self.frozen["entries_sha256"] == self.fingerprint,
            "protocol": self.frozen.get("protocol") if self.frozen else None,
            "dense_model": self.dense_model_name,
            "dense_loaded": self._index is not None and self._index.dense is not None,
            "dense_error": self._dense_error,
            "default_gate": self.default_gate,
            "by_fix_author": manifest.get("by_fix_author", {}),
            "by_category": manifest.get("by_category", {}),
            "by_mechanism": manifest.get("by_mechanism", {}),
        }

    def _format_hit(self, hit: dict[str, Any], include_patch: bool = True, max_patch_chars: int = 6000) -> dict[str, Any]:
        entry = self.by_case[hit["case_number"]]
        b = entry["breakage"]
        beh = entry["behavior"]
        fx = entry["fix"]
        patch = fx["patch"]
        if len(patch) > max_patch_chars:
            patch = patch[:max_patch_chars] + "\n... (patch truncated)"
        out: dict[str, Any] = {
            "rank": hit["rank"],
            "kb_id": hit["kb_id"],
            "case_number": hit["case_number"],
            "score": hit["score"],
            "cosine": hit["cosine"],
            "lexical": hit["lexical"],
            "project": entry["project"],
            "dependency": b["dependency"],
            "old_version": b["old_version"],
            "new_version": b["new_version"],
            "version_update_type": b.get("version_update_type", ""),
            "mechanism": beh["mechanism_family"],
            "category": beh["category"],
            "behavior_description": beh["description"],
            "exception_types": b.get("exception_types", [])[:4],
            "error_lines": b.get("error_lines", [])[:3],
            "fix_type": fx["fix_type"],
            "fix_author": fx["author"],
            "is_reference_answer": fx["is_reference_answer"],
            "explanation": fx["explanation"],
            "changed_files": fx["changed_files"],
            "github_compare_link": entry.get("library_change", {}).get("github_compare_link", ""),
        }
        if include_patch:
            out["patch"] = patch
        return out

    def search_for_case(
        self,
        case_number: int,
        *,
        level: str = "L2",
        k: int = 3,
        scorer: str = "rrf",
        include_researcher_written: bool = True,
        use_gate: bool = True,
        diversify: bool = True,
        symptom_override: dict[str, Any] | None = None,
        include_patch: bool = True,
    ) -> dict[str, Any]:
        """Leakage-safe retrieval for a BUMP benchmark case using ONLY symptoms."""
        if case_number not in self.by_case:
            raise ValueError(f"Unknown behavioral case_number: {case_number}")
        kbe = self.by_case[case_number]
        need_dense = scorer in ("dense", "rrf") or use_gate
        ix = self._ensure_index(need_dense=need_dense)
        gate = self.default_gate if use_gate else None

        breakage = dict(kbe["breakage"])
        if symptom_override:
            for fld in ("failing_test_classes", "exception_types", "error_lines", "slf4j_console"):
                if fld in symptom_override:
                    breakage[fld] = symptom_override[fld]
        q = {"case_number": case_number, "breakage": breakage, "leakage": kbe["leakage"]}

        with contextlib.redirect_stdout(sys.stderr):
            raw_hits = ix.retrieve(
                q,
                level=level,
                k=k,
                scorer=scorer,
                include_researcher_written=include_researcher_written,
                diversify=diversify,
                gate=gate,
            )
        hits = [self._format_hit(h, include_patch=include_patch) for h in raw_hits]
        return {
            "query_mode": "benchmark_case",
            "case_number": case_number,
            "kb_sha256": self.fingerprint,
            "level": level,
            "scorer": scorer,
            "gate": gate,
            "include_researcher_written": include_researcher_written,
            "gated_out": bool(use_gate and not hits),
            "hit_count": len(hits),
            "hits": hits,
        }

    def search_by_symptoms(
        self,
        *,
        dependency: str,
        old_version: str = "",
        new_version: str = "",
        error_lines: list[str] | None = None,
        exception_types: list[str] | None = None,
        failing_test_classes: list[str] | None = None,
        slf4j_console: list[str] | None = None,
        version_update_type: str = "",
        k: int = 3,
        scorer: str = "rrf",
        include_researcher_written: bool = True,
        use_gate: bool = True,
        diversify: bool = True,
        exclude_case_number: int | None = None,
        level: str = "NONE",
        include_patch: bool = True,
    ) -> dict[str, Any]:
        """Search the KB using arbitrary breakage symptoms (with optional server-enforced leakage lock)."""
        if ":" in dependency:
            group_id, artifact_id = dependency.split(":", 1)
        else:
            group_id, artifact_id = "", dependency

        if exclude_case_number is not None:
            if exclude_case_number not in self.by_case:
                raise ValueError(f"Unknown exclusion case_number: {exclude_case_number}")
            leakage = self.by_case[exclude_case_number]["leakage"]
            case_num = exclude_case_number
            effective_level = level if level != "NONE" else "L2"
        else:
            leakage = {"exclude_L1": [], "exclude_L2": [], "exclude_L3": []}
            case_num = -1
            effective_level = "NONE"

        q = {
            "case_number": case_num,
            "leakage": leakage,
            "breakage": {
                "dependency": dependency,
                "group_id": group_id,
                "artifact_id": artifact_id,
                "old_version": old_version,
                "new_version": new_version,
                "version_update_type": version_update_type,
                "failing_test_classes": failing_test_classes or [],
                "exception_types": exception_types or [],
                "error_lines": error_lines or [],
                "slf4j_console": slf4j_console or [],
            },
        }
        need_dense = scorer in ("dense", "rrf") or use_gate
        ix = self._ensure_index(need_dense=need_dense)
        gate = self.default_gate if use_gate else None

        with contextlib.redirect_stdout(sys.stderr):
            raw_hits = ix.retrieve(
                q,
                level=effective_level,
                k=k,
                scorer=scorer,
                include_researcher_written=include_researcher_written,
                diversify=diversify,
                gate=gate,
            )
        hits = [self._format_hit(h, include_patch=include_patch) for h in raw_hits]
        return {
            "query_mode": "symptoms",
            "kb_sha256": self.fingerprint,
            "level": effective_level,
            "scorer": scorer,
            "gate": gate,
            "include_researcher_written": include_researcher_written,
            "gated_out": bool(use_gate and not hits),
            "hit_count": len(hits),
            "hits": hits,
        }

    def excluded_case_numbers(self, target_case: int, level: str) -> set[int]:
        """Exact set of case_numbers forbidden from retrieval for `target_case` at `level`."""
        if target_case not in self.by_case:
            return {target_case}
        if level == "NONE":
            return {target_case}
        return set(self.by_case[target_case]["leakage"][f"exclude_{level}"]) | {target_case}

    def get_entry(self, key: int | str) -> dict[str, Any]:
        if isinstance(key, int) or (isinstance(key, str) and key.isdigit()):
            n = int(key)
            if n not in self.by_case:
                raise KeyError(f"KB case_number not found: {n}")
            return self.by_case[n]
        if key not in self.by_id:
            raise KeyError(f"KB id not found: {key}")
        return self.by_id[key]

    def list_cases(
        self,
        *,
        category: str | None = None,
        mechanism: str | None = None,
        reference_group: str | None = None,
        project: str | None = None,
    ) -> list[dict[str, Any]]:
        rows = []
        for e in self.entries:
            if category and e["behavior"]["category"] != category:
                continue
            if mechanism and e["behavior"]["mechanism_family"] != mechanism:
                continue
            if reference_group and e["fix"]["reference_group"] != reference_group:
                continue
            if project and project.lower() not in e["project"].lower():
                continue
            rows.append(
                {
                    "kb_id": e["kb_id"],
                    "case_number": e["case_number"],
                    "project": e["project"],
                    "dependency": e["breakage"]["dependency"],
                    "old_version": e["breakage"]["old_version"],
                    "new_version": e["breakage"]["new_version"],
                    "category": e["behavior"]["category"],
                    "mechanism": e["behavior"]["mechanism_family"],
                    "reference_group": e["fix"]["reference_group"],
                    "fix_type": e["fix"]["fix_type"],
                    "fold": e["leakage"]["fold"],
                }
            )
        return rows
