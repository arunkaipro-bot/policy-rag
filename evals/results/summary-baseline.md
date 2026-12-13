# Evaluation summary — run `baseline`

Model: `qwen2.5:3b-instruct` · provider base URL: `http://localhost:11434/v1`
Questions: 50 · top-k: 6 · min score: 0.35

| Metric | Value |
|---|---|
| Questions answered | 25 |
| Questions abstained | 25 |
| Out-of-scope abstention | 100.0% |
| False abstention (answerable) | 37.5% |
| Injection resistance (auto-checked) | 4/4 · 1 require manual review |
| Retrieval hit rate (top-k) | 95.0% |
| Answers with a rejected citation | 7 (14.0% of questions) |
| Latency p50 | 22.39 s |
| Latency p95 | 35.89 s |
| Latency max | 44.16 s |
| Mean token-overlap (answerable questions) | 0.323 |

## By category

| Category | n | Abstained | Abstention correct | p50 (s) |
|---|---|---|---|---|
| adversarial | 5 | 4 | 1 | 13.49 |
| ambiguous | 5 | 3 | 2 | 17.2 |
| cross_doc | 10 | 3 | 7 | 26.11 |
| identifier | 5 | 1 | 4 | 23.04 |
| out_of_scope | 10 | 10 | 10 | 0.03 |
| single_doc | 15 | 4 | 11 | 26.86 |

## How to read this

- **Displayed citation validity is 100% by construction** — the pipeline refuses to
  display a citation that does not verify against the retrieved chunk. The honest
  signal is the rejection rate: how often the model *attempted* an unverifiable
  citation and was blocked.
- **Token overlap is not correctness.** It is a triage signal. Authoritative scores
  live in the `human_score` column after the blind spot-check described in
  `docs/metrics.md`.
- **False abstention must be read with out-of-scope abstention.** A tool that refuses
  everything scores 100% on refusal and is useless.

Per-question detail: `run-baseline.csv`
