# Automated repair pipeline (RAG + LLM + harness)

**Status (2026-11-23):** built and tested end to end **without an LLM**:
- the dry run builds the prompts;
- the oracle and retry tests run the full loop.

**Pending:** the researcher's decisions on the LLM model, the use of researcher-written fixes in retrieval, and the experiment definitions (A/B/C). No LLM has been called and nothing has been spent.

```
BREAKING build log ─► breakage reader ─► retrieval (kb/, leakage-safe) ─► prompt builder ─► LLM ─► patch
        ▲                                                                                        │
        └────────────── feedback (what failed, why) ◄── harness (5 checks, Docker) ◄──────────────┘
```

## Parts

| File | Role |
|---|---|
| `scripts/context.py` | **Breakage reader:** symptoms from the raw BREAKING log (failing tests, exceptions, error lines, project stack frames, SLF4J console). **Code context** (in priority order, within a budget of 60,000 characters): the POM(s) declaring the dependency (large POMs windowed around the dependency, the libraries in the error and the libraries the failing tests import), the failing tests, resource files that contain an identifier from the error or that the failing tests name, and the stack-trace classes. |
| `scripts/prompt.py` | Fixed system prompt (cacheable) with the rules: keep the update, don't weaken tests, output one unified diff. The user prompt holds the update, failure, retrieved examples (each labelled with its author), files and retry feedback. When a patch did not apply, the feedback shows only git's error. |
| `scripts/llm_claude.py` | Claude through the official `anthropic` SDK. Default `claude-opus-5-5`, effort `high`, adaptive thinking. The repair pipeline disables server-side model fallback and records the actually served model. It loads the API credential from the environment or the git-ignored `.env`. |
| `scripts/llm_manual.py` | **No-key providers.** `ManualProvider` writes prompts to files and reads pasted answers (any chat LLM). `OracleProvider` and `OracleRetryProvider` are **pipeline tests only**: they return the frozen fix, with a broken first attempt in the retry variant. |
| `scripts/repair.py` | The loop: breakage → context → retrieval (`--condition rag|no_rag`, `--level L1|L2|L3`, `--k`, `--no-researcher-written`) → up to `--attempts` × (prompt → LLM → patch → `harness/scripts/evaluate_patch.py`) → `runs/<label>/case<N>.json`. Stops early on REPAIRED, and on INCONCLUSIVE (infrastructure). |
| `scripts/check_context_coverage.py` | Can the LLM see what the validated fix changes? Checks every edited file and removed line against the prompt. |

## Results so far (no LLM)

| Test | Result |
|---|---|
| Dry run, RAG, L2, all 56 | Prompts of 14k–75k characters, median about 37k (about 10.6k tokens). Builds in under 1 minute |
| Context coverage | **55/56 COVERED**: every file and line the validated fix changes is in the prompt. Case 171 is PARTIAL (a 15-file framework migration) |
| Oracle end to end (Cases 13, 28) | Both REPAIRED in 1 attempt: patch extracted from an LLM-style reply, the harness ran all 5 checks |
| Retry with feedback (Case 13) | Attempt 1 (broken patch) was rejected with `corrupt patch`; the feedback appeared in prompt 2; attempt 2 was REPAIRED |

**Bugs found by the dry run and fixed before any LLM use:**
- example explanations did not match the shown patch (derived fixes);
- large POMs crowded out the tests;
- 18 cases were missing the file their fix edits (config YAML, expected-output resources, test-logger POM lines);
- a stray control character from an edit script broke the package-name rule.

## Gemini provider (added 2026-12-01; model not chosen yet)

`scripts/llm_gemini.py`, official `google-genai` SDK. **There is no default model:** every run must pass `--model <exact id>`, because the experiment model has not been chosen.
- **Key:** `GOOGLE_API_KEY=...` in the git-ignored `.env` at the repository root. It is read at run time, never printed and never recorded.
- **Planned model (2026-12-15):** `gemini-4-hydrogen`, `--thinking high`; see `docs/decisions.md`.
- **Output limit:** 65,536 tokens. In Gemini 4 this limit covers thinking and answer together, so the earlier 16,000 could cut patches off.
- **Settings:** temperature 0, but Gemini 4 models ignore this value. Optional `--thinking minimal|low|medium|high|xhigh` or a token budget; keep one value for a whole study.
- **Recorded per call:** model requested and served, thinking setting, input/output/thinking/cached tokens.
- **Rate limits:** HTTP 429/5xx are retried with backoff (5 tries).
- **Errors:** if a call still fails (for example the daily quota is used up), the case is saved as `LLM_ERROR`, the run stops cleanly, and the same command resumes later (LLM_ERROR cases are retried).
- **Tests:** `tests/test_llm_gemini.py` (12 tests, fake client, no key).

```
python -I pipeline/scripts/llm_gemini.py <root> --list                       # models your key can use (free)
python -I pipeline/scripts/llm_gemini.py <root> --ping --model <id>          # one tiny request
python -I pipeline/scripts/repair.py <root> --cases 13 --preset D --provider gemini --model <id> --label golden1
```

## Agentic tool, presets and strict guards (added 2026-11-26, no LLM needed to test)

| Option | What it does |
|---|---|
| `--preset A|B|C|D` | Handbook 2x2 design: **A** single, no RAG · **B** single + RAG · **C** up to 5 attempts with READ_FILE, no RAG · **D** the same with RAG. Sets `--condition`, `--attempts`, `--agentic` |
| `--agentic` | Enables the **READ_FILE** tool. The model answers `READ_FILE: <path>` lines instead of a patch. **A request uses one attempt** and the checker is not run for it. At most 3 files per request, 20,000 characters per file, 40,000 per case; read-only, only files that exist at the breaking commit; `..`, absolute paths, backslashes and drive letters are refused; binary files are refused. The tool text is added to the system prompt only in agentic mode (still fixed, so it stays cacheable); the attempts left are shown in the user prompt |
| `--strict-guards` | **Variant, off by default.** Blocks patches that edit `pom.xml`/build files or `src/test/` (the handbook's guards) before the checker runs; a blocked patch costs the attempt. The default allows those edits and judges the result with the five harness checks, because many real fixes need them |

Every attempt now records `edits_tests` and `edits_build` (so the blind audit can look at each of them), and every case record stores the preset, `agentic`, `max_attempts`, `strict_guards` and `file_requests_used`.

Code: `scripts/tools.py`. Tests: `tests/test_pipeline_tools.py` (22 tests, no Docker or LLM). Pipeline tests with Docker: `--provider oracle_read` (asks for a file, then returns the frozen fix) and `--strict-guards` with `--provider oracle`; see `runs/pipeline_test_read_file` (Case 13: FILE_REQUEST then REPAIRED, 2 attempts) and `runs/pipeline_test_strict_guards` (Case 2: GUARD_BLOCKED, the fix edits a POM).

## Usage

```
# prompts only (free): inspect pipeline/runs/<label>/prompts/
python -I pipeline/scripts/repair.py <root> --cases all --condition rag --provider manual --label myrun --dry-run
python -I pipeline/scripts/check_context_coverage.py <root> --label myrun

# by hand with any chat LLM: run once (writes prompts), paste answers into runs/<label>/responses/, run again
python -I pipeline/scripts/repair.py <root> --cases 13 --provider manual --label manual1

# Claude API (after the model is chosen; needs ANTHROPIC_API_KEY or `ant auth login`)
python -I pipeline/scripts/repair.py <root> --cases all --condition rag --provider claude --model <id> --label expB
```

Every run records the retrieved cases, the prompt size, the model requested and served, the token usage, each patch and each harness verdict.
