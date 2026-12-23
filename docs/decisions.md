# Decisions before the main experiment

**Date:** 2026-12-15. The researcher asked the AI assistant (Claude) to make these decisions. They predate the planned main experiment. Two exploratory Gemini repair runs (Cases 1 and 13, condition D) were recorded on 2026-12-01 and committed on 2026-12-09, so these decisions follow earlier model exposure. See `experiment_protocol.md` for the main experiment plan.

| # | Question | Decision | Reason |
|---|---|---|---|
| 1 | Cases 20 and 70 have corrected fixes. Do they replace the frozen ones? | No. Fixes v1.0 stay as they are, and the corrected fixes are reported separately. | Case 20's fix is what the developers really did, and that it is incomplete is a finding. The knowledge base was also built from v1.0. |
| 2 | Does Case 70's hidden test count in Verified BSR? | No. It is run and reported, but not counted. | It sends a value that is not text. GeoServer [documents these values](https://docs-archive.geoserver.org/stable/en/user/rest/api/accesscontrol.html) only as text. |
| 3 | Which model? | `gemini-4-hydrogen` with thinking level `high`, for every condition. | It is a stable model with a free tier for the pilot, and no shutdown date is announced. `high` is its default level; setting it explicitly keeps it fixed. |
| 4 | How many trials? | 3 per case and condition, as the handbook says. | Gemini 4 models [ignore the temperature setting](https://ai.google.dev/gemini-api/docs/whats-new-gemini-4-hydrogen), so repeated runs can differ. |

Hidden tests of the other 8 cases count in Verified BSR.

## Model selection after the Haiku pilot

The researcher selected `claude-haiku-5-5` for all main-experiment conditions. This supersedes the earlier Gemini model and pricing plan below, which is retained as historical context. Use high effort, adaptive thinking, a 16,000-token output limit and disabled model fallback, as in the completed Haiku pilot. The pilot completed 10/10 trials and 14 model calls at an estimated $0.049868. The main run is divided into seven eight-case batches, using one label and a single 672-trial ledger. Confirm the main-run budget before paid execution. See `main_experiment_batches.md` and `experiments/runs/pilot_haiku55/pilot_report.md`.

## Expected cost of the main run

Price on 2026-12-15: $1.50 per million input tokens and $7.50 per million output tokens, thinking included ([price list](https://ai.google.dev/gemini-api/docs/pricing)).

| Part | Tokens | Cost |
|---|---:|---:|
| Input | 14.2 million | $21 |
| Answers | 2.0 million | $15 |
| Thinking | not known yet | not known yet |

The total is therefore **at least $36**. The token counts come from `workflow_alignment.md` §4. The pilot will measure the thinking tokens; the full cost should be worked out again before the main run.

## Consequences for the paper

- Do not write that the model ran at temperature 0. The setting is sent, but the model ignores it.
- Report the model name that the API returns. It is stored in every result row.
- Free-tier use is limited per day, so the pilot may have to stop and resume.
