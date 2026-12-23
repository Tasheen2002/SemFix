# Phase 1 preparation record — 2026-12-21

## 1. Dataset and coverage evidence

All 10 files in the frozen classification manifest and all 161 files in the frozen repair manifest matched their recorded SHA-256 checksums. The KB fingerprint also matched. Classification remains 56 behavioral and 132 non-behavioral (188 total).

The original three-version coverage records contain 168 runs. Of these, 153 have no recorded problems, 14 have library/bytecode identity warnings and one has a failing PRE test. The following is a supplemental investigation; original records and reports remain available.

| Cases | Finding | Handling for analysis |
|---|---|---|
| 12, 15, 27, 150, 159, 185, 186 | All belong to `alphagov/pay-adminusers`. Each BREAKING log warns about `FormattingTuple`, `MessageFormatter` and `MarkerIgnoringBase`. Each FIXED log warns about `NamedLoggerBase` and `MarkerIgnoringBase`. These are SLF4J helper classes. The saved data establishes the mismatch but does not identify the exact runtime bytecode source. | Treat library coverage for the affected 14 runs as unavailable, using JSON null rather than zero in the supplemental results. Project coverage and build/test outcomes are retained. The repair verdicts still have independent logger-provider evidence. |
| 52 | Both previously saved PRE attempts failed `BigNumberPropertyParameterTypesTest.shrinkingBigDecimalStraddlingZero` (the recorded values were 225 and 269340, exceeding the limit of 10). The actual update-induced failure is `CompositeGeneratorTest.shrinkingChoosesAComponentCapableOfShrinkingTheValue`, a separate test, confirmed by the saved mock-maker control. The historical uninstrumented PRE passed. | Fresh PRE coverage run on 21 December completed with 1,114 reported tests, 21 skips, 0 failures, 0 errors, Maven exit 0, and no coverage warnings. Preserve the failed PRE attempts and use the clean rerun for the updated coverage comparison. |

Fresh artifacts are in `coverage/preparation_reruns/case52/PRE/`. The supplemental `coverage/preparation_reruns/version_diff.json` contains the updated Case 52 comparison and the seven cases with unavailable library coverage. It contains all three variants for those eight cases. Use it in preference to the original analysis for those cases; the remaining 48 cases continue to use `coverage/version_diff.json`.

Reproduce the supplemental comparison without modifying the original records:

```powershell
.venv/Scripts/python.exe -I coverage/scripts/version_diff.py . --cases 12,15,27,52,150,159,185,186 --reruns coverage/preparation_reruns --out coverage/preparation_reruns/version_diff.json
```

## 2. Human review status

- `coverage/human_check_sheet.csv`: 62 judgments with source evidence and prior AI reviews. Human responses remain blank. The human reviewer enters `agree (Y/N)` and `reviewer comment`.
- `audit_claude_review/verification_plan/independent_review_sample.csv`: new label-blind sheet with the existing stratified sample of 47 cases and direct raw PRE/BREAKING log paths. All 94 paths exist. A human independent of the earlier AI labels records the label using the frozen `results/classification_v1.0/decision_rules.md`, confidence, reason, name and date. The sheet deliberately omits AI classifications and proposed causes. Compare to the frozen labels only after the reviewer finishes.
- The 20 historical researcher reviews still stand. No human reviews were added by the AI during this preparation.

## 3. Experiment design and readiness

The main protocol is recorded in `experiment_protocol.md`. It includes dated hypotheses, conditions, three trials, retrieval and guard settings, the selected model, the pilot cases, statistical comparisons and coverage-aware review criteria. Two exploratory model runs predate the hypotheses; these are disclosed and excluded from the main study.

The existing API key successfully listed `models/gemini-4-hydrogen` on 21 December, returning API model version `3.0`, input limit 1,048,576, output limit 65,536 and thinking support. No repair-generation request was sent. The [official price list](https://aistudio.google.com/docs/pricing#gemini-4-hydrogen) confirmed standard paid input and output rates of $1.50 and $7.50 per million tokens, respectively, including thinking in output. The account-specific billing tier, available credits and daily quota still need confirmation on the [AI Studio rate limits dashboard](https://aistudio.google.com/rate-limit) before paid execution. Recalculate costs from the pilot.

The offline RAG check pinned the cached embedding model revision and reproduced the previous document vectors byte for byte. The Case 13 gated retrieval still returned 132, 1 and 184 in the same order. The direct retrieval CLI now works with Python isolated mode.

Experiment runner safeguards added during preparation:

- An existing run label cannot silently change cases, conditions, trial count, provider, model, thinking, prices or hidden-test policy.
- Infrastructure failures and unfinished observations are excluded from repair outcomes. Paired analysis requires all planned usable trials in all planned conditions.
- A repaired trial with a missing applicable hidden-test result does not count toward the hidden-test-screened success rate, except the existing report-only Case 70 policy. The original checker acceptance is still recorded.

The four conditions passed a prompt-only preflight on Case 13 (`experiments/runs/phase1_preflight_20261221/trials.jsonl`). A and C retrieved no example; B and D retrieved Cases 132, 1 and 184. The aggregate command correctly produced no repair statistics from dry-run records. Changing the trial count under the same label was rejected. Cost of generation in this preflight was $0. The full Python test suite passed 70/70, including the new partial-trial and missing-hidden-result regression tests.

## 4. Completion status

Technical preparation is ready for the separate five-case pilot. Remaining human work consists of the 62 coverage judgments and the independent 47-case classification sample. The 14 library coverage warnings are accounted for conservatively; their underlying runtime class identity has not been resolved. Their measurements are unavailable for quantitative library-coverage claims. The original data, frozen repairs and KB remain preserved. The next phase is live repair generation during the pilot, after confirming account capacity and budget.
