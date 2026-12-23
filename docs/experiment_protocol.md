# Main experiment protocol

Prepared 2026-12-21, before the five-case pilot and main experiment. The two exploratory Gemini runs from 2026-12-01 (Cases 1 and 13, condition D) were already known. The hypotheses below are therefore prospective for the main experiment only.

## Research questions and predictions

| Question | Prediction to test | Evidence |
|---|---|---|
| RQ1 | Behavioral failures are a minority of selected test failures because linkage and environment failures also appear in BUMP. This is an interpretation of the completed classification, recorded retrospectively. | All 188 final labels, review agreement, rule-based adjudication, reproduction evidence. |
| RQ2 | Relevant repair examples improve the proportion of successfully repaired cases, particularly where the KB contains a same-mechanism example. | B versus A and D versus C, separately for cases with and without a same-mechanism example under L2. |
| RQ3 | Feedback and additional attempts improve repair outcomes, with higher time and token use. | C versus A and D versus B. File requests are part of the multi-attempt workflow, so these comparisons estimate its combined effect. |
| RQ4 | Repair success varies by mechanism. Repeated provider-selection problems are likely easier than heterogeneous changes requiring project-specific understanding. | Success rates, failure modes, and review outcomes by mechanism and project-dependency group. |

## Fixed design

- Cases: all 56 behavioral cases in final classification v1.0. Keep all case IDs, including duplicates, and report a descriptive duplicate-collapsed and project-dependency-group analysis alongside the primary case-level results.
- Selected main model: `claude-haiku-5-5`, high effort, adaptive thinking, 16,000-token output limit and server-side fallback disabled, as authorized by the researcher following the completed Haiku pilot. Record the actual served identifier and token counters. Preserve the Gemini and Haiku pilot records outside the main results.
- Conditions: A one attempt without RAG; B one attempt with RAG; C up to five attempts, feedback and READ_FILE without RAG; D up to five attempts, feedback and READ_FILE with RAG. A file request consumes one attempt. Three trials per case and condition, for 672 planned trials. Stop a trial early when the checker accepts a patch.
- RAG: frozen `kb-v1.0`, SHA-256 `1324fe90a511ed2e5f1e2fa66945f2f15b78095a69f5ee5e1ab2bbcbed518c00`; L2 primary, top 3, RRF with the existing relevance gate (cosine >= 0.5 or lexical >= 50). Pin `sentence-transformers/all-MiniLM-L6-v2` at revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`; rebuilding with this revision reproduced the existing document-vector file byte for byte. Include AI-authored study repairs with author tags in the primary setting. Record their inclusion; if resources allow, rerun a prespecified subset without them and under L1/L3 as sensitivity analyses. The two inaccurate json-smart rationales remain documented in `limitations.md`.
- Checker: v2.3; apply patch, successful build, fix target tests, preserve PRE-passing tests, retain the update. Permit build and test changes, flag them for review. Run available hidden tests independently; the Case 70 edge test is reported separately per the 15 December decision. Corrected references for Cases 20 and 70 are kept separately from v1.0.
- Pilot: cases 13, 1, 70, 20, 163 under A and D, one trial each (10 trials). Use a distinct label and review token use, patch application, Docker execution, hidden tests and cost. Do not pool pilot results with the main trials. The model and budget are checked against actual provider information before using paid calls.

## Main run in seven batches

Use ascending behavioral case number. Each batch contains eight cases, each with four conditions and three independent trials, so 96 planned trials per batch and 672 overall. Use the same run label and `--cases all` throughout, changing only `--batch 1` through `--batch 7`. This preserves one ledger and the full planned case set; completed trials are resumed rather than repeated. Inspect trial completeness, hidden-test evidence, API model identifiers, cost and infrastructure errors after each batch. The batch plan is recorded in `main_experiment_batches.md`.

## Analysis

Primary outcome is the majority of three checker-accepted trials for each case and condition. Report any-pass, mean trial success, class-level REF, attempts, input/output/thinking tokens, cost and time. Preserve terminal infrastructure outcomes separately; exclude incomplete cases from paired comparisons until all planned usable trials are available. Report missing observations, case counts and hidden tests that could not run. The hidden-test-screened repair rate is a lower bound for cases with a missing hidden result and rests on the original harness for cases without extra tests. Blind code review is required to support claims about semantic correctness.

Compare the five planned pairs B-A, C-A, D-B, D-C and D-A with paired exact McNemar tests for majority success and paired Wilcoxon tests for REF, report effect sizes and Holm-adjusted p-values within each outcome family. Cochran's Q provides the overall comparison. Interpret case-level tests cautiously because the 56 cases form 18 project-dependency groups and 36 cases share the SLF4J mechanism. Report the six behavioral categories and per-mechanism and group outcomes; do not generalize the 29.8% classification fraction to all dependency updates.

## Review and release

The 47-case independent classification sheet provides raw PRE/BREAKING logs without the AI labels. A separate human reviewer should record labels and reasons before comparing them to the frozen labels; the existing 20 researcher reviews remain recorded as historical evidence. The 62 coverage judgments have a separate evidence sheet. An AI cannot sign the human fields. Record disagreements and resolve any rule application issues transparently before publication. For live repairs, use anonymous patch IDs for review with the case, expected behavior and source evidence, leaving condition, model response and checker outcome hidden from the reviewer where feasible. Preserve original verdicts and reviewer disagreements.
