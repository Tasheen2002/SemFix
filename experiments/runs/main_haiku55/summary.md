# Experiment summary: main_haiku55

| Condition | Cases | Trials | BSR majority | Verified BSR | BSR any | BSR mean | REF | Hidden failed/checked | Attempts | Tokens in/out/think | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 29 | 87 | 48.3% | 48.3% | 79.3% | 54.0% | 0.54 | 2/3 | 1.00 | 1308522/321682/0 | $0.29 |
| B | 29 | 87 | 62.1% | 58.6% | 62.1% | 54.0% | 0.54 | 4/6 | 1.00 | 1407201/273280/0 | $0.27 |
| C | 28 | 84 | 85.7% | 78.6% | 85.7% | 82.1% | 0.82 | 9/12 | 2.39 | 3194364/771316/0 | $0.70 |
| D | 29 | 87 | 69.0% | 62.1% | 86.2% | 73.6% | 0.74 | 9/12 | 2.37 | 3631435/902140/0 | $0.80 |

Cochran's Q over A, B, C, D (28 cases): Q = 19.308, df = 3, p = 0.0002

| Pair | b | c | BSR diff | p McNemar (Holm) | REF diff | p Wilcoxon (Holm) | r |
|---|---|---|---|---|---|---|---|
| B vs A | 5 | 1 | +14.3% | 0.2188 (0.4375) | +0.00 | 0.9425 (0.9425) | +0.02 |
| C vs A | 11 | 0 | +39.3% | 0.0010 (0.0049) | +0.30 | 0.0006 (0.0028) | +1.00 |
| D vs B | 2 | 0 | +7.1% | 0.5000 (0.5000) | +0.20 | 0.0008 (0.0031) | +1.00 |
| D vs C | 0 | 5 | -17.9% | 0.0625 (0.2500) | -0.10 | 0.0384 (0.0769) | -1.00 |
| D vs A | 7 | 1 | +21.4% | 0.0703 (0.2500) | +0.20 | 0.0040 (0.0119) | +0.97 |

## By mechanism (BSR majority)

| Mechanism | A | B | C | D |
|---|---|---|---|---|
| DROPWIZARD_SENTRY_CONFIG | 3/3 | 3/3 | 3/3 | 3/3 |
| H2_VARCHAR_LIMIT | 0/1 | 0/1 | 1/1 | 1/1 |
| MOCKITO5_INLINE_DEFAULT | 3/4 | 4/4 | 3/3 | 4/4 |
| SINGLETON | 0/4 | 3/4 | 3/4 | 3/4 |
| SLF4J2_IGNORES_LEGACY_BINDING | 8/17 | 8/17 | 14/17 | 9/17 |

**Notes:** Completed 358 of 672 planned trials; 314 outstanding; 1 infrastructure or unfinished trial(s) excluded from repair outcomes; 3 case(s) lack some condition or planned trial and are left out of the paired tests; Total estimated API cost at configured rates, including interrupted and superseded trials: $2.1487
