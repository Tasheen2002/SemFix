# Case 31 MCP rehearsal on Windows

This procedure demonstrates one BUMP case using SemFix MCP. It locks Case 31 to Condition D and L2, and saves the session under a separate demo label.

## Setup

1. Open PowerShell 7 in the checkout containing `semfix_mcp/`. Start Docker Desktop and sign in to Claude Code.
2. If the checkout lacks a Python environment, run `python -m venv .venv` and `& .\.venv\Scripts\python.exe -m pip install -e .`.
3. Put the `retest/recheck` project clone under `fix_mining/repos/retest_recheck` and verify that it has the BUMP revision below. Obtain a copy of the project's saved fixture if the revision is absent.
4. Have the `all-MiniLM-L6-v2` encoder cached for offline retrieval and pull the original Case 31 BUMP image.

```powershell
git -C fix_mining/repos/retest_recheck cat-file -t 28745a38581cf7de6f4bf931f59b39925fe7c4ec
docker pull ghcr.io/chains-project/breaking-updates:28745a38581cf7de6f4bf931f59b39925fe7c4ec-breaking
```

## Run the demo

```powershell
$root = (Get-Location).Path
$python = (Resolve-Path -LiteralPath '.venv/Scripts/python.exe').Path
$label = 'mcp_demo_case31_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$configPath = Join-Path ([System.IO.Path]::GetTempPath()) "$label.json"
$transcriptPath = Join-Path ([System.IO.Path]::GetTempPath()) "$label.jsonl"
$config = @{ mcpServers = @{ semfix = @{
  type = 'stdio'
  command = $python
  args = @('-m', 'semfix_mcp.server')
  env = @{
    SEMFIX_ROOT = $root
    SEMFIX_MODE = 'BENCHMARK_EVAL'
    SEMFIX_TARGET_CASE = '31'
    SEMFIX_CONDITION = 'D'
    SEMFIX_LEAKAGE_LEVEL = 'L2'
    SEMFIX_MAX_ATTEMPTS = '5'
    SEMFIX_RUN_LABEL = $label
    HF_HUB_OFFLINE = '1'
    TRANSFORMERS_OFFLINE = '1'
    HF_HUB_DISABLE_PROGRESS_BARS = '1'
    TOKENIZERS_PARALLELISM = 'false'
    PYTHONUTF8 = '1'
  }
} } }
$config | ConvertTo-Json -Depth 10 | Set-Content -Encoding utf8NoBOM -LiteralPath $configPath

$prompt = 'Use SemFix MCP to repair Case 31. Get failure context, search the KB, inspect relevant files, propose a patch, and run the checker. Report the retrieved cases and the actual checker verdict.'
claude -p $prompt --restricted --strict-mcp-config --mcp-config $configPath `
  --tools '' --permission-mode dontAsk --allowedTools 'mcp__semfix__*' `
  --disallowedTools 'mcp__claude_ai_*' 'mcp__claude_artifacts__*' 'mcp__claude-artifacts__*' `
  --model claude-haiku-5-5 --effort high --output-format stream-json --verbose |
  Set-Content -Encoding utf8NoBOM -LiteralPath $transcriptPath
```

Check the transcript's initialization record for the model and available tools. Verify that each tool call came from `mcp__semfix__`. Open `pipeline/runs/<label>/case31.json` for retrieval, patch attempts, and the checker verdict. The attempt points to the Docker/Maven log.

## Verified rehearsal

The 24 December 2026 session used Claude Haiku 5.5 and exposed only SemFix tools. It retrieved cases 184, 2, and 144. The patch updated Logback to `1.3.4` in `pom.xml`. All five checker checks passed on the first submitted patch. See the [session summary](../evidence/mcp_case31/session_summary.json) for the saved verdict and log. Retrieved examples and generated patches can vary between sessions.
