# Coverage deep check of the 56 frozen fixes

**Question.** A fix makes every test pass. Is the breakage really fixed everywhere, or only where a test looks?

**Status (2026-12-09):** all four steps done for all 56 cases, plus a second independent search and 4 hidden tests. AI review (Claude); the judgements need a human check (`human_check_sheet.csv`).

## Method

| Step | Script | What it does |
|---|---|---|
| 1. Affected sites | `scripts/affected_sites.py` | `git grep` at the BREAKING commit for the API whose behaviour changed (pattern per project-dependency group, written down with its reason). Marks main/test, and whether the frozen fix edits the site. |
| 1b. Site review | `site_review.json` | Per-site judgement for main-code sites of LOCAL / TEST_ONLY fixes: `fixed`, `not_affected`, `accepted_new_behaviour`, `affected_unfixed`, `unclear`. |
| 2. Coverage | `scripts/run_coverage.py` | Fresh `--rm` BREAKING container, frozen fix applied, the case's test command with the JaCoCo 0.8.12 agent on every JVM (`JAVA_TOOL_OPTIONS`, project packages only). Report returned in the log; workspace never mounted; pulled images removed. |
| 3–4. Mechanism + verdict | `scripts/analyze.py` | Mechanism evidence (SLF4J NOP fallback lines before/after; resolved version; MockMaker module), site coverage, verdict per case. |

**Fix scopes:**
- **global:** the version/provider/setting changes for the whole program;
- **module:** applies to one Maven module only;
- **local:** edits specific lines;
- **test_only:** edits only tests or expected outputs.

## Result

| Verdict | Cases |
|---|---|
| VERIFIED_GLOBAL | 41 (36 SLF4J: 0 NOP-fallback lines after the fix, 3–183 before; h2, plexus-io, json-smart: fixed by the resolved version) |
| VERIFIED_MODULE | 5 (Mockito: MockMaker file in the module of the failing tests) |
| VERIFIED_LOCAL | 8 (pay-cardid ×5: the only config file with the property is fixed; sardine, sparql-anything: new message/output format accepted by the developers; **Case 13**: the hidden test shows the second `FileUtils` call gives the same observable result before and after the update) |
| PARTIALLY_VERIFIED | 1: **Case 70** (3 `getString(key)` calls in `SecurityCommands`: the hidden test shows they still fail for non-string values after the fix; whether GeoServer ever sends such values is not documented) |
| PRODUCTION_STILL_AFFECTED | 1: **Case 20** (chainsaw). The developer fix adds `allowTypes` in the test only; 5 main-code XStream readers (preferences, tabs, MRU list, log panel) still have no `allowTypes`, so XStream ≥ 1.4.18 rejects them. Not fixed at the project's HEAD either. |

## Files

| File | Contents |
|---|---|
| `affected_sites.json`, `affected_sites_summary.csv` | Step 1 |
| `site_review.json` | Step 1b |
| `runs/case<N>.{log,json,jacoco.xml}` | Step 2 |
| `deep_check.json`, `deep_check_summary.csv` | Steps 3–4 |
| `tools/` | JaCoCo agent and CLI 0.8.12 (SHA-1 verified against Maven Central) |

## Run

```
python -I coverage/scripts/affected_sites.py .
python -I coverage/scripts/run_coverage.py . --cases all      # Docker; about the time of a harness batch
python -I coverage/scripts/analyze.py .
```

## Coverage run (step 2)

- **Test counts match the harness in 56/56 cases.** The coverage run reproduces the validated fixes.
- **pdb (Cases 2, 18, 132):** 28 test errors in the coverage run only (`ArrayIndexOutOfBoundsException` inside test code). This is a known clash between JaCoCo instrumentation and run-time class rewriting by the project's mocking library, not a fix failure: the harness ran the same fixes with 0 errors. Their coverage numbers are less reliable; their verdict rests on the SLF4J mechanism check.
- **The image pulled for each case was removed after the run** (0 BUMP images left).

| Case | What coverage adds |
|---|---|
| **20** (chainsaw) | The project has **5 tests** and **2 %** line coverage. **None of the 12 main-code XStream sites is executed by any test.** Nothing in the test suite could detect that the application still rejects its settings files. |
| 70 (geoserver-shell) | All 10 `getString` sites are executed (91 % project coverage), but only with string values; the 3 `getString(key)` sites stay `unclear`. |
| 13 (cucumber-reporting) | Both `FileUtils` sites are executed (98 % coverage), but the second only with valid input; it stays `unclear`. |
| 158 (sardine) | 22 % project coverage; the message site is covered, the 2 `catch` sites are not. The new message format was accepted by the developers. |
| 163, 168 (btrplace) | 1 of 2 JSON parser sites is executed. The fix is the library version, so both are fixed. |
| 171 (dropwizard-pac4j) | Only 4 of the 29 main-code lines the developer migration adds are executed. |
| SLF4J (36) | 0 NOP-fallback lines in every fixed run. Logger call sites executed: e.g. recheck 46/55, pay-adminusers 27/30; the fix is program-wide, so the unexecuted sites are fixed as well. |

## Hidden tests (2026-12-08)

Written by the researchers (Claude) in `hidden_tests/case<N>/`; **never shown to a repair tool**. Each one runs on the PRE image, the BREAKING image, and the BREAKING image + frozen fix (`scripts/run_hidden_tests.py`, fresh `--rm` containers, pulled images removed). Results are in `hidden_tests/results.json`.

| Case | Hidden test | PRE | BREAKING | FIXED | Meaning |
|---|---|---|---|---|---|
| **20** | Save the recent-files list as the app does, load it with the app's own loader | pass | **fail** (`ForbiddenClassException`) | **fail** | **Confirmed: the developer fix leaves the application broken.** All tests pass anyway. |
| 70 | ACL layer rules with a non-string value | pass | **fail** (`is not a string`) | **fail** | The fix is incomplete for such input; the project's fixture and the API use strings, so this is an edge case. |
| 13 | A directory blocks a static resource file | pass | pass | pass | Not affected: the exception type changes (IOException → IllegalArgumentException), but `generateReports()` catches both and writes the error page. |

| 181 | `fx:String.removeTags` (`Jsoup.clean`), which no project test calls; differential test over 10 typical inputs | pass | pass | pass | Not affected: all 10 outputs identical to PRE. |

## Second search (2026-12-09)

`scripts/second_search.py` checks step 1 in a different way: instead of the per-group pattern, it lists **every main-code line that uses the updated library** (imports, full class names, uses of imported classes; config files for dropwizard-sentry) and compares them with the step-1 sites. Judgements: `second_search_review.json`.

- **No step-1 site was missed by the second search.** Every file step 1 found, this search found too.
- **One affected site was missing from step 1:** Case 20, `LogPanel.java:1966` loads the saved panel settings with `createObjectInputStream` (step 1 searched only `fromXML`). The pattern was extended; Case 20 now has **6** unfixed main-code readers. Verdicts unchanged (41/5/8/1/1).
- **One untested function found:** Case 181 `removeTags`. Checked with a new hidden test (above): not affected.
- **Global cases** (41) are not judged line by line: the fix changes the library for the whole program.
- **Hidden tests not added** for pay-cardid (the failing tests already load the only config file), Mockito (test-only library), sardine (new message accepted by the developers).

## Human check

`human_check_sheet.csv` (`scripts/make_check_sheet.py`): 62 rows, one per judgement the AI made by reading code (sites, second-search lines, verdicts of the 15 non-global cases), with the evidence. A researcher fills in `agree (Y/N)` and a comment. **Not done yet.**

**Use in the experiment:**
- these tests can be run on every LLM patch for these cases, as a "verified" level above the harness verdict;
- an LLM patch that passes the harness but fails the Case 20 hidden test is plausible but not correct.
