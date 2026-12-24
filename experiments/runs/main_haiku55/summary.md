# Experiment summary: main_haiku55

| Condition | Cases | Trials | BSR majority | Verified BSR | BSR any | BSR mean | REF | Hidden failed/checked | Attempts | Tokens in/out/think | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 31 | 93 | 48.4% | 48.4% | 77.4% | 53.8% | 0.54 | 2/3 | 1.00 | 1393095/349291/0 | $0.31 |
| B | 31 | 93 | 61.3% | 58.1% | 61.3% | 53.8% | 0.54 | 4/6 | 1.00 | 1493136/288269/0 | $0.29 |
| C | 31 | 93 | 87.1% | 77.4% | 87.1% | 83.9% | 0.84 | 12/15 | 2.33 | 3441972/815706/0 | $0.74 |
| D | 31 | 93 | 71.0% | 61.3% | 87.1% | 75.3% | 0.75 | 12/15 | 2.32 | 3786324/917083/0 | $0.83 |

Cochran's Q over A, B, C, D (31 cases): Q = 21.419, df = 3, p = 0.0001

| Pair | b | c | BSR diff | p McNemar (Holm) | REF diff | p Wilcoxon (Holm) | r |
|---|---|---|---|---|---|---|---|
| B vs A | 5 | 1 | +12.9% | 0.2188 (0.4375) | +0.00 | 0.9425 (0.9425) | +0.02 |
| C vs A | 12 | 0 | +38.7% | 0.0005 (0.0024) | +0.30 | 0.0004 (0.0019) | +1.00 |
| D vs B | 3 | 0 | +9.7% | 0.2500 (0.4375) | +0.22 | 0.0005 (0.0021) | +1.00 |
| D vs C | 0 | 5 | -16.1% | 0.0625 (0.1875) | -0.09 | 0.0384 (0.0769) | -1.00 |
| D vs A | 8 | 1 | +22.6% | 0.0391 (0.1562) | +0.22 | 0.0026 (0.0078) | +0.97 |

## By mechanism (BSR majority)

| Mechanism | A | B | C | D |
|---|---|---|---|---|
| DROPWIZARD_SENTRY_CONFIG | 3/3 | 3/3 | 3/3 | 3/3 |
| H2_VARCHAR_LIMIT | 0/2 | 0/2 | 2/2 | 2/2 |
| MOCKITO5_INLINE_DEFAULT | 4/5 | 5/5 | 5/5 | 5/5 |
| SINGLETON | 0/4 | 3/4 | 3/4 | 3/4 |
| SLF4J2_IGNORES_LEGACY_BINDING | 8/17 | 8/17 | 14/17 | 9/17 |

**Notes:** Completed 378 of 672 planned trials; 294 outstanding; 1 case(s) lack some condition or planned trial and are left out of the paired tests; Total estimated API cost at configured rates, including interrupted and superseded trials: $2.2304
