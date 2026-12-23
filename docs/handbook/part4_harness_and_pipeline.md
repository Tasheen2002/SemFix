# SemFix Research Handbook, Part 4: The Repair Harness and the Repair Pipeline

> Continues [Part 3](part3_knowledge_base_and_retrieval.md). Covers handbook Phases 6 and 7 as built here, and says clearly what is **not built yet**. Numbers come from `harness/README.md` and `pipeline/README.md`; the one example output is marked illustrative. **No LLM has been called and nothing has been spent.**
>
> **Reading cues.** **Bold** = takeaway. `> 🔶` = decision or warning.

---

## 1. At a glance

| Item | State | Where |
|---|---|---|
| Harness (the checker) v2.2 | Built, validated: self-test 4/4, **56/56 frozen fixes REPAIRED** | `harness/` |
| Pipeline (context, prompt, loop, providers) | Built; tested end to end **without an LLM** | `pipeline/` |
| Claude provider | Written; **never called** (needs your model choice, key and spending cap) | `pipeline/scripts/llm_claude.py` |
| Agentic tool (READ_FILE), strict-guard switch, A–D presets | **Built 2026-11-26**, 22 unit tests plus two Docker pipeline tests; **no LLM used** | `pipeline/scripts/tools.py`, `tests/test_pipeline_tools.py` |
| Trials (n per case), REF per attempt, token and cost totals, aggregation | **Not built** | n/a |

**Takeaway:** the checker is the part that makes the whole experiment trustworthy, so it was built and attacked before any LLM was attached.

---

## 2. The harness (the checker)

### 2.1 Basic idea

For every patch, **a fresh, throwaway container of the case's own breaking image applies the patch and runs the original test command; five checks decide the verdict.** The same strict judge is used for every case, condition and model, so differences between conditions come from the method, not the judge.

### 2.2 Prerequisites

Docker running; frozen fixes (Part 2); the PRE baselines `harness/baselines/pre_tests.json` (3,304 test classes that pass before the update); network access to Maven Central (new dependency versions are downloaded during a run).

### 2.3 The five checks, with the reason for each

| Check | Requirement | The cheat it stops |
|---|---|---|
| APPLIES | `git apply --check`, then `git apply` | Malformed patches |
| BUILD | BUILD SUCCESS and `MAVEN_EXIT=0` | Broken builds |
| TARGET_FIXED | Every originally failing test class ran and passed | Patches that do not fix the breakage |
| NO_REGRESSION | Every class that passed in **PRE** runs and passes. **A missing class fails** | **Deleting or skipping tests** |
| UPDATE_KEPT | `dependency:tree` shows the updated dependency at the new version or higher | **Reverting the update** |

**Verdicts:** `REPAIRED`, `NOT_REPAIRED`, or `INCONCLUSIVE` (infrastructure: network unreachable, or the dependency tree unavailable twice; never held against the patch).

> 🔶 **Why checks, not edit blocking (a deliberate departure from the handbook).** The handbook blocks any patch that edits `pom.xml` or `src/test/`. We cannot do that: many real developer fixes **edit a POM** (companion upgrades such as logback 1.2 to 1.3: 6 cases, plus the framework migrations) or **adapt a test** (20, 158, 181). Blocking those edits would make those cases unfixable by design. Instead, UPDATE_KEPT catches "repair by reverting the update" and NO_REGRESSION catches "repair by deleting tests". A strict handbook-style guard is kept as an **optional switch to build** (Phase 6 below) and can be reported as a variant.

### 2.4 Robustness rules (each added after a real incident)

| Version | Rule | Incident that caused it |
|---|---|---|
| v2 | `dependency:tree` runs as `test-compile dependency:tree`, retried once with the pinned plugin 3.6.1 | Multi-module builds could not see sibling modules; a plugin download failed (Case 78) |
| v2 | One fresh re-run for test-only failures; a pass on the second run is recorded as `flaky` | A timing test measured 0 ms (Case 148) |
| v2.1 | Network errors in Maven's or Docker's own lines give INCONCLUSIVE. A version that does not exist (`Could not find artifact`) stays the patch's fault. Network errors printed *by tests* are ignored | An internet outage on 22 Nov (22:05 to 22:12) turned 23 good fixes into "failures" |
| v2.2 | The re-run is also allowed when a random failure stopped the build early (later modules did not run), never after a compile error | A random property test failed once (Case 89) |

> 🔶 **Lesson:** a checker's rules should come from observed failures, and each fix should be recorded with its cause. The outage runs and the superseded Case 89 run are kept in `harness/runs/frozen_fixes_v2/` so nothing is hidden.

### 2.5 How the checker itself was validated

**Self-test (`harness/scripts/run_selftest.sh`): 4/4 pass.** It feeds the checker patches whose correct verdict we know:

| Patch | Expected | Caught by |
|---|---|---|
| Reference fix (Case 2) | REPAIRED | n/a |
| No-op | NOT_REPAIRED | TARGET_FIXED |
| Revert slf4j 2.0.4 to 1.7.36 | NOT_REPAIRED | **Only UPDATE_KEPT** (build and every test passed) |
| Delete the failing test (Case 13) | NOT_REPAIRED | TARGET_FIXED and NO_REGRESSION (the build passed with 320 tests) |

**All 56 frozen fixes: 56/56 REPAIRED** (21 developer, 7 derived, 28 researcher-written; Case 148 flaky, passed on attempt 2). This shows **no validated fix breaks a test that passed before the update**. `reevaluate_logs.py` re-judged every saved log under the v2.2 rules without Docker: 56 REPAIRED, 0 changed.

### 2.6 How to run it

```powershell
# One case, one patch (prints the verdict and writes a JSON and a log):
.\.venv\Scripts\python.exe -I harness\scripts\evaluate_patch.py --help      # shows the exact arguments

# The adversarial self-test (Git Bash):
bash harness/scripts/run_selftest.sh

# Many cases, resumable; re-runs INCONCLUSIVE cases once; writes summary.json and summary.csv:
.\.venv\Scripts\python.exe -I harness\scripts\run_batch.py --help
```

**Illustrative output (not a result):**

```
case 13  patch: delete-failing-test
  APPLIES        PASS
  BUILD          PASS
  TARGET_FIXED   FAIL   (target test class did not run)
  NO_REGRESSION  FAIL   (classes missing from the run)
  UPDATE_KEPT    PASS
VERDICT: NOT_REPAIRED
```

- **Healthy:** the self-test's four verdicts match `selftest/expected.json`.
- **INCONCLUSIVE:** look at the log for a network or Docker error; re-run the case. **Do not count it as a failure and do not count it as a success.**
- **Case 15's image is ARM-only** (the other 55 are amd64), so it runs under emulation: slower and timing tests can be flakier.

### 2.7 Known limitations (report these)

- **The baseline is at class level**, because Surefire names test methods only when they fail.
- **btrplace (Cases 163, 168)** is built with `-pl json -am`; the full build takes hours.
- **Cases 14, 114, 163, 168** have no recorded failing class names, so TARGET_FIXED uses the whole run.
- **New dependency versions are downloaded** during a run, so an outage can cause INCONCLUSIVE and results depend on Maven Central staying consistent.
- **This checker was written and validated by an AI** (Claude), not independently reviewed.

---

## 3. The repair pipeline

### 3.1 Basic idea

```
BREAKING build log -> read symptoms -> retrieve examples (kb, leakage-safe) -> build prompt -> LLM -> patch
        ^                                                                                         |
        +------------- feedback (what failed and why) <- harness (5 checks, Docker) <-------------+
```

**The LLM only writes text. Everything that decides success (applying, building, testing) is the deterministic harness.** That separation lets us swap models without touching the workflow.

### 3.2 The parts

| File | Role | Reason |
|---|---|---|
| `scripts/context.py` | Reads symptoms from the raw breaking log; picks the code context within a 60,000-character budget: the POM(s) declaring the dependency (windowed if large), failing tests, resource files, classes from the stack | A prompt the LLM cannot see the problem in cannot succeed |
| `scripts/prompt.py` | Fixed system prompt (cacheable) with the rules; user prompt with the update, failure, retrieved examples (each labelled with its author), files and retry feedback | Constant rules cost less with caching and are identical across conditions |
| `scripts/llm_claude.py` | Claude through the official `anthropic` SDK; effort `high`, adaptive thinking; the model that served each answer is recorded; the key comes from the environment and is never stored | Reproducibility and key safety |
| `scripts/llm_manual.py` | **No-key providers:** `ManualProvider` (paste answers from any chat LLM), plus `OracleProvider` and `OracleRetryProvider`, which are **pipeline tests only** | Lets us test the loop for free |
| `scripts/repair.py` | The loop: breakage, context, retrieval (`--condition rag/no_rag`, `--level`, `--k`, `--scorer`), up to `--attempts` of prompt, LLM, patch, harness; stops early on REPAIRED | One place that records every run |
| `scripts/check_context_coverage.py` | Does the prompt contain every file and line the validated fix changes? | Catches "the LLM could not possibly succeed" before spending money |

> 🔶 **The oracle providers return the known fix. They test the plumbing and must never be reported as results.**

> 🔶 **Model default:** the code still defaults to `claude-opus-5-5`. Pass `--model` explicitly. Our recommendation (pending your decision) is Sonnet 5.5 as the main model and Haiku 5.5 as a check. `[Verify]` model names and prices before the run.

### 3.3 What was tested without an LLM (from `pipeline/README.md`)

| Test | Result |
|---|---|
| Dry run, RAG, L2, all 56 cases | Prompts of 14k to 75k characters, median about 37k (about 10.6k tokens); builds in under a minute |
| Context coverage | **55/56 covered**: every file and line the validated fix changes is in the prompt. **Case 171 is partial** (a 15-file framework migration) |
| Oracle end to end (Cases 13, 28) | Both REPAIRED in 1 attempt: patch extracted from an LLM-style reply; the harness ran all five checks |
| Retry with feedback (Case 13) | Broken first patch rejected with `corrupt patch`; the feedback appeared in prompt 2; attempt 2 REPAIRED |

**Bugs the dry run found and we fixed before any LLM use:**
- Example explanations did not match the shown patch (derived fixes), so explanations are now per fix group.
- Large POMs crowded out the tests, so POMs are windowed.
- 18 cases lacked the file their fix edits, so resource files and test-logger lines are now selected.
- A stray control character from an edit script broke the package-name rule. (Use the editor tool and run `py_compile` after scripted edits on Windows.)

**Feedback design choice:** when a patch did not apply, the feedback shows only git's own error. **Why:** longer feedback was noise that distracted the model.

### 3.4 How to run it

```powershell
$env:PYTHONIOENCODING = "utf-8"
# 1. Free: build all prompts and inspect them in pipeline\runs\<label>\prompts\
.\.venv\Scripts\python.exe -I pipeline\scripts\repair.py . --cases all --condition rag --provider manual --label myrun --dry-run
.\.venv\Scripts\python.exe -I pipeline\scripts\check_context_coverage.py . --label myrun

# 2. Free, by hand: writes prompts; paste an answer from any chat LLM into runs\<label>\responses\, run again
.\.venv\Scripts\python.exe -I pipeline\scripts\repair.py . --cases 13 --provider manual --label manual1

# 3. Paid (ONLY after your go-ahead, a model choice and a spending cap):
.\.venv\Scripts\python.exe -I pipeline\scripts\repair.py . --cases 13 --condition rag --provider claude --model <id> --label first_real
```

**Illustrative output (not a result):**

```
case 13  retrieved=[...]  context=6 files / 31204 chars
  attempt 1: patch extracted -> harness verdict: REPAIRED
```

- **Healthy dry run:** 56 prompt files, no exceptions, a median prompt near 37k characters.
- **Prompt over about 75k characters:** check the context budget for that case.
- **A prompt missing the file the fix edits:** run the coverage check; do not run the LLM on a case that is not COVERED.
- **Never run step 3 without confirming the spending cap** (Part 1, section 5.5).

---

## 4. What is not built yet (handbook Phase 6 and 8 infrastructure)

| Item | Why it is needed | Planned design and reason |
|---|---|---|
| ~~READ_FILE tool~~ **built** | Agentic conditions let the model ask for a file | A request counts as one attempt (the handbook's rule); at most 3 files per request, 20,000 characters per file, 40,000 per case; read-only; only files at the breaking commit; `..`, absolute paths, drive letters, binary files refused. Tested with `--provider oracle_read` on Case 13: FILE_REQUEST, then REPAIRED in 2 attempts |
| ~~Strict guard switch~~ **built** | Optional handbook-style protection | `--strict-guards` blocks `pom.xml`/build and `src/test/` edits before the checker runs (costs the attempt); default stays "allow, then judge with the five checks" (section 2.3). Tested on Case 2: GUARD_BLOCKED. Every attempt records `edits_tests` and `edits_build` for the audit |
| **Diagnosis step** (optional) | Handbook has an advisory classification step | Skip unless pilots show it helps; it adds a call per case |
| **A–D presets** (**built**: `--preset A/B/C/D`) and **trials** (not built) | The 2×2 design | A: 1 attempt, no RAG; B: 1 attempt, RAG; C: up to 5 attempts with READ_FILE, no RAG; D: same with RAG; n = 3 trials, temperature 0. The trial loop and aggregation are still to build |
| **REF per attempt** | Partial progress | Best fraction of the originally failing classes fixed by an attempt with no regressions (our class-level definition; it differs from Byam's metric of the same name) |
| **Token and cost tracking** | RQ3 cost side | Per attempt, per trial, summed per condition |
| **KB fingerprint per trial** | Proves the KB did not change | Stored in every trial row (the function exists in `retrieve.py`) |
| **Unit tests for the new parts** | Catch mistakes before paid runs | Fake LLM and fake harness, like the existing oracle tests |

> 🔶 **Differences from the handbook's tool layer.** We use a plain Python loop rather than LangGraph (the handbook allows this as an alternative; the FSM is simple enough). We use our Docker harness instead of the handbook's mounted-workspace `MavenRunner`. **Why:** our harness never mounts the workspace (safer), and it was already validated against all 56 fixes.

---

## 5. End state of this part

- [x] `harness/` v2.2 with self-test 4/4 and 56/56 frozen fixes REPAIRED, plus `reevaluation_v2.2.json`.
- [x] `pipeline/` tested end to end with oracle providers and a dry run over 56 cases.
- [x] Context coverage 55/56.
- [ ] Golden milestone: **1 to 3 real cases repaired by a real LLM** (needs your go-ahead).
- [x] READ_FILE tool, strict-guard switch, A–D presets, edit flags, 22 unit tests (2026-11-26).
- [ ] Trial loop, REF per attempt, token and cost totals, aggregation, KB hash per trial (build next).

---

## 6. Ideal 2026 setup and alternatives

**Ideal:** a pilot with a low-cost model on 5 cases (conditions A and D), inspect every attempt's outcome, then confirm with the stronger model on the same cases.

**Alternative, free local model:** add an Ollama provider (the current code supports Claude only) and run `qwen2.5-coder:14b`. Expect a lower success rate; it is still a valid baseline.

**Alternative, no API key:** use the manual provider with any chat LLM for the golden milestone; it costs nothing but is slow and cannot be repeated for n = 3.

**Alternative, a heavier orchestration framework:** LangGraph with LangSmith tracing is the handbook's choice and gives a browsable trace; adopt it only if debugging the plain loop becomes hard.

---

## 7. Check yourself (active recall)

1. Why does UPDATE_KEPT exist even though the build and tests pass?
2. Why is an INCONCLUSIVE verdict neither a success nor a failure?
3. Why do we not block patches that edit a `pom.xml`?
4. What do the oracle providers prove, and what must they never be used for?
5. Why check context coverage before spending on an LLM?

<details><summary>Answers</summary>

1. A patch can "repair" the project by reverting the dependency update; only this check notices (the self-test's revert patch passed the build and every test).
2. It means the infrastructure failed (for example a network outage), so the patch was never really judged; re-run it.
3. Many real fixes edit a POM (companion upgrades, migrations); blocking would make those cases unfixable. The five checks catch the cheats instead.
4. They prove the loop, extraction and harness work end to end; they must never be reported as results because they return the known fix.
5. If the prompt lacks what the fix must change, the case cannot succeed and the money is wasted.
</details>

---

**Next: Part 5** covers the 2×2 experiment, the metrics, the blind audit and the statistics (mostly planned, since runs have not started). Say **Continue** to receive it. Nothing has been committed.
