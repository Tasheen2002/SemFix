# Experiment summary: pilot_20261221

| Condition | Cases | Trials | BSR majority | Verified BSR | BSR any | BSR mean | REF | Hidden failed/checked | Attempts | Tokens in/out/think | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2 | 2 | 100.0% | 100.0% | 100.0% | 100.0% | 1.00 | 0/1 | 1.00 | 23926/647/6741 | $0.09 |
| D | 1 | 1 | 100.0% | 100.0% | 100.0% | 100.0% | 1.00 | 0/1 | 1.00 | 8438/290/6605 | $0.06 |

Cochran's Q over A, D (1 cases): Q = 0.000, df = 1, p = 1.0000

| Pair | b | c | BSR diff | p McNemar (Holm) | REF diff | p Wilcoxon (Holm) | r |
|---|---|---|---|---|---|---|---|
| D vs A | 0 | 0 | +0.0% | 1.0000 (1.0000) | +0.00 | 1.0000 (1.0000) | +0.00 |

## By mechanism (BSR majority)

| Mechanism | A | D |
|---|---|---|
| SINGLETON | 1/1 | 1/1 |
| SLF4J2_IGNORES_LEGACY_BINDING | 1/1 |  |

**Notes:** Completed 3 of 10 planned trials; 7 outstanding; 1 infrastructure or unfinished trial(s) excluded from repair outcomes; 1 case(s) lack some condition or planned trial and are left out of the paired tests; only 1 complete cases: the tests have little power; treat p-values as descriptive; Total estimated API cost at configured rates, including interrupted and superseded trials: $0.1891
