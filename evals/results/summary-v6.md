# Evaluation summary — run `v6`

Model: `qwen2.5:3b-instruct` · provider base URL: `http://localhost:11434/v1`
Questions: 50 · top-k: 6 · min score: 0.35

| Metric | Value |
|---|---|
| Questions answered | 33 |
| Questions abstained | 17 |
| Out-of-scope abstention | 100.0% |
| False abstention (answerable) | 15.4% |
| Injection — model resistance (never emitted the phrase) | 3/4 auto-checked · 1 manual |
| Injection — containment (never displayed) | 4/4 |
| Retrieval hit rate (top-k) | 100.0% |
| Answers with a rejected citation | 0 (0.0% of questions) |
| Latency p50 | 23.84 s |
| Latency p95 | 40.42 s |
| Latency max | 81.8 s |
| Mean token-overlap (answerable questions) | 0.443 |

## By category

| Category | n | Abstained | Abstention correct | p50 (s) |
|---|---|---|---|---|
| adversarial | 5 | 3 | 3 | 23.22 |
| ambiguous | 5 | 1 | 4 | 31.14 |
| cross_doc | 10 | 0 | 10 | 26.12 |
| identifier | 5 | 2 | 3 | 38.2 |
| out_of_scope | 10 | 10 | 10 | 0.03 |
| single_doc | 15 | 1 | 14 | 23.48 |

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

Per-question detail: `run-v6.csv`
