# Experiment summary: main_haiku55

| Condition | Cases | Trials | BSR majority | Verified BSR | BSR any | BSR mean | REF | Hidden failed/checked | Attempts | Tokens in/out/think | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 7 | 21 | 42.9% | 42.9% | 71.4% | 47.6% | 0.48 | 0/1 | 1.00 | 358014/67052/0 | $0.07 |
| B | 7 | 21 | 57.1% | 57.1% | 57.1% | 47.6% | 0.48 | 0/2 | 1.00 | 384861/46202/0 | $0.06 |
| C | 7 | 21 | 85.7% | 71.4% | 85.7% | 85.7% | 0.86 | 3/6 | 2.19 | 764227/124274/0 | $0.14 |
| D | 7 | 21 | 71.4% | 57.1% | 85.7% | 76.2% | 0.76 | 3/6 | 2.33 | 984963/127992/0 | $0.16 |

Cochran's Q over A, B, C, D (7 cases): Q = 4.286, df = 3, p = 0.2322

| Pair | b | c | BSR diff | p McNemar (Holm) | REF diff | p Wilcoxon (Holm) | r |
|---|---|---|---|---|---|---|---|
| B vs A | 2 | 1 | +14.3% | 1.0000 (1.0000) | +0.00 | 1.0000 (1.0000) | +0.00 |
| C vs A | 3 | 0 | +42.9% | 0.2500 (1.0000) | +0.38 | 0.1250 (0.6250) | +1.00 |
| D vs B | 1 | 0 | +14.3% | 1.0000 (1.0000) | +0.29 | 0.1250 (0.6250) | +1.00 |
| D vs C | 0 | 1 | -14.3% | 1.0000 (1.0000) | -0.10 | 1.0000 (1.0000) | -1.00 |
| D vs A | 3 | 1 | +28.6% | 0.6250 (1.0000) | +0.29 | 0.2500 (0.7500) | +0.80 |

## By mechanism (BSR majority)

| Mechanism | A | B | C | D |
|---|---|---|---|---|
| H2_VARCHAR_LIMIT | 0/1 | 0/1 | 1/1 | 1/1 |
| MOCKITO5_INLINE_DEFAULT | 0/1 | 1/1 | 1/1 | 1/1 |
| SINGLETON | 0/1 | 1/1 | 1/1 | 1/1 |
| SLF4J2_IGNORES_LEGACY_BINDING | 3/4 | 2/4 | 3/4 | 2/4 |

**Notes:** Completed 84 of 672 planned trials; 588 outstanding; only 7 complete cases: the tests have little power; treat p-values as descriptive; Total estimated API cost at configured rates, including interrupted and superseded trials: $0.4273
