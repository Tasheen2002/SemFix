# Threats to validity: fix correctness and test coverage

Draft text for the paper. Bracketed items must be updated before submission.

## Construct validity

**Passing tests do not prove a correct repair.** The harness accepts a patch when the failing tests pass, no other test regresses and the updated dependency is kept. A patch can meet these conditions and leave the breakage in untested code. With each reference fix applied, the tests executed a median of 63% of project lines (range 2% to 98%); in 17 of the 56 cases they executed less than half. For Cases 163 and 168 this figure covers only the module under test.

We therefore examined every fix beyond its tests: we located the client code that uses the changed behaviour, measured whether tests execute it, and checked that the cause of the breakage was gone. We judged 54 fixes verified, one partially verified (Case 70) and one incorrect for production code (Case 20). "Verified" denotes supporting evidence, not proof.

**A developer fix can be test-only.** In Case 20 (Chainsaw, XStream 1.4.17 to 1.4.19), the developers changed only the failing test. Five production settings readers remain unable to load saved data, and two of them delete the user's file when loading fails. Four hidden tests pass before the update and fail both after it and after the developer fix. All four pass with our corrected patch. We keep the developer fix in the frozen dataset and report the corrected patch separately.

**Execution is not verification.** Line coverage shows that code ran, not that its result was checked with an input that triggers the change. In Case 70 all ten affected calls are executed, but only with string values. Three of them still fail for non-string values, which the server is not documented to send.

**Hidden tests cover a subset.** Hidden tests exist for 9 of the 56 cases (13, 14, 20, 53, 70, 114, 163, 168 and 181). Cases 20 and 70 are the only ones whose frozen fix fails them. For the other 47 cases the evidence is the project's tests, the cause check and code review. "Verified BSR" is therefore stricter for those 9 cases than for the rest.

## Internal validity

**A checker error was found and corrected.** For Cases 163 and 168 the first checker ran a module that does not contain the failing tests, so it accepted the project even without a fix. We corrected it before any LLM experiment and checked both reference fixes again: all 617 tests pass with the fix, and 2 fail without it.

**Affected code may be missed.** Two source-text searches covered all 56 cases, and a search of compiled code covered the 8 cases where the change is a direct Java API call. The second search found one reader that the first had missed; the third found no further affected location in the cases with a local or test-only fix. None of the searches detects reflection, implicit `toString()` calls, or calls made by other libraries on the project's behalf.

**AI-assisted judgements.** The site judgements, the hidden tests, 28 fixes written without a developer reference and 7 fixes reduced from developer commits were produced with an AI model (Claude). The same model checked the 62 recorded judgements a second time against the source code. It changed five from "unclear" to "not affected" and corrected one note; no case verdict changed. This second check is not independent of the first and is not a human review. [Human review is pending; report the agreement rate here.]

**Program-wide fixes.** In 41 cases the fix changes a library version or provider for the whole program. We checked its effect on the cause rather than at each use: in the 36 SLF4J cases the no-provider warning is absent after the fix.

**Instrumentation.** For three cases of one project (2, 18 and 132) we used JaCoCo 0.8.2 rather than 0.8.12, because the newer agent conflicts with the project's mocking library. All 291 tests then pass, as in the harness.

**Library coverage warnings.** In Cases 12, 15, 27, 150, 159, 185 and 186 (all pay-adminusers SLF4J updates), the three-version coverage reports contain execution-data/class-file mismatch warnings in BREAKING and FIXED. JaCoCo could not associate execution data with the matching bytecode for some SLF4J helper classes. Those reports are retained but their library-method coverage totals are excluded from quantitative claims until class identity is reconciled. The independent project test and logger-provider results still support the repairs. Case 52 has a separate flaky PRE property test; the saved failed coverage baselines are retained and are not treated as clean PRE measurements. A fresh PRE rerun on 2026-12-21 reported 1,114 tests, 21 skips, and zero failures or errors. Use the supplemental analysis in `coverage/preparation_reruns/version_diff.json` for these eight cases.

## Knowledge base accuracy

The knowledge base was frozen before the hidden tests were written, and one explanation is inaccurate. For Cases 163 and 168 it states that json-smart 2.4.10 relaxed the nesting-depth rejection. Our tests show that 2.4.10, like 2.4.9, still rejects JSON nested 400 or more levels deep, which 2.4.8 accepted. What 2.4.10 restored is shallow JSON with many sibling elements. The fix itself is effective. The entry was left unchanged to preserve the frozen version, so a model that retrieves it may be shown an inaccurate rationale.
