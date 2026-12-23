# SemFix Research Handbook, Part 3: Knowledge Base, Leakage Control and Retrieval

> Continues [Part 2](part2_reproduction_classification_fixes.md). Covers handbook Phases 4 and 5 as built here. **Numbers come from the named files**; the one example output is marked illustrative.
>
> **Reading cues.** **Bold** = takeaway. `> 🔶` = decision or warning.

---

## 1. At a glance

| Item | State | Where |
|---|---|---|
| Knowledge base `kb-v1.0` | 56 entries, **frozen 2026-11-26** | `kb/entries.jsonl`, `kb/FROZEN.json` |
| Leakage rules | Three exclusion levels (L1, **L2 primary**, L3) | `results/classification_v1.0/retrieval_exclusions.csv` |
| Leakage gate | 15 tests, all pass; proven by a deliberate sabotage test | `tests/test_no_leakage.py` |
| Retrieval | BM25 + MiniLM dense, fused by RRF, then a relevance gate | `kb/scripts/retrieve.py`, `dense.py` |
| Retrieval evaluation | Hit@3 41/41 at L2; 10/10 trap queries rejected | `kb/retrieval_evaluation_v2.json` |

**Takeaway:** retrieval is only science if a case can never see its own answer. We prove that with tests, not intentions.

---

## 2. The knowledge base (KB)

### 2.1 Basic idea

An LLM does not know how a specific library version changed behavior. A knowledge base gives it **past breakage-to-fix pairs for similar problems**. About two thirds of client fixes follow a few simple patterns (Mostafa 2017), so showing a similar past fix can help. **It is valid only if it never contains the answer to the case being repaired.**

### 2.2 Decision: BUMP-internal KB (handbook "Protocol 2")

| | Protocol 1: external KB (handbook default) | **Protocol 2: BUMP-internal (ours)** |
|---|---|---|
| Source | Migration guides, non-BUMP fix commits, Q&A sites | The 56 validated cases themselves |
| Leakage control | By construction | **At query time, by exclusion lists and tests** |
| Cost | 15–30 h of hand curation for 30–50 entries | Already built from frozen data |
| Risk | Few real external fixes exist for our libraries | Needs strict, tested exclusion |

> 🔶 **Why we chose Protocol 2:** 28 of 56 cases have no developer fix, external fixes for these exact breakages are scarce, and the validated data already exists. **The price is rigorous query-time leakage control (section 3).** An external KB (Protocol 1) remains an open option for a later robustness run (Part 6).

### 2.3 What an entry contains (`kb/entries.jsonl`)

| Section | Contents | Used for |
|---|---|---|
| `breakage` | Dependency, versions, update type, failing test classes, exception types, first error lines, SLF4J console lines | The symptoms to match |
| `behavior` | Rule, category, description, cause, **mechanism family** | The explanation shown to the LLM |
| `library_change` | GitHub compare link (47 of 56) and source-jar links. **Diffs not downloaded yet** | Future enrichment |
| `fix` | Validated patch, fix type, explanation, changed files, validation counts; **`author`** (developer 21, derived 7, researcher-written 28) and **`is_reference_answer`** (false for researcher-written) | The fix shown as an example |
| `leakage` | Exclusion lists L1, L2, L3 and the fold | Query-time filtering |
| `retrieval_text` | Symptoms plus behavior description. **The fix text is not indexed** | What the search engines read |

> 🔶 **Why the fix text is not indexed:** if the search matched on fix text, retrieval could succeed by recognising the answer instead of the symptoms. A test (R4 below) checks this.

### 2.4 Mechanism families

The KB groups cases by mechanism. The largest: `SLF4J2_IGNORES_LEGACY_BINDING` (36 cases, 7 projects), `MOCKITO5_INLINE_DEFAULT` (5), `DROPWIZARD_SENTRY_CONFIG` (5, one project), `H2_VARCHAR_LIMIT` (2), `JSON_SMART_DEPTH_LIMIT` (2), and `SINGLETON` (6 unrelated one-offs).

> 🔶 **`SINGLETON` is a bucket, not a mechanism.** It never counts as a "same mechanism" match.

### 2.5 Freezing

`kb/FROZEN.json` records the version (`kb-v1.0`), the date, the entry counts and the SHA-256 of `entries.jsonl` (`1324fe90…8c00`).

- `kb/scripts/build_kb.py` **refuses to run** once `FROZEN.json` exists.
- `kb/scripts/freeze_kb.py` refuses to overwrite an existing freeze.
- `retrieve.load()` **raises an error** if `entries.jsonl` no longer matches the recorded hash.
- **A changed KB must be a new version** with a new `FROZEN.json`.

**Why:** if the KB could change during the experiment, results would depend on when each case ran. Every experiment run also stores the KB fingerprint, so a later reader can prove which KB was used.

---

## 3. Leakage control

### 3.1 Basic idea

**For any target case T, remove from the candidate pool everything that could hand over T's answer.** The pool is the other 55 entries. Excluding only T's own ID is not enough, because the same breakage can appear under another ID, and the same project often has several updates of one dependency that are repaired the same way.

### 3.2 The three levels (from `evaluation_split_design.md`)

| Level | Also removes | Question it answers |
|---|---|---|
| L1 | Exact duplicates (same project, dependency, old and new version) | Minimum to stop identical fixes leaking |
| **L2 (primary)** | L1 + every case with the same **project and dependency** | The realistic setting: a project-dependency pair never seen before |
| L3 (strict) | L2 + every case with the same **mechanism family** | Does retrieval help when no same-mechanism repair exists? |

**Facts the design accounts for**
- **Duplicate groups:** {4, 23, 60, 121, 177}, {32, 54}, {65, 169}, {123, 135}, {163, 168}.
- **The 56 cases form 18 project-dependency groups;** the largest are sign-maven-plugin/slf4j (8), recheck, pay-adminusers and jasmine (7 each), and pay-cardid/dropwizard-sentry (5).
- **Under L2, 15 cases have no same-mechanism example left** (13, 14, 20, 28, 35, 39, 53, 70, 114, 158, 162, 163, 166, 168, 181). **So 41 of 56 have one** (56 − 15 = 41). For these 15, retrieval cannot help much; that is a real limit, not a bug.
- **Under L3, the 36 SLF4J cases have no SLF4J example at all.**

> 🔶 **Reporting rule (yours):** report every RQ2/RQ3 result at **L2 as primary**, plus L1 and L3 so the effect of near-duplicate leakage is visible. Report per mechanism family too, because SLF4J is 36 of 56.

### 3.3 The leakage gate: `tests/test_no_leakage.py`

**Run it before every experiment:**

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_no_leakage.py -q
```

**Illustrative output (our real run reports 15 passed):**

```
...............                                                          [100%]
15 passed in 10.90s
```

| Rule | What the tests prove, for every case, level and switch setting |
|---|---|
| R1 | A case never retrieves itself |
| R2 | Never an exact duplicate; at L2/L3 never a case from its own project |
| R3 | At L3, never a case with the same mechanism (except `SINGLETON`) |
| R4 | The indexed text contains no fix information (no distinctive patch line, no fix explanation, no fix commit) |
| R5 | The query is built from symptoms only (no category, behavior description or fix explanation) |
| R6 | The KB still matches its frozen fingerprint |
| R7 | The "no researcher-written fixes" switch really removes them |
| extra | The exclusion lists in the KB match `retrieval_exclusions.csv` |

> 🔶 **We tested the tests.** A deliberate sabotage (breaking an exclusion on purpose) made the gate fail, showing it can catch a real leak. A gate that has never failed proves little.

**Observations**
- **Healthy:** `15 passed`. Any failure means experiment results would be invalid; **do not run the experiment.**
- **R6 fails:** `entries.jsonl` changed after the freeze. Restore it; do not re-freeze to silence the test.
- **Slow first run:** the embedding model loads once (about a minute on first use).

### 3.4 What leakage control cannot do (state this in the paper)

- **Pre-training contamination:** BUMP and the developers' fixes are public and may be in the LLM's training data. We cannot rule this out; report the model's cut-off date next to the case dates.
- **Library-level knowledge is allowed:** public knowledge that any developer could have had at upgrade time is not leakage; reuse of the *same project's own fix* is.

---

## 4. Retrieval

### 4.1 Basic idea

Given a new failing case, **return at most three past cases that look like it, or none**. Two search engines are combined because each catches what the other misses:

| Engine | Strength | Weakness |
|---|---|---|
| BM25 (word matching) | Exact names such as `slf4j-api`, `NOPLogger` | Misses paraphrases |
| Dense (meaning), model `all-MiniLM-L6-v2` | "rejects long input" ≈ "exceeds maximum length" | Can match loosely related text |

**The query is symptoms only:** dependency, versions, failing test classes, exception types, first error lines and SLF4J console lines. A new case has no classification yet, so the query cannot use one (test R5).

### 4.2 Steps in one query

1. **Remove** the target and its L1/L2/L3 exclusions (and, optionally, researcher-written fixes).
2. **BM25** score with a small boost for the same dependency group (+3) and same artifact (+2).
3. **Dense cosine** between the query and each entry's text.
4. **RRF fusion:** `score = 0.6 / (60 + rank_dense) + 0.4 / (60 + rank_lexical)`.
5. **Relevance gate:** keep a candidate only if **cosine ≥ 0.5 or lexical score ≥ 50**; otherwise show nothing.
6. **Diversify:** at most one result per project-dependency group, so the LLM sees three different fixes, not one fix three times.

### 4.3 Reasons for each choice

| Choice | Reason | Trade-off |
|---|---|---|
| RRF on **ranks**, not raw scores | Cosine (−1 to 1) and BM25 (unbounded) are on incompatible scales | Ignores how *much* better the top hit is |
| `all-MiniLM-L6-v2` | Small, runs on a CPU, free, a retrieval-trained model (raw CodeBERT is not) | A code-specific model might do better; not tested |
| Exact numpy search instead of FAISS | With 56 entries it is exact and instant; the result is identical to `IndexFlatIP` | Must switch if the KB grows to thousands of entries |
| Document vectors cached in `kb/index/` | Re-encoding is wasteful | The cache is rejected if the model, KB hash or case list differs |
| A relevance gate | Wrong examples are worse than none | Can also hide a useful but weakly worded example |
| Diversification | Avoids repeating one project's fix | May drop a slightly better duplicate-group hit |

> 🔶 **Our gate values (0.5 and 50) differ from the handbook's defaults (0.35 and 3.0)** because our BM25 is our own implementation with a different score scale, and we chose the values from our data (section 4.5).

### 4.4 How to run it

```powershell
$env:PYTHONIOENCODING = "utf-8"
# Show the three examples retrieved for Case 1 (primary level, gated RRF):
.\.venv\Scripts\python.exe -I kb\scripts\retrieve.py . --case 1 --level L2 --k 3 --scorer rrf --gate
# Full evaluation (all scorers, hand-written trap queries, gate sweep):
.\.venv\Scripts\python.exe -I kb\scripts\eval_retrieval.py .
```

**Real record** (`pipeline/runs/dryrun_rrf_gate_L2/case1.json`): Case 1 at L2 retrieves cases **18, 148, 153**, all mechanism `SLF4J2_IGNORES_LEGACY_BINDING`; 18 and 148 are developer fixes and 153 is researcher-written.

**Observations**
- **Healthy:** for an SLF4J case, the top results are SLF4J cases from *other* projects.
- **The Hugging Face "unauthenticated" / symlink warnings:** harmless.
- **`ValueError: needs a dense index`:** you asked for `dense`, `rrf` or `--gate` without the dense model; the CLI loads it automatically for those options.

### 4.5 Evaluation: how we chose the gate

**Trap queries** (`kb/retrieval_negatives.json`): 10 hand-written breakages whose mechanism is **not** in the KB. Seven are hard and realistic (Guava ordering, Jackson limits, Joda-Time, Hibernate, OkHttp, Commons Lang, Netty) and three are easy (non-Java or nonsense). The gate should return nothing for them.

**Score ranges (L2, RRF):**

| | Cosine | Lexical |
|---|---|---|
| Best true match for each of the 41 cases | 0.558 – 0.923 | 27.3 – 59.4 |
| Top result for a trap query | 0.080 – 0.458 | 1.5 – 23.4 |

**Without the gate**, all four scorers rank perfectly (Hit@1 = Hit@3 = MRR = 1.0 on the 41 cases) **but always return something**, even for trap queries (0% rejected). Ranking alone never says "nothing fits".

**With the chosen gate (cosine ≥ 0.5 or lexical ≥ 50):**

| Level | Researcher-written | Hit@3 (cases with an answer) | Traps rejected | "No example" cases given nothing |
|---|---|---:|---:|---:|
| L1 | with / without | 1.0 (48) / 1.0 (43) | 10/10 | 0.88 (8) / 0.92 (13) |
| **L2** | **with** / without | **1.0 (41)** / 1.0 (36) | **10/10** | **0.93 (15)** / 0.95 (20) |
| L3 | with / without | not applicable (0) | 10/10 | 0.34 (56) |

> 🔶 **How the values were picked:** the least strict setting that keeps Hit@3 = 1.0 and rejects every trap. Cosine 0.5 sits in the gap between 0.458 (strongest trap) and 0.558 (weakest true match). **They were fixed before any LLM run and must not be re-tuned on experiment results.**

**Pipeline check:** a dry run over all 56 cases at L2 gave no example to 14 cases, consistent with the 15 no-example cases (one of them still received a weak match).

### 4.6 Limits to report

1. **The trap set is small and hand-written by us, and the thresholds were chosen on the same data.** The 0.458 to 0.558 gap may look wider than it is on unseen data.
2. **The gate filters unrelated examples, not look-alike ones.** At L3, two in three cases still receive an example from a *different* mechanism (mostly logging cases that read alike). So L3 really tests "similar but misleading" examples, which is what it is meant to measure.
3. **Retrieval quality is near-perfect only because the data is repetitive** (64% one mechanism). It says little about how retrieval would do on varied, unseen libraries.
4. **The 15 one-off cases get no useful example.** RQ2 can only be shown on the other 41 (report both groups).

### 4.7 Open decision: may researcher-written fixes be retrieved?

They are 28 of 56 entries and give 5 more L2 cases a same-mechanism example. **Including them helps retrieval but means the LLM may copy a fix that has no developer evidence behind it.**

| Option | Pro | Con |
|---|---|---|
| Allow (current default, switchable) | More cases get an example | Examples are our own fixes, not developer-proven |
| Exclude | Examples are all developer or derived | 20 cases get fewer or no examples at L2 |

**Recommendation:** run the main experiment with the switch **on** and report the **off** result as a sensitivity analysis. **Your decision is still pending.**

---

## 5. End state of Phases 4 and 5

- [x] `kb/entries.jsonl` (56 entries), `kb/FROZEN.json` (`kb-v1.0`), `kb/kb_manifest.json`.
- [x] `tests/test_no_leakage.py`: **15 passed**; sabotage-tested.
- [x] `kb/scripts/dense.py`, `retrieve.py` (scorers `bm25`, `hybrid`, `dense`, `rrf`; gate), `eval_retrieval.py`.
- [x] `kb/index/` (cached document vectors, bound to model and KB hash).
- [x] `kb/retrieval_evaluation_v2.json` and `retrieval_negatives.json`.
- [x] The repair pipeline uses gated RRF by default and records scorer, gate and KB hash per run (`pipeline/runs/dryrun_rrf_gate_L2/`).
- [ ] Library diffs (`library_change`) downloaded: not done, optional.
- [ ] Decision on researcher-written retrieval and on an external KB.

---

## 6. Ideal 2026 setup and alternatives

**Ideal:** an external KB mined from non-BUMP sources (Protocol 1) *plus* the internal KB as a separate condition; two embedding models compared (MiniLM and one code-aware model) before the experiment; trap queries written by someone other than the person who tuned the gate.

**Alternative, if you want a code-aware embedder:** swap `DEFAULT_MODEL` in `kb/scripts/dense.py` (for example `BAAI/bge-small-en-v1.5`). The cache refuses to reuse vectors from another model, so nothing is silently wrong. Re-run `eval_retrieval.py` and re-choose the gate **before** any LLM run.

**Alternative, a vector database:** Chroma or Qdrant with the same RRF and gate logic. Not needed at 56 entries.

**Alternative, no embeddings (cheapest):** use `--scorer hybrid` (BM25 plus dependency boost). It matched dense on ranking here but has **no gate**, so it will always show something.

---

## 7. Check yourself (active recall)

1. Why is excluding only the target's own ID not enough?
2. What does L2 exclude that L1 does not, and why is L2 the primary level?
3. Why is the fix text not part of the indexed text?
4. Why does the gate exist when ranking is already perfect?
5. Why must the gate values not be re-tuned after the first LLM run?
6. Which parts of the evaluation might be optimistic, and why?

<details><summary>Answers</summary>

1. Duplicates under other IDs and neighbouring versions of the same project-dependency are repaired the same way and would hand over the answer.
2. L2 also removes every case of the same project and dependency. It models a project-dependency pair the system has never seen, which is the realistic use.
3. Otherwise retrieval could succeed by recognising the answer instead of the symptoms (test R4 checks this).
4. Ranking always returns something. The gate lets the system return nothing when no example truly fits, because a wrong example is worse than none.
5. That would tune the system on the test results and bias RQ2 upward.
6. The trap set is small and self-written, the gate was chosen on the same data, and the KB is dominated by one repetitive mechanism.
</details>

---

**Next: Part 4** covers the repair harness (the checker), the repair pipeline, and what has and has not been tested without an LLM. Say **Continue** to receive it. Nothing has been committed.
