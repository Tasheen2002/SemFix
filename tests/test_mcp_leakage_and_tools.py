"""Comprehensive tests for semfix_core and semfix_mcp: condition gating, R1-R7 anti-leakage, harness v2.3, and real stdio MCP."""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from semfix_core.harness_service import HarnessService, vkey
from semfix_core.kb_service import KBService
from semfix_core.patch_utils import check_patch_applies_via_reader, extract_patch, normalize_unified_diff
from semfix_mcp.config import ServerConfig
from semfix_mcp.server import create_server

ROOT = Path(__file__).resolve().parent.parent


def _parse_tool_json(result) -> dict:
    """Extract JSON payload from an MCP CallToolResult (mcp 1.x & 2.x compatible)."""
    is_err = getattr(result, "is_error", getattr(result, "isError", False))
    assert not is_err, f"MCP tool call returned error: {result}"
    structured = getattr(result, "structured_content", getattr(result, "structuredContent", None))
    if structured:
        return structured
    texts = [c.text for c in result.content if hasattr(c, "text")]
    return json.loads("".join(texts))


# =============================================================================
# 1. Condition Tool Gating (A / B / C / D / REAL_WORLD / RESEARCH_EXPLORE)
# =============================================================================


@pytest.mark.parametrize(
    ("mode", "condition", "expected_present", "expected_absent"),
    [
        (
            "BENCHMARK_EVAL",
            "A",
            {"kb_status", "get_breakage_context", "check_patch_applies", "evaluate_patch"},
            {"search_kb", "repo_list_files", "repo_read_file", "repo_search", "list_cases", "inspect_case_audit", "parse_build_log"},
        ),
        (
            "BENCHMARK_EVAL",
            "B",
            {"kb_status", "get_breakage_context", "search_kb", "check_patch_applies", "evaluate_patch"},
            {"repo_list_files", "repo_read_file", "repo_search", "list_cases", "inspect_case_audit", "parse_build_log"},
        ),
        (
            "BENCHMARK_EVAL",
            "C",
            {"kb_status", "get_breakage_context", "repo_list_files", "repo_read_file", "repo_search", "check_patch_applies", "evaluate_patch"},
            {"search_kb", "list_cases", "inspect_case_audit", "parse_build_log"},
        ),
        (
            "BENCHMARK_EVAL",
            "D",
            {"kb_status", "get_breakage_context", "search_kb", "repo_list_files", "repo_read_file", "repo_search", "check_patch_applies", "evaluate_patch"},
            {"list_cases", "inspect_case_audit", "parse_build_log"},
        ),
        (
            "REAL_WORLD",
            "D",
            {"kb_status", "parse_build_log", "search_kb", "repo_list_files", "repo_read_file", "repo_search", "check_patch_applies", "verify_local_maven_patch"},
            {"get_breakage_context", "evaluate_patch", "list_cases", "inspect_case_audit"},
        ),
        (
            "RESEARCH_EXPLORE",
            "D",
            {"kb_status", "get_breakage_context", "parse_build_log", "search_kb", "repo_list_files", "repo_read_file", "repo_search", "check_patch_applies", "evaluate_patch", "verify_local_maven_patch", "list_cases", "inspect_case_audit"},
            set(),
        ),
    ],
)
def test_mode_and_condition_tool_gating(mode, condition, expected_present, expected_absent):
    cfg = ServerConfig(
        root=ROOT,
        mode=mode,
        condition=condition,
        target_case=13 if mode == "BENCHMARK_EVAL" else None,
        enable_dense=False,
    )
    server = create_server(cfg)
    tools = asyncio.run(server.list_tools())
    names = {t.name for t in tools}
    assert expected_present.issubset(names), f"Missing tools for {mode}/{condition}: {expected_present - names}"
    assert names.isdisjoint(expected_absent), f"Forbidden tools exposed for {mode}/{condition}: {names & expected_absent}"


def test_benchmark_eval_enforces_target_case_and_leakage_even_against_bypass_attempts():
    """Even if an agent passes level='NONE', another case_number, or custom symptoms, BENCHMARK_EVAL locks R1-R7."""
    cfg = ServerConfig(
        root=ROOT,
        mode="BENCHMARK_EVAL",
        condition="D",
        target_case=1,  # retest/recheck slf4j-api (L2 excludes 1, 31, 38, 76, 90, 145, 151)
        leakage_level="L2",
        include_researcher_written=False,
        scorer="hybrid",
        use_gate=False,
        enable_dense=False,
    )
    server = create_server(cfg)
    kb = KBService(root=ROOT, enable_dense=False)
    forbidden_l2 = kb.excluded_case_numbers(1, "L2")

    # 1. Attempting to pass level='NONE' and include_researcher_written=True must be ignored
    res = _parse_tool_json(
        asyncio.run(
            server.call_tool(
                "search_kb",
                {"level": "NONE", "include_researcher_written": True, "k": 5},
            )
        )
    )
    assert res["level"] == "L2"
    assert res["include_researcher_written"] is False
    for hit in res["hits"]:
        assert hit["case_number"] not in forbidden_l2
        assert hit["is_reference_answer"] is True

    # 2. Attempting to bypass via custom symptoms matching Case 1's exact error must STILL exclude L2 group
    res_sym = _parse_tool_json(
        asyncio.run(
            server.call_tool(
                "search_kb",
                {
                    "dependency": "org.slf4j:slf4j-api",
                    "old_version": "1.7.36",
                    "new_version": "2.0.3",
                    "error_lines": ["NOPLogger cannot be cast to class ch.qos.logback.classic.Logger"],
                    "level": "NONE",
                    "include_researcher_written": True,
                    "k": 5,
                },
            )
        )
    )
    assert res_sym["level"] == "L2"
    for hit in res_sym["hits"]:
        assert hit["case_number"] not in forbidden_l2
        assert hit["is_reference_answer"] is True

    # 3. Attempting to access another case_number must fail
    with pytest.raises(Exception):
        res_bad = asyncio.run(server.call_tool("get_breakage_context", {"case_number": 2}))
        if getattr(res_bad, "is_error", getattr(res_bad, "isError", False)):
            raise RuntimeError("Tool returned is_error=True as expected")


# =============================================================================
# 2. Patch Utilities & Fast Pre-Flight Apply Check
# =============================================================================


def test_patch_hunk_recount_and_fast_apply():
    # Deliberately wrong hunk line counts (@@ -1,99 +1,99 @@) + missing a/b prefixes
    llm_reply = """Here is the fix:
```diff
--- pom.xml
+++ pom.xml
@@ -1,99 +1,99 @@
 <project>
-  <logback.version>1.2.11</logback.version>
+  <logback.version>1.3.5</logback.version>
 </project>
```
"""
    extracted = extract_patch(llm_reply)
    assert extracted is not None
    assert "--- a/pom.xml" in extracted
    assert "@@ -1,3 +1,3 @@" in extracted

    files = {"pom.xml": "<project>\n  <logback.version>1.2.11</logback.version>\n</project>\n"}
    check = check_patch_applies_via_reader(extracted, lambda p: files.get(p))
    assert check["applies"] is True
    assert check["stats"]["pom_files_changed"] == ["pom.xml"]


# =============================================================================
# 3. Harness v2.3 Version Comparison & Log Judging (Zero Docker Needed)
# =============================================================================


def test_vkey_prerelease_ordering():
    assert vkey("2.0.0-alpha1") < vkey("2.0.0")
    assert vkey("2.0.0-SNAPSHOT") < vkey("2.0.0")
    assert vkey("2.0.0-beta2") < vkey("2.0.0-rc1") < vkey("2.0.0")
    assert vkey("2.0.0") == vkey("2.0.0.Final")
    assert vkey("2.0.4") > vkey("1.7.36")
    assert vkey("2.2.220") > vkey("2.1.214")


def test_harness_judge_log_matches_frozen_v2_logs():
    harness = HarnessService(root=ROOT)
    for case_num in (2, 13, 28, 181):
        log_path = ROOT / "harness" / "runs" / "frozen_fixes_v2" / f"case{case_num}.log"
        ev = harness.judge_log(case_num, log_path)
        assert harness.verdict_of(ev) == "REPAIRED", f"case {case_num} failed: {ev['checks']}"
        assert ev["ref"] == 1.0


# =============================================================================
# 4. Real End-to-End MCP Stdio Subprocess Verification (Dense + RRF + Gate)
# =============================================================================


def test_real_stdio_mcp_end_to_end():
    """Spawns the actual semfix-mcp server over stdio, verifies zero stdout pollution, and tests live RRF + gate."""

    async def _run():
        env = dict(os.environ)
        env.update(
            {
                "SEMFIX_ROOT": str(ROOT),
                "SEMFIX_MODE": "RESEARCH_EXPLORE",
                "SEMFIX_SCORER": "rrf",
                "SEMFIX_USE_GATE": "true",
                "SEMFIX_ENABLE_DENSE": "true",
                "HF_HUB_DISABLE_PROGRESS_BARS": "1",
                "TOKENIZERS_PARALLELISM": "false",
            }
        )
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "semfix_mcp.server"],
            env=env,
        )
        async with stdio_client(params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                init = await session.initialize()
                info = getattr(init, "server_info", getattr(init, "serverInfo", None))
                assert info is not None and info.name == "semfix"

                # 1. Verify tools & resources
                tools = await session.list_tools()
                tool_names = {t.name for t in tools.tools}
                assert {"kb_status", "search_kb", "get_breakage_context", "evaluate_patch", "repo_read_file"}.issubset(
                    tool_names
                )
                prompts = await session.list_prompts()
                assert any(p.name == "semfix_repair_workflow" for p in prompts.prompts)

                # 2. Verify kb_status & frozen SHA-256
                st = _parse_tool_json(await session.call_tool("kb_status", {}))
                assert st["entries"] == 56
                assert st["fingerprint_verified"] is True

                # 3. Verify get_breakage_context returns log symptoms (without ground-truth labels)
                ctx = _parse_tool_json(
                    await session.call_tool("get_breakage_context", {"case_number": 13, "include_code_context": False})
                )
                assert ctx["case_number"] == 13
                assert ctx["breakage"]["dependency"] == "commons-io:commons-io"
                assert "behavior" not in ctx
                assert "fix" not in ctx

                # 4. Verify live RRF + relevance gate retrieval: Case 1 (SLF4J) gets same-mechanism cross-project fix
                hit_res = _parse_tool_json(
                    await session.call_tool("search_kb", {"case_number": 1, "level": "L2", "k": 3})
                )
                assert hit_res["hit_count"] >= 1
                assert hit_res["hits"][0]["mechanism"] == "SLF4J2_IGNORES_LEGACY_BINDING"
                assert hit_res["hits"][0]["project"] != "retest/recheck"
                assert "diff --git" in hit_res["hits"][0]["patch"]

                # 5. Verify relevance gate rejects unrelated real-world negative query
                neg_res = _parse_tool_json(
                    await session.call_tool(
                        "search_kb",
                        {
                            "dependency": "com.google.guava:guava",
                            "old_version": "30.1-jre",
                            "new_version": "31.1-jre",
                            "error_lines": ["AssertionFailedError: expected <[alpha, beta]> but was <[beta, alpha]>"],
                            "exception_types": ["org.opentest4j.AssertionFailedError"],
                        },
                    )
                )
                assert neg_res["gated_out"] is True
                assert neg_res["hit_count"] == 0

                # 6. Verify resource read
                res_read = await session.read_resource("semfix://kb/manifest")
                manifest = json.loads(res_read.contents[0].text)
                assert manifest["kb_version"] == "kb-v1.0"

    asyncio.run(_run())
