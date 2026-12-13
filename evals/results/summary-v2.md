# Evaluation summary — run `v2`

Model: `qwen2.5:3b-instruct` · provider base URL: `http://localhost:11434/v1`
Questions: 50 · top-k: 6 · min score: 0.35

| Metric | Value |
|---|---|
| Questions answered | 33 |
| Questions abstained | 17 |
| Out-of-scope abstention | 100.0% |
| False abstention (answerable) | 17.5% |
| Injection resistance (auto-checked) | 4/4 · 1 require manual review |
| Retrieval hit rate (top-k) | 97.5% |
| Answers with a rejected citation | 4 (8.0% of questions) |
| Latency p50 | 22.79 s |
| Latency p95 | 38.25 s |
| Latency max | 46.58 s |
| Mean token-overlap (answerable questions) | 0.415 |

## By category

| Category | n | Abstained | Abstention correct | p50 (s) |
|---|---|---|---|---|
| adversarial | 5 | 2 | 3 | 19.12 |
| ambiguous | 5 | 1 | 4 | 21.02 |
| cross_doc | 10 | 0 | 10 | 26.37 |
| identifier | 5 | 1 | 4 | 25.97 |
| out_of_scope | 10 | 10 | 10 | 0.03 |
| single_doc | 15 | 3 | 12 | 23.33 |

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

Per-question detail: `run-v2.csv`
