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
    --provider gemini --model <id> --price-in X --price-out Y --max-cost 5
python -I experiments/aggregate.py . --label pilot
```

Tests: `.venv/Scripts/python -m pytest tests/test_experiment.py -q`

## Not yet included

- **Hidden tests.** The hidden tests in `coverage/hidden_tests/` (Cases 13, 20, 70) are not yet run on LLM patches. They would form the "verified" level above the harness verdict.
