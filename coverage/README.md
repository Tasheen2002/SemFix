# Coverage deep check of the 56 frozen fixes

**Question.** A fix makes every test pass. Is the breakage really fixed everywhere, or only where a test looks?

**Status (2026-12-09):** all four steps done for all 56 cases, plus two further independent searches and hidden tests for 9 cases. AI review (Claude); the judgements need a human check (`human_check_sheet.csv`).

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
| PRODUCTION_STILL_AFFECTED | 1: **Case 20** (chainsaw). The developer fix adds `allowTypes` in the test only; 5 main-code XStream readers (preferences, tabs, MRU list ×2, log panel) still have no `allowTypes`, so XStream ≥ 1.4.18 rejects them. Not fixed at the project's HEAD either. |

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
- **pdb (Cases 2, 18, 132): solved 2026-12-10.** The first run had 28 test errors each: JMockit cannot parse the dynamic constant that JaCoCo ≥ 0.8.3 adds to classes. With the JaCoCo 0.8.2 agent the runs have 0 errors and 291 tests, as in the harness.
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
- **One affected site was missing from step 1:** Case 20, `LogPanel.java:1966` loads the saved panel settings with `createObjectInputStream` (step 1 searched only `fromXML`). The pattern was extended; Case 20 has **5** unfixed main-code readers (first reported as 6: the `LogPanel` builder was counted as well as its reader). Verdicts unchanged (41/5/8/1/1).
- **One untested function found:** Case 181 `removeTags`. Checked with a new hidden test (above): not affected.
- **Global cases** (41) are not judged line by line: the fix changes the library for the whole program.
- **Hidden tests not added** for pay-cardid (the failing tests already load the only config file), Mockito (test-only library), sardine (new message accepted by the developers).

## Human check

`human_check_sheet.csv` (`scripts/make_check_sheet.py`): 62 rows, one per judgement the AI made by reading code (sites, second-search lines, verdicts of the 15 non-global cases), with the evidence. A researcher fills in `agree (Y/N)` and a comment. **Not done yet.** The columns "second AI check (not human)" and "second AI note" hold a second check by the same AI (2026-12-15, `second_ai_check.json`): five rows changed from `unclear` to `not_affected`, one note was corrected, and no case verdict changed.

## Additions (2026-12-10)

**Corrected fixes (proposals; the frozen fixes v1.0 and KB are unchanged)** in `corrected_fixes/`:

| Case | Change | Project tests (harness) | Hidden tests |
|---|---|---|---|
| 20 | developer's test change + allowed types in all 5 main-code readers | REPAIRED (5 tests) | 4 of 4 pass (the developer fix: 0 of 4). They exercise 4 of the 5 readers; the fifth (`MRUFileList`, from a `Reader`) has the same change. |
| 70 | frozen fix + `get(key)` at the 3 `getString(key)` sites | REPAIRED (205 tests) | pass |

In Case 20 the preferences and tab loaders also delete the user's settings file when loading fails.

**New hidden tests:**

| Case | Test | PRE | BREAKING | FIXED |
|---|---|---|---|---|
| 14, 114 (h2) | store and reload 2 M and 9 M characters | pass | **fail** | pass |
| 53 (plexus-io) | archive unusual symlink shapes (differential) | reference | **7 of 7 differ** | 0 differ |
| 163, 168 (json-smart) | JSON with many sibling elements (differential) | reference | **5 of 24 differ** | 0 differ |
| 20 | preferences, tab and log-panel settings can be loaded | pass | **fail** | **fail** |

json-smart: 2.4.10 still rejects nesting of 400 levels or more, which 2.4.8 accepted. What the fix restored is wide, shallow JSON. The KB text for Cases 163/168 ("relaxed the nesting-depth rejection") is therefore inaccurate; it is frozen and was not edited.

**Third search (compiled code):** `scripts/bytecode_search.py`, 8 cases with a Java-API mechanism. No missed site in a local or test-only case. Case 53: 4 further `isDirectory` calls (DirectoryArchiver, TarArchiver ×2, AbstractZipArchiver), covered by the version fix. Case 181: `removeTags`, already tested. Cases 163/168 compiled the `json` module only. Limits: reflection, implicit `toString()`, and calls made inside other libraries are not seen.

**Use in the experiment** (connected: `experiments/run_experiment.py` runs them on every REPAIRED patch):
- these tests can be run on every LLM patch for these cases, as a "verified" level above the harness verdict;
- an LLM patch that passes the harness but fails the Case 20 hidden test is plausible but not correct.

## Coverage in three versions (2026-12-11 to 2026-12-15)

Each of the 56 cases was run with the old library (PRE), the new library (BREAKING) and the new library plus the frozen fix (FIXED). JaCoCo measured the project and the library.

| Path | Contents |
|---|---|
| `report/coverage_evidence.docx`, `.xlsx` | The report, and every method and place behind it |
| `report/coverage_tree.xlsx` | One sheet per case in the style of a JaCoCo report |
| `version_runs/case<N>/<version>/` | Test log, JaCoCo reports and run data |
| `version_diff.json` | The three versions compared |
| `scripts/version_coverage.py`, `version_diff.py` | Run and compare |
| `scripts/make_case_text.py`, `make_coverage_report.py`, `make_coverage_tree.py` | Build the reports |
| `scripts/fetch_image.py` | Downloads an image when `docker pull` freezes |

Result: the evidence supports the fix in 54 cases, partly in Case 70, and not in Case 20. Cases 163 and 168 ran the api, json and choco modules here; the older `runs/case163` and `runs/case168` covered json only.

**Phase 1 preparation (2026-12-21).** The original reports remain historical evidence. Case 52's fresh PRE run reported 1,114 tests, 21 skips, zero failures and errors. Library-method coverage in 14 BREAKING/FIXED reports from seven pay-adminusers cases is marked unavailable because of JaCoCo class identity mismatches. The supplemental comparison in `preparation_reruns/version_diff.json` supersedes the corresponding eight entries for coverage claims. See `../docs/phase1_preparation.md` for the complete review and commands.
