# SemFix Agent MCP Server (`semfix-mcp`)

Exposes the frozen SemFix behavioral breakage Knowledge Base (`kb-v1.0`, RRF dense+BM25 + relevance gate), read-only repository inspection (`READ_FILE`, `repo_search`, `repo_list_files`), and the 5-check Docker/Maven verification harness as an MCP server for AI agents (Antigravity, Claude Code, Cursor, or Phase 8 experiment runners).

## Operating Modes (`SEMFIX_MODE`)

| Mode | Purpose | Server-Enforced Guards |
|---|---|---|
| `RESEARCH_EXPLORE` *(default)* | Interactive testing, dataset exploration, KB search, and real-world/BUMP repair | All tools available; KB SHA-256 verified on startup |
| `REAL_WORLD` | Repairing external Java Maven projects | Full KB search (`DEFAULT_GATE`), arbitrary log parsing, local repo tools & isolated `mvn test` verification |
| `BENCHMARK_EVAL` | Strict RQ2–RQ4 2×2 experiments (Conditions `A`, `B`, `C`, `D`) | Hard-locks `SEMFIX_TARGET_CASE`, `SEMFIX_CONDITION`, `SEMFIX_LEAKAGE_LEVEL` (`L1`/`L2`/`L3`), `SEMFIX_INCLUDE_RW`, and `SEMFIX_MAX_ATTEMPTS` server-side; disables KB in `A`/`C` and repo tools in `A`/`B` |

## Quick Start

```bash
# Run existing R1–R7 leakage gate + MCP tests
.venv/bin/python -m pytest tests/ -v

# Start stdio server manually
SEMFIX_ROOT="$PWD" SEMFIX_MODE=RESEARCH_EXPLORE .venv/bin/python -m semfix_mcp.server
```

## Example `mcp_config.json`

```json
{
  "mcpServers": {
    "semfix": {
      "command": "/Users/ovindupathirana/Desktop/University research/SemFix/.venv/bin/python",
      "args": ["-m", "semfix_mcp.server"],
      "env": {
        "SEMFIX_ROOT": "/Users/ovindupathirana/Desktop/University research/SemFix",
        "SEMFIX_MODE": "RESEARCH_EXPLORE",
        "HF_HUB_DISABLE_PROGRESS_BARS": "1",
        "HF_HUB_DISABLE_XET": "1",
        "TOKENIZERS_PARALLELISM": "false"
      }
    }
  }
}
```
