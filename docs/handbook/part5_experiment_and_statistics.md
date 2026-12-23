# SemFix Research Handbook, Part 5: The 2×2 Experiment, the Blind Audit and the Statistics

> Continues [Part 4](part4_harness_and_pipeline.md). Covers handbook Phase 8 and the paper's Phase 9 numbers. **Nothing in this part has been run yet.** It is the plan, written so that a reader can later check that we did what we said. Cost figures come from [../workflow_alignment.md](../workflow_alignment.md) §4 and are list prices before caching, `[Verify]` before use. Handbook issues referred to as "issue N" are numbered in that file's §5.
>
> **Reading cues.** **Bold** = takeaway. `> 🔶` = decision or warning. **"Recommendation" marks my proposal, not a decision you have made.**

---

## 1. At a glance

| Item | State |
|---|---|
| Design | 2×2: RAG (no/yes) × iteration (single/up to 5 attempts) |
| Cases | 56 behavioral cases |
| Trials | n = 3 per case and condition, temperature 0 (to be questioned in the pilot, issue 5) |
| Judge | Harness v2.2 (Part 4), identical for every condition |
| Primary reporting level | L2 (Part 3); L1 and L3 as sensitivity |
| Status | **Infrastructure not built; no LLM run; no model or key chosen** |

**Takeaway:** the experiment answers RQ2 to RQ4 only if the conditions differ in **one factor each** and the judge, cases and knowledge base are identical across them.

---

## 2. The design

### 2.1 Basic idea

| | Single shot (1 attempt) | Iterative (up to 5 attempts, READ_FILE tool) |
|---|---|---|
| **No RAG** | **A** | **C** |
| **RAG** | **B** | **D** |

**Why four cells, not three.** Comparing only A, B and D would confound retrieval with iteration. With C we can separate the two effects and see whether they interact.

| Question | Comparison |
|---|---|
| RQ2: does retrieval help? | B vs A (no iteration), D vs C (with iteration) |
| RQ3: does iteration help, and at what cost? | C vs A (no retrieval), D vs B (with retrieval); tokens and attempts |
| RQ4: which kinds of breakage are hard, and why do repairs fail? | Per mechanism family and category; attempt outcomes; audit reason codes |
| Overall | D vs A (full system against the baseline) |

### 2.2 Prerequisites (all must be true before the first paid run)

- [ ] Leakage gate green (`pytest tests/test_no_leakage.py`: 15 passed).
- [ ] KB fingerprint equals `kb/FROZEN.json`.
- [ ] Gate values fixed (cosine 0.5, lexical 50) and **not** re-tuned.
- [x] READ_FILE tool, condition presets and strict-guard switch built and unit-tested (Part 4, section 4).
- [ ] Trial loop, REF and token tracking built and unit-tested.
- [ ] Your decisions recorded: model, spending cap, researcher-written retrieval on/off, guard policy.
- [ ] RQ predictions written and committed with a date (Part 1, section 4.2).
- [ ] A pilot completed and read by a human (section 3).

### 2.3 Two features of our data that change the analysis

> 🔶 **1. The cases are not independent.** 36 of 56 cases are one mechanism, and the 56 form only **18 project-dependency groups**. Standard paired tests assume independent cases; two cases from the same project often succeed or fail together. A significant result could reflect one or two big groups. **Recommendation:** also run a **group-level** analysis (collapse to the 18 groups, or fit a mixed-effects logistic model with a random intercept per group) and report it next to the case-level tests.

> 🔶 **2. Retrieval can only help some cases.** Under L2, 41 of 56 cases have a same-mechanism example and 15 do not (Part 3, section 3.2). A drop or gain of RAG should therefore be reported **overall and split into these two groups**, otherwise a real effect on 41 cases is diluted by 15 where retrieval has nothing to offer.

### 2.4 How success is judged (from Part 2)

| Reference group | Cases | A repair counts when |
|---|---:|---|
| DEVELOPER_FIX | 21 | The harness says REPAIRED (and the patch is compared with the developer fix in the audit) |
| DERIVED_MINIMAL_FIX | 7 | Same, compared with the derived fix |
| RESEARCHER_WRITTEN_ONLY | 28 | The harness says REPAIRED (**tests only**; no reference answer exists) |

**Report each group separately as well as pooled.** A pooled number hides that 28 cases have a weaker notion of "correct".

---

## 3. Before the full run: the pilot and the golden milestone

### 3.1 Basic idea

**Run a few cases cheaply and read every attempt before committing the budget.** The full run is about 1,344 model calls; a bug found after it is expensive.

### 3.2 Steps

1. **Golden milestone:** 1 to 3 cases with the real model, condition D, one trial. Read the prompt, the answer, the patch and the harness verdict for each. Different mechanisms: one SLF4J case, one non-SLF4J case.
2. **Pilot:** 5 cases, 1 trial, conditions A and D. Measure: success rate, attempts used, tokens per attempt, how many answers were not valid diffs, and whether the diffs apply.
3. **Check trial variance (issue 5):** run one case 3 times at temperature 0. If the three trials are nearly identical, n = 3 triples the cost for almost no extra information. Then choose between **n = 1 plus a robustness check** or **n = 3 with sampling**.
4. **Re-estimate cost** from the pilot's real token counts, and confirm it is inside the spending cap.

**Estimated pilot cost:** well under $2 on any of the candidate models.

### 3.3 What to look for in the pilot

| Observation | Meaning | Action |
|---|---|---|
| Many "no valid diff" answers | Prompt or format problem | Fix the prompt **before** the main run; never between conditions |
| Many `APPLIES` failures | Diff context or line drift | Consider the search-and-replace edit format (handbook fallback if > 15%) |
| Success very high on A | Task too easy or leakage | Re-run the leakage gate; inspect prompts for answer text |
| Success zero everywhere | Context missing or harness too strict | Check context coverage for those cases; read the harness log |
| Large cost per attempt | Prompts too big | Check the 60,000-character context budget |

> 🔶 **The prompt, retrieval settings and harness are frozen when the main run starts.** Changing any of them between conditions invalidates the comparison.

---

## 4. The main run

### 4.1 Conditions as presets

| Preset | RAG | Max attempts | READ_FILE | Notes |
|---|---|---|---|---|
| A | no | 1 | no | Baseline |
| B | yes (gated RRF, k = 3, L2) | 1 | no | Retrieval only |
| C | no | 5 | yes | Iteration only |
| D | yes | 5 | yes | Full system |

**Rules that keep the comparison fair:**
- **Same cases, same prompt text, same harness, same model string** across conditions; the only differences are those in the table.
- **READ_FILE counts as an attempt** (handbook rule), so the budget is bounded and comparable.
- **One run at a time per case** (separate fresh containers; the harness never mounts a workspace).
- **Resumable:** a finished (case, condition, trial) is skipped on re-run, so a crash never repeats paid calls.
- **INCONCLUSIVE verdicts are re-run, not scored** (Part 4).
- Every trial row stores: case, condition, trial, model requested and served, KB hash, scorer and gate, retrieved cases, tokens, attempts, every harness verdict, and time.

### 4.2 Metrics

| Metric | Definition | Why |
|---|---|---|
| **BSR (plausible)** | The harness says REPAIRED. Per case, **majority** of the n trials (more than n/2) | The paired binary outcome for the tests; a conservative per-case result |
| BSR any-pass | At least one trial REPAIRED | A "lucky run" view; reported **separately** |
| BSR mean | Share of trials REPAIRED | Reliability |
| **REF** | Best fraction of the originally failing test **classes** fixed by an attempt with **no regression** (1.0 if REPAIRED) | Partial progress; **class level, so it differs from Byam's metric of the same name** (say so in the paper) |
| Attempts and tokens | Per case, summed per condition | RQ3 cost |
| **Verified-correct BSR** | REPAIRED **and** judged correct in the blind audit | Tests are a weak oracle; plausible is not correct |
| Failure mode | Last attempt's outcome (no diff, does not apply, build fails, target still fails, regression, reverted update) | RQ4 "why" |

### 4.3 How to run it (to be built; the shape is fixed now)

```powershell
# 1. Gate first, always
.\.venv\Scripts\python.exe -m pytest tests\test_no_leakage.py -q

# 2. Pilot (placeholder command: the runner is not built yet)
.\.venv\Scripts\python.exe -I experiments\run_experiment.py . --conditions A D --cases <5 ids> --trials 1 --model <id> --label pilot

# 3. Main run (resumable: the same command continues after a crash)
.\.venv\Scripts\python.exe -I experiments\run_experiment.py . --trials 3 --model <id> --label main
```

> 🔶 The two `run_experiment.py` lines are a **sketch of the planned interface**, not working commands: the runner does not exist yet. Update this section when it does.

**Illustrative progress output (not a result):**

```
[A] case 13 trial 1 -> REPAIRED attempts=1 tokens=11800
[D] case 13 trial 1 -> REPAIRED attempts=1 tokens=12400
== A: plausible BSR (majority) = --%   mean REF = --%
```

- **Healthy:** the same KB hash in every row; every condition has the same set of cases.
- **Budget alarm:** stop, switch the remaining conditions to fewer trials, and **report that as a limitation**.
- **Parallelism:** never share one workspace between runs.

### 4.4 Cost (from `workflow_alignment.md` §4)

**Inputs:** 56 cases × 3 trials × (1 + 1 + ~3 + ~3) attempts ≈ **1,344 calls**; median prompt about 10.6k input tokens (measured in the dry run) and about 1.5k output tokens per call, giving roughly 14.2 M input and 2.0 M output tokens.

| Model | Estimated total (list price, before caching) |
|---|---:|
| claude-haiku-5-5 | about $2.5 |
| claude-sonnet-5-5 | about $49 |
| claude-opus-5-5 | about $97 |

> 🔶 These are **estimates**; prompt caching of the constant system prompt can lower them. Opus would cost twice Sonnet, and a retry loop is where the cost multiplies, which is why Sonnet is the recommended main model with Haiku as a check (decision pending). Re-estimate from the pilot.

---

## 5. The blind audit: plausible versus correct

### 5.1 Basic idea

Passing tests only shows a patch is **plausible**. **A person reads each passing patch and decides whether it adapts the client to the new library behavior as a maintainer would.** Tests cover only part of a library's behavior, so some passing patches are wrong.

### 5.2 Rubric

| Verdict | Meaning |
|---|---|
| **YES** | Adapts the client to the new contract as a maintainer would |
| **NO** with a reason code | **HARDCODE** (test value), **SWALLOW** (exception ignored), **WEAKEN** (validation or functionality removed), **NARROW** (only the tested input works), **TEST_EDIT** (changes a test expectation without justification), **OTHER** |

For developer and derived cases, also record whether the patch matches the reference fix in substance.

### 5.3 Procedure and reasons

1. Export every REPAIRED patch with **no condition label**, in **shuffled order** (fixed seed). **Why:** the auditor must not know which condition produced a patch, otherwise they could favor the full system.
2. The auditor fills verdict, reason code, notes. **Every test edit is flagged** (issue 2).
3. **A second auditor double-codes about 20%**; report Cohen's κ. **Why:** a single auditor's judgement is unverifiable.
4. Merge verdicts into the per-condition results; any patch not yet audited stays `PENDING` (never silently counted).
5. If trials of one case produce different patches, audit each and state the rule (for example "correct if the majority patch is correct").

> 🔶 **A second auditor is still open** (Part 6). **If only AI or only you audit, say so as a limitation.** An AI auditor is cheap but is the same family as the model being tested; a human auditor for at least the 20% subset is recommended.

### 5.4 Observations to expect

- **Many SWALLOW or HARDCODE in one condition** is itself a finding (for example iteration encouraging test-gaming). Report it under RQ4.
- **Patches that only edit a test** are suspicious: the fix may change what "correct" means.

---

## 6. The statistics

### 6.1 Basic idea

Every condition runs on the **same cases**, so tests compare **within** cases (paired).

| Test | For | Why this test |
|---|---|---|
| **Cochran's Q** | Do the four conditions differ at all (binary BSR)? | An omnibus check before pairwise tests; guards against fishing |
| **McNemar exact** (from `statsmodels`, **not** `scipy.stats`) | Pairwise paired binary outcomes | Uses only the discordant pairs; a plain χ² test assumes independent samples |
| **Wilcoxon signed-rank** | Pairwise paired REF | REF is not normal and has many ties and zeros |
| **Holm correction** | Over the 5 planned pairs | Controls the family-wise error without being as harsh as Bonferroni |
| **Effect sizes** | McNemar: discordant counts b and c; Wilcoxon: rank-biserial r | A p-value alone does not say how much |

**Planned pairs:** A–B, C–D (RQ2); A–C, B–D (RQ3); A–D (full system).

### 6.2 Procedure

1. Build the table: one row per case and condition (`BSR_majority`, `REF_mean`, attempts, tokens, correctness).
2. Keep only the cases present in **all four** conditions.
3. Run Cochran's Q; if it does not reject, say so and treat the pairwise tests as exploratory.
4. For each of the 5 pairs: the 2×2 table (both, base only, new only, neither), McNemar exact p, Wilcoxon p, effect sizes.
5. Apply Holm across the five pairs, separately for BSR and for REF.
6. Repeat with **verified-correct** as the outcome.
7. Repeat with **group-level** and **L2-with-example / L2-without-example** splits (section 2.3).
8. Produce figures (success per condition with n; mechanism-by-condition heatmap with n in each cell).

### 6.3 Reading the results honestly

> 🔶 **With 56 cases and few discordant pairs, power is low.** A consistent effect that is "not significant" is a valid finding if you present it as an **estimate with uncertainty** (counts, effect size, a confidence interval), never as "RAG works" or "RAG does not work". Report exact counts b and c for every pair.

| Result pattern | How to report |
|---|---|
| Significant after Holm, and the group-level analysis agrees | State the effect with its size and interval |
| Significant only at case level | Say the group-level analysis does not support it (clustering) |
| Not significant, same direction in both groups | An estimate; discuss power |
| B ≈ A but D > C (interaction) | Report as an interaction; examine per mechanism |
| No benefit for the 15 no-example cases | Expected; say so |

---

## 7. Threats to validity (draft list to complete from real results)

| Type | Threat | What we do about it |
|---|---|---|
| Internal | Leakage | Three exclusion levels, 15-test gate, frozen KB hash in every trial |
| Internal | LLM non-determinism | Temperature 0, n trials, majority and any-pass reported |
| Internal | Infrastructure flakiness | INCONCLUSIVE and re-run; flaky re-run rule; hash-checked frozen fixes |
| Internal | Gaming the tests | Five checks; blind audit with a reason-code rubric |
| External | One benchmark, Java/Maven, bot-created updates; **64% one mechanism** | State it; report per mechanism |
| External | One or two model families | A second model as robustness check if budget allows |
| Construct | Tests as the oracle | Blind audit; verified-correct reported next to plausible |
| Construct | REF is class-level, not Byam's | Define it explicitly |
| Construct | "Agentic" means a bounded loop with one tool | Say "iterative repair with a file-request tool" |
| Construct | Classification and fixes validated by AI | State the human-review coverage (Part 2) |
| Conclusion | Small N, clustering, low power | Exact tests, Holm, effect sizes, group-level analysis |
| Conclusion | Pre-training contamination (BUMP and the fixes are public) | Report the model's cut-off date next to the case dates; cannot be excluded |

---

## 8. End state of Phase 8

- [ ] Pilot read by a human; prompt, retrieval and harness frozen with their hashes recorded.
- [ ] `trials` file with cases × 4 conditions × n rows; one KB hash throughout; model string and dates recorded.
- [ ] Per-condition summaries with the same set of cases.
- [ ] Audit sheet complete (no `PENDING`), κ for the double-coded subset.
- [ ] Statistics files for plausible and verified-correct outcomes, plus the group-level and split analyses.
- [ ] Figures saved as PDF and PNG and checked by eye.
- [ ] RQ2 to RQ4 answers drafted with b/c counts, adjusted p, effect sizes and cost.

---

## 9. Ideal 2026 setup and alternatives

**Ideal:** a low-cost pilot, the main run with the chosen model at n = 3, a second model family as a robustness check, two human auditors, a mixed-effects logistic model on trial-level data, and a replication package that regenerates every table and figure from the saved results without calling any LLM.

**Alternative, budget track:** n = 1, or conditions A and D only. RQ2 and RQ3 then become a **combined** effect; say so.

**Alternative, free model:** a local model through Ollama at n = 1 as a pilot; expect lower success and report it.

**Alternative, GUI statistics:** JASP or Jamovi (McNemar, paired Wilcoxon, κ) to cross-check the script's numbers.

**Alternative, if the full run is too costly:** run all four conditions on a stratified half (for example the 41 cases that have an L2 example plus a sample of the 15), declared in advance.

---

## 10. Check yourself (active recall)

1. Why is C needed in a study that mainly cares about D versus A?
2. Why does independence of cases matter here, and what do we do about it?
3. Why split RAG results into cases with and without an L2 example?
4. Why must the auditor not know the condition?
5. Why must the prompt and gate values stay fixed after the pilot?
6. How would you report B ≈ A but D > C?

<details><summary>Answers</summary>

1. Without C you cannot separate the effect of iteration from the effect of retrieval, nor see their interaction.
2. 56 cases form only 18 project-dependency groups (36 in one mechanism), so cases cluster and standard tests may overstate significance. We add a group-level analysis or a mixed-effects model.
3. Retrieval can only help when an example exists; pooling dilutes a real effect on 41 cases with 15 where it cannot help.
4. Knowing the condition could bias the verdict toward the full system.
5. Changing them after seeing results tunes the system on the test data and biases RQ2.
6. As an interaction: retrieval helps mainly when iteration lets the model use the examples; examine which mechanisms drive it and state the counts and uncertainty.
</details>

---

**Next: Part 6** covers the paper and replication package, the full list of open decisions and risks, the recommended order of remaining work, and a one-page cheat sheet. Say **Continue** to receive it. Nothing has been committed.
