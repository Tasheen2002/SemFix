"""SemFix Agent MCP Server (FastMCP) exposing KB retrieval, repo context, and Docker verification."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import sys
from typing import Any

# Configure logging strictly to stderr before importing third-party packages.
logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
    format="%(asctime)s [semfix-mcp] %(levelname)s %(message)s",
)
logger = logging.getLogger("semfix_mcp")

os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

try:
    from mcp.server.mcpserver import Context, MCPServer
except ImportError:  # pragma: no cover - fallback for mcp 1.x
    from mcp.server.fastmcp import Context, FastMCP as MCPServer  # type: ignore[no-redef]

from semfix_core.context_service import ContextService
from semfix_core.harness_service import HarnessService
from semfix_core.kb_service import KBService
from semfix_core.patch_utils import check_patch_applies_via_reader, extract_patch, normalize_unified_diff
from semfix_mcp.config import ServerConfig
from semfix_mcp.telemetry import SessionTelemetry

REPAIR_SYSTEM_RULES = """You repair Java Maven projects whose tests broke after a dependency update changed the dependency's behavior.

Hard rules (patches that violate them are rejected automatically by the verification harness):
1. Keep the updated dependency at the new version or higher. Do not revert, downgrade, exclude, or remove it.
2. Do not delete, disable, skip, or weaken tests (no @Ignore/@Disabled, no removed assertions or test methods).
   Updating an expected value is allowed only when the new library behavior is the intended behavior.
3. Every test that passed before the dependency update must still pass (no regressions).
4. You may update source code, test code, configuration files, or build files (including pom.xml) as needed to adapt to the behavioral change.
5. Prefer the smallest, cleanest change that directly addresses the behavior change.
6. Output unified diffs (git format) with paths relative to the repository root, and verify with `check_patch_applies` before calling `evaluate_patch`."""


def create_server(config: ServerConfig | None = None) -> MCPServer:
    """Create and configure a SemFix MCPServer enforcing `config` policies."""
    cfg = config or ServerConfig.from_env()
    kb = KBService(root=cfg.root, enable_dense=cfg.enable_dense)
    ctx_svc = ContextService(root=cfg.root)
    harness = HarnessService(root=cfg.root)
    telemetry = SessionTelemetry(cfg, kb.fingerprint)

    mcp = MCPServer(
        name="semfix",
        instructions=(
            "SemFix provides leakage-safe retrieval over frozen Java behavioral-breakage repairs (kb-v1.0), "
            "read-only repository inspection at breaking commits, and Docker-based 5-check patch verification."
        ),
    )

    def _resolve_case(case_number: int | None) -> int:
        if cfg.mode == "BENCHMARK_EVAL":
            assert cfg.target_case is not None
            if case_number is not None and case_number != cfg.target_case:
                raise ValueError(
                    f"Server is locked to BENCHMARK_EVAL target case {cfg.target_case}; cannot access case {case_number}."
                )
            return cfg.target_case
        if case_number is None:
            raise ValueError("`case_number` is required outside BENCHMARK_EVAL mode.")
        return case_number

    async def _report_progress(ctx: Context | None, progress: float, total: float) -> None:
        if ctx is not None and getattr(ctx, "_request_context", None) is not None:
            try:
                await ctx.report_progress(progress, total)
            except Exception:
                pass

    # =========================================================================
    # 1. Status & Provenance (Always available)
    # =========================================================================

    @mcp.tool()
    def kb_status() -> dict[str, Any]:
        """Return frozen KB integrity (kb-v1.0 SHA-256), active server mode, and leakage policy."""
        st = kb.status()
        st["server_policy"] = {
            "mode": cfg.mode,
            "condition": cfg.condition if cfg.mode == "BENCHMARK_EVAL" else None,
            "target_case": cfg.target_case,
            "leakage_level": cfg.leakage_level if cfg.mode == "BENCHMARK_EVAL" else "configurable",
            "rag_enabled": cfg.rag_enabled,
            "repo_tools_enabled": cfg.repo_tools_enabled,
            "include_researcher_written": cfg.include_researcher_written,
            "scorer": cfg.scorer,
            "use_gate": cfg.use_gate,
            "max_attempts": cfg.effective_max_attempts,
        }
        return st

    # =========================================================================
    # 2. Breakage & Context Tools
    # =========================================================================

    if cfg.benchmark_tools_enabled:

        @mcp.tool()
        def get_breakage_context(
            case_number: int | None = None,
            include_code_context: bool = True,
            context_budget: int = 60000,
        ) -> dict[str, Any]:
            """Read raw BREAKING build-log symptoms (no ground-truth labels) and initial code context for a BUMP case."""
            n = _resolve_case(case_number)
            res = ctx_svc.get_case_breakage(
                n,
                include_code_context=include_code_context,
                context_budget=context_budget,
            )
            telemetry.record_event(
                f"case{n}",
                "get_breakage_context",
                {"context_files": len(res.get("context_files", []))},
                case_number=n,
            )
            return res

    if cfg.real_world_tools_enabled:

        @mcp.tool()
        def parse_build_log(
            dependency: str,
            old_version: str,
            new_version: str,
            log_text: str | None = None,
            log_path: str | None = None,
            repo_path: str | None = None,
            include_code_context: bool = False,
        ) -> dict[str, Any]:
            """Parse any real-world Maven failure log into structured breakage symptoms (for KB search & repair)."""
            return ctx_svc.parse_arbitrary_log(
                dependency=dependency,
                old_version=old_version,
                new_version=new_version,
                log_text=log_text,
                log_path=log_path,
                repo_path=repo_path,
                include_code_context=include_code_context,
            )

    # =========================================================================
    # 3. Knowledge Base Retrieval (Gated off in BENCHMARK_EVAL Conditions A & C)
    # =========================================================================

    if cfg.rag_enabled:

        @mcp.tool()
        async def search_kb(
            case_number: int | None = None,
            dependency: str | None = None,
            old_version: str = "",
            new_version: str = "",
            error_lines: list[str] | None = None,
            exception_types: list[str] | None = None,
            failing_test_classes: list[str] | None = None,
            slf4j_console: list[str] | None = None,
            k: int = 3,
            level: str | None = None,
            scorer: str | None = None,
            use_gate: bool | None = None,
            include_researcher_written: bool | None = None,
            ctx: Context | None = None,
        ) -> dict[str, Any]:
            """Search the frozen SemFix KB (RRF dense+BM25 + relevance gate) for similar past behavioral breakages & fixes.

            In BENCHMARK_EVAL mode, target case, leakage level (L1/L2/L3), scorer, gate, and researcher-written
            flags are strictly locked server-side to guarantee anti-leakage invariants R1-R7.
            """
            logger.info("search_kb invoked (mode=%s, case=%s, dep=%s)", cfg.mode, case_number, dependency)

            if cfg.mode == "BENCHMARK_EVAL":
                n = _resolve_case(case_number)
                # Server-enforced policy: ignore caller attempts to weaken leakage or switch target.
                if dependency or error_lines or exception_types:
                    # Even custom symptom queries MUST exclude the locked target case & its L1/L2/L3 group!
                    res = await asyncio.to_thread(
                        kb.search_by_symptoms,
                        dependency=dependency or kb.by_case[n]["breakage"]["dependency"],
                        old_version=old_version or kb.by_case[n]["breakage"]["old_version"],
                        new_version=new_version or kb.by_case[n]["breakage"]["new_version"],
                        error_lines=error_lines,
                        exception_types=exception_types,
                        failing_test_classes=failing_test_classes,
                        slf4j_console=slf4j_console,
                        k=min(max(1, k), 5),
                        scorer=cfg.scorer,
                        include_researcher_written=cfg.include_researcher_written,
                        use_gate=cfg.use_gate,
                        exclude_case_number=n,
                        level=cfg.leakage_level,
                    )
                else:
                    res = await asyncio.to_thread(
                        kb.search_for_case,
                        n,
                        level=cfg.leakage_level,
                        k=min(max(1, k), 5),
                        scorer=cfg.scorer,
                        include_researcher_written=cfg.include_researcher_written,
                        use_gate=cfg.use_gate,
                    )
                telemetry.record_retrieval(n, res["hits"])
                return res

            # REAL_WORLD or RESEARCH_EXPLORE mode
            eff_scorer = scorer or cfg.scorer
            eff_gate = cfg.use_gate if use_gate is None else use_gate
            eff_rw = cfg.include_researcher_written if include_researcher_written is None else include_researcher_written

            if case_number is not None and not dependency:
                eff_level = level or cfg.leakage_level
                res = await asyncio.to_thread(
                    kb.search_for_case,
                    case_number,
                    level=eff_level,
                    k=k,
                    scorer=eff_scorer,
                    include_researcher_written=eff_rw,
                    use_gate=eff_gate,
                )
                telemetry.record_retrieval(case_number, res["hits"])
                return res

            if not dependency:
                raise ValueError("Provide either `case_number` (BUMP case) or `dependency` + `error_lines` (symptoms).")

            res = await asyncio.to_thread(
                kb.search_by_symptoms,
                dependency=dependency,
                old_version=old_version,
                new_version=new_version,
                error_lines=error_lines,
                exception_types=exception_types,
                failing_test_classes=failing_test_classes,
                slf4j_console=slf4j_console,
                k=k,
                scorer=eff_scorer,
                include_researcher_written=eff_rw,
                use_gate=eff_gate,
                exclude_case_number=case_number,
                level=level or ("L2" if case_number is not None else "NONE"),
            )
            telemetry.record_retrieval(case_number, res["hits"])
            return res

    # =========================================================================
    # 4. Agentic Repo Exploration Tools (Gated off in BENCHMARK_EVAL A & B)
    # =========================================================================

    if cfg.repo_tools_enabled:

        @mcp.tool()
        def repo_list_files(
            glob_pattern: str = "*",
            limit: int = 200,
            case_number: int | None = None,
            repo_path: str | None = None,
        ) -> dict[str, Any]:
            """List repository files at the breaking commit (read-only)."""
            if cfg.mode == "BENCHMARK_EVAL":
                n = _resolve_case(case_number)
                return ctx_svc.list_files(case_number=n, glob_pattern=glob_pattern, limit=limit)
            return ctx_svc.list_files(
                case_number=case_number,
                repo_path=repo_path,
                glob_pattern=glob_pattern,
                limit=limit,
            )

        @mcp.tool()
        def repo_read_file(
            path: str,
            start_line: int = 1,
            end_line: int = 250,
            case_number: int | None = None,
            repo_path: str | None = None,
        ) -> dict[str, Any]:
            """Read a line-numbered slice of a file at the breaking commit (implements READ_FILE for Conditions C/D)."""
            if cfg.mode == "BENCHMARK_EVAL":
                n = _resolve_case(case_number)
                res = ctx_svc.read_file(path, start_line=start_line, end_line=end_line, case_number=n)
                telemetry.record_event(f"case{n}", "repo_read_file", {"path": path, "lines": [start_line, end_line]}, n)
                return res
            return ctx_svc.read_file(
                path,
                start_line=start_line,
                end_line=end_line,
                case_number=case_number,
                repo_path=repo_path,
            )

        @mcp.tool()
        def repo_search(
            pattern: str,
            path_glob: str = "*",
            max_results: int = 30,
            case_number: int | None = None,
            repo_path: str | None = None,
        ) -> dict[str, Any]:
            """Search code with regex (`git grep -E`) at the breaking commit without mutating the repo."""
            if cfg.mode == "BENCHMARK_EVAL":
                n = _resolve_case(case_number)
                res = ctx_svc.search_repo(pattern, path_glob=path_glob, max_results=max_results, case_number=n)
                telemetry.record_event(f"case{n}", "repo_search", {"pattern": pattern, "hits": res["match_count"]}, n)
                return res
            return ctx_svc.search_repo(
                pattern,
                path_glob=path_glob,
                max_results=max_results,
                case_number=case_number,
                repo_path=repo_path,
            )

    # =========================================================================
    # 5. Patch Validation & Verification Harness Tools
    # =========================================================================

    @mcp.tool()
    def check_patch_applies(
        patch_diff: str,
        case_number: int | None = None,
        repo_path: str | None = None,
    ) -> dict[str, Any]:
        """Fast (<1s) pre-flight check: normalizes diff hunk headers and verifies `git apply --check` locally."""
        extracted = extract_patch(patch_diff) or normalize_unified_diff(patch_diff)
        if cfg.mode == "BENCHMARK_EVAL":
            n = _resolve_case(case_number)
            reader = lambda rel: ctx_svc.read_file_raw(rel, case_number=n)
        elif case_number is not None:
            reader = lambda rel: ctx_svc.read_file_raw(rel, case_number=case_number)
        elif repo_path is not None:
            reader = lambda rel: ctx_svc.read_file_raw(rel, repo_path=repo_path)
        else:
            raise ValueError("Provide `case_number` or `repo_path`.")
        return check_patch_applies_via_reader(extracted, reader)

    if cfg.benchmark_tools_enabled:

        @mcp.tool()
        async def evaluate_patch(
            patch_diff: str,
            case_number: int | None = None,
            label: str | None = None,
            ctx: Context | None = None,
        ) -> dict[str, Any]:
            """Verify a candidate unified diff on the BUMP BREAKING Docker image using the 5-check SemFix harness.

            Checks: APPLIES, BUILD, TARGET_FIXED, NO_REGRESSION (against PRE baseline), UPDATE_KEPT (dependency:tree).
            Returns verdict (REPAIRED | NOT_REPAIRED | INCONCLUSIVE), REF score, failed checks, and error excerpt.
            """
            n = _resolve_case(case_number)
            used = telemetry.attempts_used(n)
            if cfg.mode == "BENCHMARK_EVAL" and used >= cfg.effective_max_attempts:
                return {
                    "case": n,
                    "verdict": "MAX_ATTEMPTS_REACHED",
                    "attempts_used": used,
                    "max_attempts": cfg.effective_max_attempts,
                    "error": f"Attempt budget exhausted ({used}/{cfg.effective_max_attempts}) for condition {cfg.condition}.",
                }

            norm_patch = extract_patch(patch_diff) or normalize_unified_diff(patch_diff)
            attempt_no = used + 1
            eff_label = f"{label or cfg.run_label}__attempt{attempt_no}"

            logger.info("Running Docker 5-check harness for case %s (attempt %s)", n, attempt_no)
            await _report_progress(ctx, 0, 100)

            res = await asyncio.to_thread(
                harness.evaluate_benchmark_patch,
                case_number=n,
                patch_text=norm_patch,
                label=eff_label,
                timeout_seconds=cfg.docker_timeout,
                strict_test_counts=cfg.strict_test_counts,
                include_reference_overlap=(cfg.mode != "BENCHMARK_EVAL"),
            )

            await _report_progress(ctx, 100, 100)

            # Never burn an attempt budget on infrastructure/Docker unavailability.
            if res.get("verdict") != "INCONCLUSIVE":
                telemetry.record_attempt(n, norm_patch, res)

            # Return a clean response (never leak reference-fix similarity during BENCHMARK_EVAL).
            response = dict(res)
            response["attempt_number"] = attempt_no
            response["attempts_remaining"] = max(0, cfg.effective_max_attempts - telemetry.attempts_used(n))
            return response

    if cfg.real_world_tools_enabled:

        @mcp.tool()
        async def verify_local_maven_patch(
            repo_path: str,
            patch_diff: str,
            dependency: str,
            new_version: str,
            test_command: str = "mvn test -B",
            ctx: Context | None = None,
        ) -> dict[str, Any]:
            """Verify a candidate patch against a local real-world Maven repo in an isolated temporary copy."""
            norm_patch = extract_patch(patch_diff) or normalize_unified_diff(patch_diff)
            logger.info("Running local Maven verification (%s) in isolated temp copy", test_command)
            await _report_progress(ctx, 0, 100)
            res = await asyncio.to_thread(
                harness.evaluate_local_maven_patch,
                repo_path=repo_path,
                patch_text=norm_patch,
                dependency=dependency,
                new_version=new_version,
                test_command=test_command,
                timeout_seconds=cfg.docker_timeout,
            )
            await _report_progress(ctx, 100, 100)
            return res

    # =========================================================================
    # 6. Research & Dataset Exploration Tools (ONLY in RESEARCH_EXPLORE mode)
    # =========================================================================

    if cfg.explore_tools_enabled:

        @mcp.tool()
        def list_cases(
            category: str | None = None,
            mechanism: str | None = None,
            reference_group: str | None = None,
            project: str | None = None,
        ) -> dict[str, Any]:
            """List/filter the 56 frozen BEHAVIORAL cases in SemFix (RESEARCH_EXPLORE mode only)."""
            rows = kb.list_cases(
                category=category,
                mechanism=mechanism,
                reference_group=reference_group,
                project=project,
            )
            return {"count": len(rows), "cases": rows}

        @mcp.tool()
        def inspect_case_audit(case_number: int) -> dict[str, Any]:
            """Inspect full frozen RQ1 classification, fix mining metadata, and KB entry for a case (RESEARCH_EXPLORE only)."""
            entry = kb.get_entry(case_number)
            h_file = cfg.root / "harness" / "runs" / "frozen_fixes_v2" / f"case{case_number}.json"
            harness_v2 = json.loads(h_file.read_text(encoding="utf-8")) if h_file.exists() else None
            return {
                "kb_entry": entry,
                "frozen_fix_harness_v2": {
                    "verdict": harness_v2.get("verdict"),
                    "flaky": harness_v2.get("flaky"),
                    "checks": harness_v2.get("checks"),
                    "build": harness_v2.get("build"),
                    "resolved_versions": harness_v2.get("resolved_versions"),
                }
                if harness_v2
                else None,
            }

    # =========================================================================
    # 7. MCP Resources & Prompts
    # =========================================================================

    @mcp.resource("semfix://kb/manifest")
    def resource_kb_manifest() -> str:
        """Frozen SemFix KB manifest and SHA-256 integrity status."""
        return json.dumps(kb.status(), indent=2)

    if cfg.explore_tools_enabled:

        @mcp.resource("semfix://kb/entry/{kb_id}")
        def resource_kb_entry(kb_id: str) -> str:
            """Full frozen KB entry by kb_id (e.g. BUMP-BEH-013) or case_number."""
            return json.dumps(kb.get_entry(kb_id), indent=2)

    @mcp.prompt()
    def semfix_repair_workflow(case_number: int | None = None) -> str:
        """Standard agentic workflow prompt for repairing a Java behavioral dependency breakage using SemFix MCP tools."""
        target = f"case {case_number}" if case_number is not None else "the target dependency breakage"
        steps = [
            f"Repair {target} using the available SemFix MCP tools.",
            "",
            REPAIR_SYSTEM_RULES,
            "",
            "Workflow:",
            "1. Call `get_breakage_context` (or `parse_build_log` for external repos) to inspect the dependency update, failing tests, exceptions, and error lines.",
        ]
        if cfg.rag_enabled:
            steps.append(
                "2. Call `search_kb` to retrieve validated repairs for similar behavioral breakages (note: if the relevance gate returns 0 hits, diagnose from first principles)."
            )
        if cfg.repo_tools_enabled:
            steps.append(
                "3. Use `repo_list_files`, `repo_search`, and `repo_read_file` to inspect relevant POMs, failing tests, config files, and source classes before drafting a patch."
            )
        steps.append(
            "4. Call `check_patch_applies` first to verify your unified diff applies cleanly, then call `evaluate_patch` (or `verify_local_maven_patch`) to validate against the 5-check oracle."
        )
        steps.append(
            "5. If `NOT_REPAIRED`, inspect `failed_checks`, `regressions`, and `error_excerpt` and iterate until `REPAIRED` or the attempt budget ends."
        )
        return "\n".join(steps)

    return mcp


def main() -> None:
    cfg = ServerConfig.from_env()
    logger.info(
        "Starting semfix-mcp (mode=%s, condition=%s, target=%s, transport=%s, root=%s)",
        cfg.mode,
        cfg.condition,
        cfg.target_case,
        cfg.transport,
        cfg.root,
    )
    server = create_server(cfg)
    if cfg.transport == "streamable-http":
        server.run(transport="streamable-http")
    else:
        server.run(transport="stdio")


if __name__ == "__main__":
    main()
