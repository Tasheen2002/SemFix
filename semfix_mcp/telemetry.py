"""Session telemetry & provenance recorder for MCP repair runs (compatible with pipeline/runs/)."""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from .config import ServerConfig


class SessionTelemetry:
    """Tracks tool calls, retrieved KB entries, and evaluation attempts per case."""

    def __init__(self, config: ServerConfig, kb_sha256: str) -> None:
        self.config = config
        self.kb_sha256 = kb_sha256
        safe_label = re.sub(r"[^A-Za-z0-9._-]", "_", config.run_label)
        self.run_dir = config.root / "pipeline" / "runs" / safe_label
        self._sessions: dict[str, dict[str, Any]] = {}

    def _bucket(self, key: str, case_number: int | None = None) -> dict[str, Any]:
        if key not in self._sessions:
            self._sessions[key] = {
                "case": case_number,
                "label": self.config.run_label,
                "mode": self.config.mode,
                "condition": self.config.condition if self.config.mode == "BENCHMARK_EVAL" else self.config.mode,
                "level": self.config.leakage_level if self.config.mode == "BENCHMARK_EVAL" else None,
                "include_researcher_written": self.config.include_researcher_written,
                "scorer": self.config.scorer,
                "kb_sha256": self.kb_sha256,
                "date": datetime.date.today().isoformat(),
                "retrieved": [],
                "tool_events": [],
                "attempts": [],
                "attempts_used": 0,
                "best_ref": 0.0,
                "final_verdict": None,
            }
        return self._sessions[key]

    def attempts_used(self, case_number: int) -> int:
        return self._bucket(f"case{case_number}", case_number)["attempts_used"]

    def record_event(self, key: str, tool: str, summary: dict[str, Any], case_number: int | None = None) -> None:
        b = self._bucket(key, case_number)
        b["tool_events"].append(
            {
                "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "tool": tool,
                **summary,
            }
        )

    def record_retrieval(self, case_number: int | None, hits: list[dict[str, Any]]) -> None:
        key = f"case{case_number}" if case_number is not None else "real_world"
        b = self._bucket(key, case_number)
        b["retrieved"] = [
            {
                "case": h["case_number"],
                "kb_id": h["kb_id"],
                "mechanism": h["mechanism"],
                "fix_author": h["fix_author"],
                "score": h["score"],
                "cosine": h["cosine"],
                "lexical": h["lexical"],
            }
            for h in hits
        ]
        self.record_event(key, "search_kb", {"hit_cases": [h["case_number"] for h in hits]}, case_number)

    def record_attempt(self, case_number: int, patch_text: str, harness_result: dict[str, Any]) -> int:
        key = f"case{case_number}"
        b = self._bucket(key, case_number)
        attempt_no = b["attempts_used"] + 1
        b["attempts_used"] = attempt_no

        patches_dir = self.run_dir / "patches"
        patches_dir.mkdir(parents=True, exist_ok=True)
        pf = patches_dir / f"case{case_number}_attempt{attempt_no}.patch"
        pf.write_text(patch_text, encoding="utf-8", newline="\n")

        ref_val = float(harness_result.get("ref", 0.0) or 0.0)
        b["best_ref"] = max(b["best_ref"], ref_val)
        verdict = harness_result.get("verdict")
        b["attempts"].append(
            {
                "attempt": attempt_no,
                "verdict": verdict,
                "ref": ref_val,
                "failed_checks": harness_result.get("failed_checks", []),
                "flaky": harness_result.get("flaky", False),
                "patch": str(pf.relative_to(self.config.root)),
                "log": harness_result.get("log"),
                "seconds": harness_result.get("seconds"),
            }
        )
        if verdict == "REPAIRED" or b["final_verdict"] != "REPAIRED":
            b["final_verdict"] = verdict
        self.save(key)
        return attempt_no

    def save(self, key: str) -> Path:
        self.run_dir.mkdir(parents=True, exist_ok=True)
        out = self.run_dir / f"{key}.json"
        out.write_text(json.dumps(self._sessions[key], indent=1), encoding="utf-8")
        return out
