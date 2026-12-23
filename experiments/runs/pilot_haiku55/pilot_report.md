# Claude Haiku 5.5 five-case pilot

Status: complete. All ten planned trials have terminal checker verdicts and saved evidence. The separate Gemini pilot remains incomplete.

## Configuration

Cases 13, 1, 70, 20 and 163, one trial under A and one under D. The requested and served model was `claude-haiku-5-5`, with high effort, adaptive thinking and a 16,000-token output limit. Server-side model fallback was disabled. The budget was $5 at $0.10 per million input tokens and $0.50 per million output tokens, with five-minute cache creation/read pricing accounted for. The RAG configuration was L2, gated RRF, top three, and frozen KB v1.0.

## Results

| Case | A checker | A hidden | D checker | D hidden | D attempts |
|---|---|---|---|---|---:|
| 13 | REPAIRED | PASS | REPAIRED | PASS | 1 |
| 1 | NOT_REPAIRED | Not applicable | REPAIRED | Not applicable | 1 |
| 70 | REPAIRED | FAIL | REPAIRED | FAIL | 1 |
| 20 | REPAIRED | FAIL | REPAIRED | FAIL | 1 |
| 163 | REPAIRED | PASS | REPAIRED | PASS | 5 |

A achieved four checker-accepted repairs (80%), and D achieved five (100%), or nine of ten overall. The protocol's hidden-test-screened rates are three of five for A (60%) and four of five for D (80%). Case 70's non-string-input test is report-only, as previously decided. Both Case 20 fixes changed only test code and failed all four hidden settings-reader tests. Their original checker acceptance is preserved, and the hidden-test-screened metric counts them as failures. Case 1 has no additional hidden test. Four of eight executed hidden-test suites passed.

Case 1 A proposed a Logback upgrade, but its unified diff was corrupt; Git rejected it. D proposed a valid patch and passed. Case 163 A upgraded json-smart from 2.4.9 to 2.5.2 and passed 617 reported tests and the hidden differential test. Case 163 D attempted an unavailable parser constant twice, had one response whose 16,000-token budget ran out before a patch was produced, and tried a permissive parser fallback that still failed two project tests. The fifth attempt upgraded json-smart to 2.5.2 and passed all 617 tests and the hidden differential test. All attempts and feedback are preserved.

The D retriever provided examples for Cases 1 and 13, and returned no examples for 70, 20 and 163. D includes file access and retries as well as RAG, so this pilot does not isolate either factor. The five-case paired McNemar p-value was 1.0; the small sample cannot establish a statistically reliable advantage.

## Cost and runtime

| Measure | Value |
|---|---:|
| Completed trials | 10/10 |
| Recorded model calls | 14 |
| Input tokens (including cache) | 206,938 |
| Output tokens (including reasoning) | 58,494 |
| Total tokens | 265,432 |
| Cache read tokens (subset of input) | 2,488 |
| Cache creation tokens (subset of input) | 6,058 |
| Estimated API cost | $0.049868 |
| Sum of repair-pipeline elapsed times | 9,663 seconds |

The cost is estimated from reported usage and configured rates; actual account billing was not queried. Claude reports reasoning within output tokens, so its separate thinking-token counter is zero by representation. Elapsed pipeline time includes model calls and checker execution but excludes the subsequent hidden-test runs. Case 163 D alone accounted for 7,656 seconds, so timing was highly uneven. At the observed average estimated cost per model call, 1,344 calls would cost around $4.79. This is a rough budget indication because the main case mix and attempt counts differ.

## Evidence and interpretation

`trials.jsonl` holds the original trial ledger. `summary.json` and `summary.md` contain the generated statistics. The per-case records, prompts, responses, generated patches, checker logs and hidden-test results remain in their respective run folders. The pilot supports using Haiku for further evaluation given its observed low cost and successful end-to-end runs. The model for the main experiment remains a research decision. Keep the pilot outside the main 672-trial dataset. The pending independent human reviews are still required for publication-quality semantic correctness claims.
