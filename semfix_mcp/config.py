"""Immutable server-side configuration and mode/anti-leakage policy for semfix-mcp."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from semfix_core import resolve_root

Mode = Literal["BENCHMARK_EVAL", "REAL_WORLD", "RESEARCH_EXPLORE"]
Condition = Literal["A", "B", "C", "D"]
LeakageLevel = Literal["L1", "L2", "L3"]
Scorer = Literal["rrf", "hybrid", "bm25", "dense"]


def _env_bool(name: str, default: bool) -> bool:
    val = os.environ.get(name)
    if val is None or val == "":
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


@dataclass(frozen=True)
class ServerConfig:
    root: Path
    mode: Mode = "RESEARCH_EXPLORE"
    condition: Condition = "D"
    target_case: int | None = None
    leakage_level: LeakageLevel = "L2"
    include_researcher_written: bool = True
    scorer: Scorer = "rrf"
    use_gate: bool = True
    enable_dense: bool = True
    max_attempts: int = 5
    run_label: str = "mcp_session"
    docker_timeout: int = 600
    strict_test_counts: bool = False
    transport: str = "stdio"

    def __post_init__(self) -> None:
        if self.mode not in ("BENCHMARK_EVAL", "REAL_WORLD", "RESEARCH_EXPLORE"):
            raise ValueError(f"Invalid SEMFIX_MODE: {self.mode}")
        if self.mode == "BENCHMARK_EVAL":
            if self.condition not in ("A", "B", "C", "D"):
                raise ValueError(f"Invalid SEMFIX_CONDITION: {self.condition}")
            if self.target_case is None:
                raise ValueError("SEMFIX_TARGET_CASE must be set when SEMFIX_MODE=BENCHMARK_EVAL")
            if self.leakage_level not in ("L1", "L2", "L3"):
                raise ValueError(f"Invalid SEMFIX_LEAKAGE_LEVEL: {self.leakage_level}")

    @property
    def rag_enabled(self) -> bool:
        if self.mode == "BENCHMARK_EVAL":
            return self.condition in ("B", "D")
        return True

    @property
    def repo_tools_enabled(self) -> bool:
        if self.mode == "BENCHMARK_EVAL":
            return self.condition in ("C", "D")
        return True

    @property
    def explore_tools_enabled(self) -> bool:
        return self.mode == "RESEARCH_EXPLORE"

    @property
    def real_world_tools_enabled(self) -> bool:
        return self.mode in ("REAL_WORLD", "RESEARCH_EXPLORE")

    @property
    def benchmark_tools_enabled(self) -> bool:
        return self.mode in ("BENCHMARK_EVAL", "RESEARCH_EXPLORE")

    @property
    def effective_max_attempts(self) -> int:
        if self.mode == "BENCHMARK_EVAL" and self.condition in ("A", "B"):
            return 1
        return max(1, self.max_attempts)

    @classmethod
    def from_env(cls) -> "ServerConfig":
        root = resolve_root(os.environ.get("SEMFIX_ROOT"))
        mode = os.environ.get("SEMFIX_MODE", "RESEARCH_EXPLORE").strip().upper()
        cond = os.environ.get("SEMFIX_CONDITION", "D").strip().upper()
        target_raw = os.environ.get("SEMFIX_TARGET_CASE", "").strip()
        target_case = int(target_raw) if target_raw else None
        level = os.environ.get("SEMFIX_LEAKAGE_LEVEL", "L2").strip().upper()
        include_rw = _env_bool("SEMFIX_INCLUDE_RW", True)
        scorer = os.environ.get("SEMFIX_SCORER", "rrf").strip().lower()
        use_gate = _env_bool("SEMFIX_USE_GATE", True)
        enable_dense = _env_bool("SEMFIX_ENABLE_DENSE", True)
        default_attempts = 1 if (mode == "BENCHMARK_EVAL" and cond in ("A", "B")) else 5
        max_attempts = int(os.environ.get("SEMFIX_MAX_ATTEMPTS", str(default_attempts)))
        run_label = os.environ.get("SEMFIX_RUN_LABEL", f"mcp_{mode.lower()}_{cond}" if mode == "BENCHMARK_EVAL" else "mcp_session")
        docker_timeout = int(os.environ.get("SEMFIX_DOCKER_TIMEOUT", "600"))
        strict_test_counts = _env_bool("SEMFIX_STRICT_TEST_COUNTS", False)
        transport = os.environ.get("SEMFIX_TRANSPORT", "stdio").strip().lower()
        return cls(
            root=root,
            mode=mode,  # type: ignore[arg-type]
            condition=cond,  # type: ignore[arg-type]
            target_case=target_case,
            leakage_level=level,  # type: ignore[arg-type]
            include_researcher_written=include_rw,
            scorer=scorer,  # type: ignore[arg-type]
            use_gate=use_gate,
            enable_dense=enable_dense,
            max_attempts=max_attempts,
            run_label=run_label,
            docker_timeout=docker_timeout,
            strict_test_counts=strict_test_counts,
            transport=transport,
        )
