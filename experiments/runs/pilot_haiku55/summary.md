# Experiment summary: pilot_haiku55

| Condition | Cases | Trials | BSR majority | Verified BSR | BSR any | BSR mean | REF | Hidden failed/checked | Attempts | Tokens in/out/think | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5 | 5 | 80.0% | 60.0% | 80.0% | 80.0% | 0.80 | 2/4 | 1.00 | 71609/11533/0 | $0.01 |
| D | 5 | 5 | 100.0% | 80.0% | 100.0% | 100.0% | 1.00 | 2/4 | 1.80 | 135329/46961/0 | $0.04 |

Cochran's Q over A, D (5 cases): Q = 1.000, df = 1, p = 0.3173

| Pair | b | c | BSR diff | p McNemar (Holm) | REF diff | p Wilcoxon (Holm) | r |
|---|---|---|---|---|---|---|---|
| D vs A | 1 | 0 | +20.0% | 1.0000 (1.0000) | +0.20 | 1.0000 (1.0000) | +1.00 |

## By mechanism (BSR majority)

| Mechanism | A | D |
|---|---|---|
| JSON_SMART_DEPTH_LIMIT | 1/1 | 1/1 |
| SINGLETON | 3/3 | 3/3 |
| SLF4J2_IGNORES_LEGACY_BINDING | 0/1 | 1/1 |

**Notes:** Completed 10 of 10 planned trials; 0 outstanding; only 5 complete cases: the tests have little power; treat p-values as descriptive; Total estimated API cost at configured rates, including interrupted and superseded trials: $0.0499
