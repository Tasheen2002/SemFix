# Experiments: the 2x2 design (A, B, C, D) x n trials

| Condition | RAG examples | Attempts | Can ask for files (READ_FILE) |
|---|---|---|---|
| A | no | 1 | no |
| B | yes | 1 | no |
| C | no | 5 | yes |
| D | yes | 5 | yes |

## Scripts

| Script | What it does |
|---|---|
| `run_experiment.py` | Runs `pipeline/scripts/repair.py` once per (case, condition, trial) and writes one row per trial to `runs/<label>/trials.jsonl`. |
| `aggregate.py` | Reads `trials.jsonl` and writes `summary.json` and `summary.md`: BSR (majority, any-pass, mean), REF, attempts, tokens, cost, results per mechanism, and paired tests (Cochran's Q, McNemar exact, Wilcoxon, Holm). |

## Safety rules built in

- **Case-major order.** Every condition and trial of a case is finished before the next case starts. If the run stops, every finished case has all its conditions, so the paired tests stay valid.
- **Resume, no double payment.** Re-running the same command skips finished trials. Redone on resume:
  - `LLM_ERROR`;
  - `AWAITING_MANUAL_RESPONSE`;
  - `DRY_RUN`;
  - `INCONCLUSIVE` (Docker problem), once only. The first record is kept as `case<N>.inconclusive1.json`.
- **Budget.** `--max-cost` stops after the current case. Prices come only from `--price-in` and `--price-out` (USD per 1M tokens). Thinking tokens are counted as output.
- **The KB fingerprint and the model actually served are stored in every row.** The summary warns if a run mixes KB versions.

## Run

```
# free check (no LLM, no Docker): builds the prompts only
python -I experiments/run_experiment.py . --label dry --conditions A,B,C,D --cases 13 --provider manual --dry-run

# pilot (paid or free-tier: only with the researcher's go-ahead)
python -I experiments/run_experiment.py . --label pilot --conditions A,D --cases 13,1,70,20,163 --trials 1 \
    --provider gemini --model gemini-4-hydrogen --thinking high --price-in 1.50 --price-out 7.50 --max-cost 5
python -I experiments/aggregate.py . --label pilot
```

Tests: `.venv/Scripts/python -m pytest tests/test_experiment.py -q`

## Hidden tests (the "verified" level)

When a patch is REPAIRED in a case that has hidden tests (13, 14, 20, 53, 70, 114, 163, 168, 181), the runner also runs them on that patch in Docker. They cost nothing and are never shown to the LLM.

- `hidden` in the trial row holds the result: `PASS`, `FAIL` or `NOT_RUN`. `verified` is true only for a repaired trial whose hidden tests did not fail; it is empty for `NOT_RUN`.
- The summary reports **Verified BSR** next to BSR. For cases with applicable hidden tests, a `NOT_RUN` trial does not count as verified. Report `hidden_not_run` in `summary.json`. For cases without hidden tests, this measure rests on the harness only and needs the planned blind patch review.
- **Case 70:** its own frozen fix fails the hidden test, which uses input the server is not documented to send. Decided 2026-12-15: it is run and reported, but it does not change Verified BSR (`HIDDEN_REPORTED_ONLY` in `aggregate.py`).
- `--no-hidden` skips the hidden tests.
- The developer fix for Case 20 is rejected and the corrected fix accepted (checked end to end on 2026-12-10). Not yet tried on a real LLM patch.
