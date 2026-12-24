# Main experiment batches

The researcher selected Claude Haiku 5.5 following the completed five-case pilot. The main experiment has 56 behavioral cases, four conditions and three trials per condition, totaling 672 trials. The cases are ordered by their BUMP case numbers and divided into seven eight-case batches. Each case completes all 12 planned trials before the next case in its batch.

| Batch | Behavioral case numbers | Planned trials | Cumulative trials |
|---|---|---:|---:|
| 1 | 1, 2, 5, 9, 12, 13, 14, 15 | 96 | 96 |
| 2 | 18, 20, 22, 24, 27, 28, 31, 35 | 96 | 192 |
| 3 | 38, 39, 48, 52, 53, 56, 59, 70 | 96 | 288 |
| 4 | 76, 78, 89, 90, 98, 100, 113, 114 | 96 | 384 |
| 5 | 117, 132, 134, 142, 144, 145, 147, 148 | 96 | 480 |
| 6 | 150, 151, 153, 155, 156, 158, 159, 162 | 96 | 576 |
| 7 | 163, 166, 168, 171, 181, 184, 185, 186 | 96 | 672 |

Use one run label, `main_haiku55`, with `--cases all --conditions A,B,C,D --trials 3 --provider claude --model claude-haiku-5-5 --effort high`. Select the batch by passing `--batch 1` through `--batch 7`. The full run configuration remains fixed and the ledger includes all 672 planned trials, even while individual batches run. The cost calculation uses the configured rates for the Haiku pilot, subject to confirmation before starting the paid run. Pass the agreed cumulative `--max-cost` budget, as the runner includes costs from previous batches and interrupted attempts. After each batch, review completed trial counts and evidence, aggregate the cumulative results, and investigate any outstanding infrastructure or hidden-test errors. A comparison across conditions uses only cases with all planned usable trials. Keep the pilot data separate from the main experiment.

At completion, verify 56 unique cases, 672 unique planned trial keys, a single served model and the frozen KB fingerprint. The final analysis includes patch review, hidden-test-screened success rates, paired statistics and per-mechanism results. Human review remains pending.

## Scheduling change under the 24-hour deadline

Batch 1 stopped after 90 of 96 trials. Case 15 had six completed trials and six pending trials when the researcher requested that Batch 2 go ahead. Case 15 is the ARM-only case, and each check runs under emulation on the current host. Its trial results remain in the shared ledger, and its six missing outcomes remain pending. The case cannot enter a complete-case comparison until all 12 trials are available. Report it separately if the experiment ends before then, with the reason it was deferred and the number of complete cases analyzed.

## One-trial evaluation under the reporting deadline

After Batch 4, the main ledger contained 378 of 672 planned trials, with 31 cases eligible for the three-trial paired comparison. To evaluate more cases before the reporting deadline, start a separate run, `main_haiku55_deadline_one_trial`, for the 24 cases originally scheduled in Batches 5–7. Process them in the same case order, using one trial per condition and completing all four conditions for a case before moving on. The new run has 96 planned trial slots. It uses the same Haiku model, effort, knowledge base, retrieval rules, attempt limits, checker, and additional behavior tests.

Report this as a secondary, single-trial comparison. Include a case in that comparison once all four conditions have usable first-trial outcomes. When including earlier cases, use their first trial under each condition by the same rule. Report the case count and cut-off for both comparisons, and preserve their separate ledgers. The single-trial results do not fill the missing trial slots in the original three-trial protocol.

The researcher then chose to resume the original three-trial protocol. The separate run stopped on 24 December 2026 with seven definite results, including all four conditions for Case 117 and three conditions for Case 132. Continue the original `main_haiku55` run from Batch 5 and keep those seven observations in the separate ledger. Account for the separate run's recorded API spend when applying the shared budget cap.
