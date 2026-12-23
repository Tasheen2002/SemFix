# SemFix Research Handbook, Part 6: Paper, Open Decisions and Next Steps

> Continues [Part 5](part5_experiment_and_statistics.md). The last part: handbook Phase 9 (paper and artifact), every decision that is still yours to make, the recommended order of the remaining work, and a one-page cheat sheet. Facts about the repository are real; statements about related work are **`[Verify]`** until you re-check the literature, because I have not searched it in this project.
>
> **Reading cues.** **Bold** = takeaway. `> 🔶` = decision or warning.

---

## 1. The whole handbook at a glance

| Part | Topic | Status |
|---|---|---|
| [1](part1_foundations.md) | Concepts, environment, safety rules, timeline and cost | Environment done; spending cap and `.env` open |
| [2](part2_reproduction_classification_fixes.md) | Reproduction, classification (RQ1), fix mining | Done and frozen |
| [3](part3_knowledge_base_and_retrieval.md) | Knowledge base, leakage gate, hybrid retrieval | Done and frozen |
| [4](part4_harness_and_pipeline.md) | Harness and pipeline | Built and tested without an LLM; READ_FILE etc. not built |
| [5](part5_experiment_and_statistics.md) | 2×2 experiment, audit, statistics | Planned only |
| 6 (this file) | Paper, decisions, order of work | Planned |

---

## 2. Phase 9: Writing the paper and preparing the artifact

### 2.1 Basic idea

A paper is accepted for clear, honest evidence, not for the size of the system. **Write the sections that depend on facts first, and let every number trace to a saved file.**

### 2.2 Order of writing, with the reason

1. **Approach and Setup** (what we built, exactly as frozen). *Reason:* these are fixed and you can write them now.
2. **Results** (after the main run). *Reason:* they depend on the data.
3. **Discussion and Threats.** *Reason:* you can only discuss what you found.
4. **Introduction and Related Work.**
5. **Abstract and Title** last.

### 2.3 Blueprint mapped to our artifacts

| Section | Content | Feeds from |
|---|---|---|
| Abstract (150 to 200 words) | Problem, gap, approach, evaluation size, headline numbers (plausible **and** verified), takeaway | Statistics files |
| Introduction | Silent breakages; tests as the only detector; why repair needs a different approach; RQ1 to RQ4; contributions | Literature notes |
| Background and related work | Detection tools; compilation-error repair; LLM repair; RAG for repair; **concurrent work** `[Verify]` | Literature review |
| **RQ1: characterization** | Triage protocol, 56/132 split, categories, **agreement with its limits (Part 2, section 3.6)** | `results/classification_v1.0/` |
| Approach | KB and its leakage protocol, retrieval and gate, the harness, the pipeline and prompt | Parts 3 and 4 |
| Experimental setup | Conditions, model string and date, temperature, n, budget, metrics, tests | Part 5 |
| Results (RQ2 to RQ4) | Tables with b/c counts and adjusted p; mechanism heatmap; failure modes; one success story and one honest failure | Statistics, trials, audit |
| Discussion and threats | Part 5, section 7, completed from real results | Everything |
| Conclusion and availability | Findings, future work, artifact DOI | n/a |

### 2.4 What to say about novelty (draft, `[Verify]` before use)

*"We study LLM-based repair of **behavioral** breaking dependency updates on the reproducible Java/Maven BUMP benchmark, using a leakage-controlled knowledge base built from validated repairs and an iterative loop with build and test feedback, and we separate the effect of retrieval from the effect of iteration in a 2×2 design."*

> 🔶 **Do not claim "first" or "no one repairs behavioral breaks"** until you re-check recent work. The handbook names concurrent work (BBCFixer, LADU) with arXiv identifiers; **I have not verified those entries**. Re-read the actual papers, then position ours against them honestly.

### 2.5 Things the paper must say plainly (they are our real limits)

- **64% of the behavioral cases are one mechanism.** Say it in the abstract-level claims, and report per mechanism.
- **Both classification reviewers are AIs;** human review covers Cases 1 to 20 only (unless a second human rater is added).
- **28 of 56 reference fixes are researcher-written** and are used only to show a case can be fixed, never as the correct answer.
- **The knowledge base is built from the benchmark itself** (Protocol 2); leakage is controlled by exclusion and tested, but **pre-training contamination cannot be excluded**.
- **REF is class level.**
- **The trap set for the retrieval gate is small and self-written.**
- **Our category labels differ from the handbook's** (mapping table in `workflow_alignment.md` section 3.3: `PROVIDER_OR_IMPLEMENTATION_SELECTION` has no handbook equivalent and is itself a finding).

### 2.6 Replication package (what goes in, and where it is today)

| Item | Where it is now |
|---|---|
| Code | `harness/`, `pipeline/`, `kb/scripts/`, `fix_mining/scripts/`, `tests/` |
| Exact versions | `requirements.txt`, `requirements.lock.txt` (93 lines) |
| Frozen data and hashes | `results/classification_v1.0/`, `fix_mining/fixes_v1.0/`, `kb/FROZEN.json`, each with `SHA256SUMS.txt` or a hash |
| Third-party source | `bump/` and `fix_mining/repos/` are **not** copied; recorded by URL and commit (`324d551`, `repo_snapshot.json`) |
| Prompts | `pipeline/scripts/prompt.py`; put the full text in an appendix |
| Experiment results | trials, summaries, audit sheet, statistics: **to be produced** |
| One README with exact commands in order | **to write** |
| Figure and table regeneration without calling an LLM | **to build** |

**Verify before every push (rule from the repository notes):** no file over 50 MB; no token, key or email in any file; `bump/github_packages_credentials.json` is never added.

### 2.7 Review and publication

- **Double-blind review:** the GitHub repository (`Tasheen2002/SemFix`) is public and carries your name. For review, use an **anonymized copy** (no names in files or commit history) and keep the real repository private or unlisted until the venue allows it.
- **Camera-ready:** archive a tagged release with a DOI (for example through Zenodo) and cite the DOI.
- **Writing tools:** Overleaf (or a local LaTeX install), a reference manager with stable keys, and vector (PDF) figures.

### 2.8 End state of Phase 9

- [ ] A complete draft where every number traces to a saved file.
- [ ] Threats to validity completed from real results; related work re-checked.
- [ ] Anonymized artifact for review; DOI for camera-ready.

---

## 3. Open decisions (the ones only you can make)

| # | Decision | Options | My recommendation | Needed before |
|---|---|---|---|---|
| 1 | **LLM model** | Sonnet 5.5 main + Haiku 5.5 check; Opus 5.5; local Ollama | **Sonnet 5.5 main, Haiku 5.5 check** (retries multiply cost; Opus is about double) | Golden milestone |
| 2 | **API key and spending cap** | Set a hard cap in the provider's dashboard; key in a git-ignored `.env` | Cap first; start with a cap well above the pilot (under $2) and below the main-run estimate | Golden milestone |
| 3 | **Retrieve researcher-written fixes?** | On, off | **On for the main run, off as a sensitivity analysis** | Main run |
| 4 | **Guard policy** | Allow POM/test edits and judge with five checks (current); strict handbook-style blocking | **Keep current; add strict as an optional variant** | Main run |
| 5 | **External KB (Protocol 1) as an extra condition?** | Yes, no | **Not for the first paper**; list as future work | Before design freeze |
| 6 | **Second human rater** (RQ1) and **second auditor** (Phase 8) | None, a supervisor or lab mate | **At least 20% double-coded for the audit; 30% blind for RQ1 if someone is available** | Before the paper |
| 7 | **n trials** | 1 or 3 | **Decide from the pilot's variance measurement** | After the pilot |
| 8 | **Predictions for RQ2 to RQ4** | Written now | **Write and commit them with a date before any real run** | Before the golden milestone |
| 9 | **Venue and scope** | Full paper, workshop/NIER first, thesis chapter | A short first paper on RQ1 plus the pilot is a reasonable early step; your supervisors should decide | Planning |

---

## 4. Recommended order of the remaining work

*(Updated from `workflow_alignment.md` section 6; the retrieval items there are now done.)*

| Step | Work | Cost | Done? |
|---|---|---|---|
| 1 | Decisions 1 to 4 above, and write the predictions (8) | $0 | Open |
| 2 | READ_FILE tool, strict guard switch, A–D presets (**done 2026-11-26**); trial loop, REF per attempt, token tracking, KB hash per trial (open) | $0 | Half done |
| 3 | Unit tests for step 2 (22 written for the done half; the rest open) | $0 | Half done |
| 4 | Aggregation, audit export and merge, statistics script, figures; test on fake data | $0 | Open |
| 5 | Re-run `pytest tests/test_no_leakage.py` and the harness self-test; freeze prompt, gate and harness hashes | $0 | Open |
| 6 | **Golden milestone:** 1 to 3 real cases, condition D | A few dollars | Open |
| 7 | **Pilot:** 5 cases, A and D, variance check, re-estimate cost | Under $2 | Open |
| 8 | **Main run:** 56 cases × A to D × n trials | See Part 5, section 4.4 | Open |
| 9 | **Audit** and statistics, then figures | Human time | Open |
| 10 | Paper and artifact | n/a | Open |

**Already finished (no need to redo):** Phases 2 to 5 (reproduction, classification, fixes, knowledge base, hybrid retrieval with gate), the harness, and the pipeline without an LLM.

---

## 5. Risk register

| Risk | Likelihood and effect | Mitigation |
|---|---|---|
| Cost overrun from retries | Medium; stops the study | Cap, pilot, cost re-estimate, conditions A and D first |
| Success near zero (context missing, harness too strict) | Medium; wastes the run | Context-coverage check; read pilot attempts |
| Success near 100% on A | Low to medium; suggests leakage or an easy task | Re-run leakage gate; inspect prompts for answer text |
| Network outage during a long run | Medium | INCONCLUSIVE and automatic re-run; resumable runner |
| Clustering inflates significance | High (36/56 one mechanism) | Group-level analysis; per-mechanism reporting |
| Reviewer doubts AI-only labelling | Medium | Human second rater on a sample; state the limits |
| Public repository breaks double-blind | Medium | Anonymized copy for review |
| Model changes or retires mid-study | Low to medium | Record model strings and dates; finish quickly after the pilot |
| Windows path, line-ending and encoding problems | Known | `core.longpaths`, `.gitattributes` `* -text`, `PYTHONIOENCODING=utf-8` |

---

## 6. One-page cheat sheet

**What we are doing:** repair silent Java dependency breakages with an LLM, with and without retrieval and iteration (2×2), on 56 validated BUMP cases.

**What is frozen (never edit; changes need a new version):** classification v1.0 (56/132), fixes v1.0 (161 files), KB `kb-v1.0` (hash `1324fe90…`), harness v2.2, retrieval gate (0.5 / 50).

**Commands you will use most (PowerShell, project root, venv Python):**

```powershell
$env:PYTHONIOENCODING = "utf-8"
.\.venv\Scripts\python.exe -m pytest tests\test_no_leakage.py -q            # must be 15 passed before any experiment
.\.venv\Scripts\python.exe -I kb\scripts\retrieve.py . --case 1 --level L2 --scorer rrf --gate
.\.venv\Scripts\python.exe -I kb\scripts\eval_retrieval.py .
.\.venv\Scripts\python.exe -I pipeline\scripts\repair.py . --cases all --condition rag --provider manual --label myrun --dry-run
bash harness/scripts/run_selftest.sh                                         # checker self-test, 4/4
cd fix_mining/fixes_v1.0; sha256sum -c SHA256SUMS.txt                         # frozen fixes unchanged
```

**Golden rules:**
1. **Run the leakage gate before every experiment.**
2. **Never spend without your explicit go-ahead and a spending cap.**
3. **INCONCLUSIVE is neither a pass nor a fail:** re-run it.
4. **Oracle providers are plumbing tests, never results.**
5. **Report L2 as primary, plus L1 and L3; plausible next to verified-correct; per mechanism as well as pooled.**
6. **Do not re-tune the gate, the prompt or the harness after seeing results.**
7. **State the limits plainly:** one mechanism is 64% of the cases, AI-only labelling, researcher-written fixes are not reference answers, contamination cannot be excluded.

**Where things are:** `results/` (classification), `fix_mining/` (fixes), `kb/` (knowledge base and retrieval), `harness/` (checker), `pipeline/` (repair loop), `tests/` (leakage gate), `docs/` (this handbook and the alignment with the original).

---

## 7. Check yourself (active recall)

1. Which parts of the paper can you write now, and why those first?
2. Why must the paper avoid saying "first" until related work is re-checked?
3. Which decisions must be made before the first paid run?
4. Name three limits the paper must state plainly.
5. Why is the public repository a problem for double-blind review?

<details><summary>Answers</summary>

1. Approach and setup: they describe frozen things and do not depend on results.
2. The handbook's concurrent-work entries were not verified here, and a wrong novelty claim is a common rejection reason.
3. The model, the API key with a spending cap, whether researcher-written fixes are retrievable, the guard policy, and the written predictions.
4. For example: one mechanism is 64% of the cases; the reviewers were AIs; researcher-written fixes are not reference answers; contamination cannot be excluded.
5. The repository carries your name and history, so reviewers could identify the authors; use an anonymized copy during review.
</details>

---

**End of the handbook (6 of 6).** Nothing has been committed. I did not re-verify the related-work claims, model prices or any paper citation.
