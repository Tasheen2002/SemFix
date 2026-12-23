# SemFix Research Handbook, Part 2: Reproduction, Classification and Fix Mining

> Continues [Part 1](part1_foundations.md). This part covers handbook Phases 2, 3 and 4 as they were actually carried out here. **Numbers in this part are real and come from the named files**, not illustrations, except the single clearly marked example output.
>
> **Reading cues.** **Bold** = takeaway. `> 🔶` = decision or warning. Every claim names the file that proves it.

---

## 1. At a glance

| Step | Goal | Result | Frozen artifact |
|---|---|---|---|
| Reproduce | Confirm BUMP's `TEST_FAILURE` cases fail on our machine | 47/47 of a stratified sample reproduced from the original images | `results/classification_v1.0/` |
| Classify (RQ1) | Which of the 188 are truly behavioral? | **56 behavioral (29.8%), 132 non-behavioral (70.2%), 0 uncertain** | classification v1.0, frozen 2026-11-20 |
| Mine fixes | Find what developers did | 23 developer fixes found; 28 candidate fix commits, 12 unique | `fix_mining/` |
| Validate fixes | Prove each fix works on the breaking image | All 56 cases have a validated fix: 21 developer, 7 derived, 28 researcher-written | `fix_mining/fixes_v1.0/` (161 files, SHA-256 listed) |

**Takeaway:** we do not guess what "fixed" means. Every one of the 56 cases has a fix that was run inside the case's own Docker image and turned a failing build into a passing one.

---

## 2. Phase 2: Reproduce the BUMP cases

### 2.1 Basic idea

A BUMP case is a pair of Docker images: `<id>-pre` (builds and passes) and `<id>-breaking` (one dependency changed; compiles, then tests fail). **The `-pre` image proves the failure is caused by the update; rerunning proves it is not a fluke.** We re-verify on our machine because the benchmark is a living dataset and flaky or environment failures contaminate any "behavioral" count.

### 2.2 Prerequisites

Part 1 finished: Docker running, at least 60 GB free, and a copy of the BUMP metadata (`bump/` is a clone of `chains-project/bump` at commit `324d551`; recorded, not committed, because it is a third-party repository).

> 🔶 **Record the BUMP commit hash.** The repository keeps changing; counts are only reproducible against a fixed snapshot. Ours is `324d551`.

### 2.3 Steps

**Reproduce one case by hand** (this is the definition of a semantic candidate, seen with your own eyes). Replace `<ID>` with a case's 40-character `breakingCommit`.

```powershell
$ID  = "<ID>"
$PRE = "ghcr.io/chains-project/breaking-updates:$ID-pre"
$BRK = "ghcr.io/chains-project/breaking-updates:$ID-breaking"

docker pull $PRE
docker run --rm $PRE                       # BUMP's default command; expect BUILD SUCCESS

docker pull $BRK
# One container: test-compile, a marker, then the full tests.
# --fail-at-end: in multi-module builds, run every module instead of stopping at the first failure.
docker run --rm --entrypoint sh $BRK -c "mvn -B --no-transfer-progress test-compile && echo === COMPILE OK === && mvn -B --no-transfer-progress --fail-at-end test"

docker rmi $PRE $BRK                       # remove only what we pulled
```

**Illustrative output (not a result):**

```
[INFO] BUILD SUCCESS                                  <- -pre image
=== COMPILE OK ===
[ERROR] Tests run: 42, Failures: 0, Errors: 1, Skipped: 0
[INFO] BUILD FAILURE                                  <- -breaking image
```

**Observations**
- **Healthy semantic candidate:** `-pre` is green, `-breaking` prints `COMPILE OK`, then fails at test time.
- **`NoSuchMethodError` / `NoClassDefFoundError`** in the failure means linkage, not behavior (see Part 1, section 4.1).
- **`manifest unknown`:** wrong hash or tag suffix.
- **Container killed with no output:** raise Docker Desktop's memory limit.
- **Time:** each case takes minutes. Seconds means a pull or path error.

**Rules for large runs, with the reason:**

| Rule | Reason |
|---|---|
| One container per run, always `--rm` | No state leaks between runs |
| Never mount the workspace | A broken build cannot touch your files |
| Remove only images you pulled | Your own 186 images are kept |
| Re-run network failures, do not count them | A network outage looks exactly like a test failure (we saw this on 22 Nov, see Part 4) |

### 2.4 End state

- [x] A stratified sample of 47 cases was rerun from the original images: **47/47 reproduced** (recorded in classification v1.0).
- [x] The BUMP snapshot hash is recorded.

### 2.5 Ideal 2026 setup and alternatives

**Ideal:** run overnight from WSL, resumable, with the `-pre` check for every candidate and two reruns per candidate to expose flakiness.

**Alternative, smaller scope:** a seeded random sample (fixed seed, reported as sample-based). This is what we did for the rerun check (47 of 188), though the labels themselves cover all 188.

**Alternative, slow network:** download BUMP's archive once and `docker load` it; it needs about 250 GB.

---

## 3. Phase 3: Classify the 188 cases (RQ1)

### 3.1 Basic idea

BUMP labels 188 cases `TEST_FAILURE` but does not separate real behavior changes from linkage errors, namespace migrations, tooling failures and so on. **We decide case by case with written rules, check them with an independent second reviewer, and report the agreement honestly, including where it is weak.**

### 3.2 The labelling pipeline (what actually happened)

| Step | What | Result |
|---|---|---|
| 1 | Codex first review (provisional) | 64 behavioral, 124 non-behavioral |
| 2 | **Claude blind second review** (evidence only, labels frozen and hashed *before* comparing) | 56 behavioral, 132 non-behavioral |
| 3 | Factual corrections (Cases 9, 10, 12, 14, 17) and 11 targeted checks, including two single-change controls (Cases 30 and 69) | corrected provenance and counts |
| 4 | Rules approved by the researcher in `decision_rules.md` | settled the disagreements |
| 5 | Rerun check | 47/47 reproduced |
| 6 | Human review of Cases 1–20 by the researcher | 20/20 agree |

> 🔶 **Why two independent passes with the second one blind:** a single reviewer's labels cannot be checked. Freezing and hashing the second review before comparing prevents the second reviewer from being nudged by the first.

### 3.3 The decision rules that matter

| Rule | Decision | Why |
|---|---|---|
| R5 | SLF4J provider selection is **behavioral** | Same code, same classpath, a different logging implementation is chosen |
| R7 | A rejected configuration property is **behavioral** | Input that used to be accepted is now refused |
| R1 | Linkage or bytecode incompatibility is **non-behavioral** | 92 cases; it is a binary mismatch, not a behavior shift |
| R3 | javax to jakarta namespace migration is **non-behavioral** | 13 cases; a rename, not a behavior change |
| R8 | ANTLR generator/runtime format alignment is **non-behavioral** | 6 cases; a version skew inside one tool family |

### 3.4 Results (RQ1)

**56 behavioral cases from 18 of the 58 projects:**

| Category | Cases | What changed |
|---|---:|---|
| Provider or implementation selection | 36 | Library picks a different implementation (all `slf4j-api`) |
| Accepted input | 9 | Input once accepted is now rejected (dropwizard-sentry ×5, h2 ×2, json-smart ×2) |
| Default setting or policy | 6 | A default changed (mockito-core ×5, xstream ×1) |
| Exception type or condition | 2 | Different exception (commons-io, json) |
| Output format | 2 | Output differs (httpclient, jsoup) |
| Return value | 1 | Same call, different value (plexus-io) |

> 🔶 **Concentration warning (report it in the paper):** 36 of 56 (64%) are **one mechanism** (SLF4J 2.x ignoring a legacy binding) spread over 7 projects. Per-category comparisons in RQ4 must account for this. This is why our leakage control works at the *project-dependency* level and by *mechanism* (Part 3).

**Why the other 132 are non-behavioral:** R1 linkage 92, R3 javax/jakarta 13, R10 tooling 9, R6 removed binding class 6, R8 ANTLR 6, R4 framework generation 3, R13 packaging 1, R2 version skew 1.

### 3.5 Agreement (from `agreement_statistics.json`)

| Pair | Agreement | Cohen's κ |
|---|---|---|
| Codex original vs Claude blind | 95.7% | 0.902 |
| Human (Cases 1–20) vs final | 100% | n/a |

### 3.6 Limitations to report (do not hide these)

1. **Report only "Codex vs Claude blind" (95.7%, κ = 0.90) as inter-rater agreement.** "Claude blind vs final = 100%" is **not independent**: the approved rules matched Claude's blind leanings.
2. **The 8 disagreements** (Cases 49, 67, 69, 109, 112, 127, 140, 188) were settled by rules you approved, not by per-case human review. Case 69 is also backed by a control run.
3. **Human review covers Cases 1–20 only.** Cases 1–14 were recorded in the pilot; Cases 15–20 were recorded on 2026-11-20 from your statement.
4. **Both reviewers are AIs.** The `reviewer_2_label` column is empty. A human second rater for part of the set would strengthen RQ1 (still pending, see Part 6).

### 3.7 End state

- [x] `results/classification_v1.0/` frozen with `SHA256SUMS.txt`.
- [x] `behavioral_classification.csv` (`final_label` filled), `decision_rules.md`, `retrieval_exclusions.csv`, `evaluation_folds.csv`.
- [ ] Optional: a human second rater on a sample, with κ.

### 3.8 Ideal 2026 setup and alternatives

**Ideal (handbook):** two independent humans, blind, 30% overlap, adjudication file, κ ≥ 0.61. **What we did instead and why:** two independent AI passes plus partial human review, because a second human was not available. The trade-off is weaker evidence of reliability, which is why the limitations above are stated openly.

**Alternative, solo researcher:** intra-rater reliability: re-label a blinded 25% sample at least 7 days later and report it.

**Alternative, tooling:** a spreadsheet with a dropdown of the allowed labels prevents typos; Jamovi or JASP compute κ with a GUI.

---

## 4. Phase 4: Mine and validate reference fixes

### 4.1 Basic idea

To judge a repair tool we need to know **what a correct repair looks like for each case**. **We look for what the project's developers did, and we prove any fix we use by running it on the breaking image.** Where developers never fixed the problem, we write a fix ourselves and keep it in a separate group that is judged by tests only.

### 4.2 Prerequisites

Classification v1.0; full Git clones of the 18 projects in `fix_mining/repos/` (git-ignored; recorded by URL and commit in `fixes_v1.0/repo_snapshot.json`); GitHub REST API (unauthenticated, one call per PR).

> 🔶 **Treat the clones as untrusted data.** They are only read, never built on the host. **Windows tips:** clone with `-c core.longpaths=true`; avoid partial clones (they were far too slow) and read many files through one `git cat-file --batch` process rather than one git process per file.

### 4.3 Method (read-only mining), from `fix_mining/README.md`

1. **PR refs.** For all 56 cases, the head of `refs/pull/<n>/head` **is** the BUMP breaking commit. **The PR never contains the fix.**
2. **PR state.** **0 of 56 were merged**: 53 closed, 3 open (Cases 48, 70, 145).
3. **Version trace.** Starting at the merge-base with the default branch, walk every commit touching a `pom.xml` and find the first commit where the dependency reaches the breaking version.
4. **Failing tests** are read from our original logs.
5. **Catalogue.** Each project family is inspected by hand: status, fix type, commit.

### 4.4 What the developers did

| Status | Cases | Meaning |
|---|---:|---|
| FIXED (developer fix found) | 23 | A later commit adapted the project |
| UPSTREAM_RESOLVED_CANDIDATE | 3 | A later library release removed the problem (plexus-io 3.3.1; json-smart 2.4.10) |
| LANDED_MECHANISM_UNCLEAR | 2 | h2 (Cases 14, 114): later resolved to "library-resolved", since h2 2.2.220 alone makes all tests pass |
| NOT_ADOPTED (project active) | 12 | Project still pins the old version |
| NOT_ADOPTED_PROJECT_INACTIVE | 15 | Project abandoned |
| REPOSITORY_MIGRATED | 1 | gax-java (Case 113) |

**Fix types of the 23 developer fixes** (12 unique commits): client code adaptation (13), test adaptation (20), test expectation update (158, 181), configuration adaptation (28, 35, 39, 162, 166), companion dependency upgrade such as logback 1.2 to 1.3 with SLF4J 2 (2, 18, 132, 100, 148, 184), framework migration (12, 15, 27, 150, 159, 185, 186, 171).

> 🔶 **The developer patches are not minimal.** They were written against a later codebase. So we never use them as is; each is backported to a minimal version on the breaking image and verified.

### 4.5 How a fix is validated (`fix_mining/scripts/validate_fixes.py`)

For each case:

1. Build a minimal backport as a unified diff against the breaking commit's own files (`validation/backports/case<N>.patch`).
2. In a **fresh `--rm` container** of the breaking image, run `git apply --check`, then `git apply`. (The patch is passed through stdin; nothing is mounted.)
3. Run the original `mvn clean test -B` and record Maven's exit code directly.
4. For POM fixes, run `mvn dependency:tree` in the same container to prove the intended version is in place.

**The passing rule** (tightened 2026-11-21): a case passes only if **tests actually ran and every originally failing test class ran**. All results were rechecked with `recheck_results.py`: 0 failures.

> 🔶 **Why the rule was tightened:** a build that runs zero tests also reports success. Without this rule a patch that breaks the build in a way that skips tests would count as a repair.

### 4.6 Stories worth remembering (they explain our rules)

| Case | What happened | Lesson |
|---|---|---|
| **181** | The developer's regenerated expected file hard-coded their own machine path (`file:/Users/...`), so their fix failed elsewhere | We validated only the portable part (a whitespace change, 12 × `"> +\n"` to `">\n"`) with a derived regular expression |
| **pay-adminusers** (7 cases) | Developers migrated Dropwizard 2 to 3; a smaller fix exists: logback 1.3.5 under the existing Dropwizard 2.0.29 | We keep the minimal derived fix (7 DERIVED_MINIMAL_FIX cases) |
| **171** | The minimal logback fix fails (logback 1.3 removed `JMXConfigurator`, which Dropwizard 2.0 uses); our own Dropwizard 3 attempt failed at a Jetty version pin | The developer's full commit `f10bef101d` was replayed onto the breaking commit, with SLF4J kept at 2.0.0 and a snapshot dependency replaced by the released 6.0.0. Result 16/0/10 to 16/0/0 |
| **h2** (14, 114) | Mechanism looked unclear | Testing h2 2.2.220 alone proved it was the library, not the project's other changes |

### 4.7 Researcher-written fixes (a separate group)

28 cases have no validated developer fix. For them we wrote a fix and ran it the same way: **28 of 29 attempted passed** (Case 171's attempt failed, but Case 171 is covered by the replay above).

> 🔶 **Your rule, which the data files enforce.** Researcher-written fixes only show that a case **can be fixed**. They are **not reference answers**. For these cases a repair tool is judged **by tests alone**: the failing tests pass and nothing else breaks.

| Reference group | Cases | How a repair tool is judged |
|---|---:|---|
| DEVELOPER_FIX | 21 | Compare with the developer fix, plus tests |
| DERIVED_MINIMAL_FIX | 7 | Compare with the derived fix, plus tests |
| RESEARCHER_WRITTEN_ONLY | 28 | Tests only |

### 4.8 Freezing and verifying

`fix_mining/scripts/freeze_fixes_v1.py` produced `fix_mining/fixes_v1.0/` with `fix_index.csv` (one row per case: reference group, evaluation mode, patch path, patch SHA-256, validation verdict, test counts), the patches, and `SHA256SUMS.txt` (161 files).

**Verify the frozen set at any time:**

```bash
cd fix_mining/fixes_v1.0
sha256sum -c SHA256SUMS.txt        # every line should say OK
```

**Illustrative output:** `reference_fixes/case2.patch: OK`

- **Healthy:** every line `OK`.
- **`FAILED`:** a file changed after the freeze. Do not "fix" it; investigate what changed.
- **Many failures on Windows:** the checksum file contains CRLF line endings. Ours uses LF (rewritten with `newline="\n"`); if you regenerate it on Windows, keep LF.

### 4.9 End state

- [x] `fix_mining/fixes_v1.0/` frozen: `fix_index.csv`, `reference_fixes/`, `researcher_written_fixes/`, `SHA256SUMS.txt`.
- [x] **All 56 cases have a fix validated on their breaking image.**
- [x] Duplicate cases share one fix and stay together in the evaluation split (groups: {4, 23, 60, 121, 177}, {32, 54}, {65, 169}, {123, 135}, {163, 168}).

### 4.10 Known gaps (report these)

- Failing-test extraction is empty for Cases 14 and 114, and only `TestSuite` for 163 and 168.
- gax-java's successor repository (Case 113) was not mined.
- The validation was done by an AI (Claude), not by a human reviewer.
- The 28 researcher-written fixes are the author's own and could carry the author's bias; that is why they are never used as the correct answer.

### 4.11 Ideal 2026 setup and alternatives

**Ideal:** every validated fix reviewed by a second person; fixes minimal and public. **Alternative, quicker:** validate only the developer fixes, and leave the other cases as "tests only" with no written fix (we chose to write them so that every case is shown to be fixable).

---

## 5. Check yourself (active recall)

1. Why do we require the `-pre` image to be green?
2. Why can we not use the developers' landing patches directly as reference answers?
3. Why does "all tests passed" need the extra rule "every originally failing test class ran"?
4. Which agreement figure may be reported as inter-rater agreement, and which may not?
5. What may a researcher-written fix be used for, and what not?

<details><summary>Answers</summary>

1. It proves the failure comes from the update, not from the project already being broken.
2. They were written against later code and are often large (framework migrations), so they are not minimal and may not apply to the breaking commit.
3. A build that skips tests also reports success; the rule stops a patch that only breaks test discovery from counting as a repair.
4. Codex original vs Claude blind (95.7%, κ = 0.90) may be reported; Claude blind vs final (100%) may not, because the rules were approved to match it.
5. To show a case can be fixed, and to judge a tool by tests alone; never as the correct answer to compare against.
</details>

---

**Next: Part 3** covers the knowledge base, the three leakage levels, the 15-test leakage gate, and the hybrid retrieval with its relevance gate (the Phase 5 work, with its real evaluation numbers). Say **Continue** to receive it.
