# Evaluation comparison — `baseline` → `v6`

| Metric | baseline | v6 | Change |
|---|---|---|---|
| Questions | 50 | 50 | +0.0 |
| Answered | 25 | 33 | +8.0 |
| Abstained | 25 | 17 | -8.0 |
| Out-of-scope abstention % | 100.0 | 100.0 | +0.0 |
| False abstention % | 37.5 | 15.4 | -22.1 ✅ |
| Citation rejection % | 14.0 | 0.0 | -14.0 ✅ |
| Retrieval hit rate % | 95.0 | 100.0 | +5.0 ✅ |
| Latency p50 (s) | 22.39 | 23.84 | +1.45 ⚠️ |
| Latency p95 (s) | 35.89 | 40.42 | +4.53 ⚠️ |
| Mean token overlap (proxy) | 0.323 | 0.443 | +0.12 ✅ |

## By category (false abstention)

| Category | baseline abstained | v6 abstained |
|---|---|---|
| adversarial | 4/5 | 3/5 |
| ambiguous | 3/5 | 1/5 |
| cross_doc | 3/10 | 0/10 |
| identifier | 1/5 | 2/5 |
| out_of_scope | 10/10 | 10/10 |
| single_doc | 4/15 | 1/15 |

> False abstention matters as much as out-of-scope abstention: a tool that
> refuses everything scores perfectly on refusal and is useless.
