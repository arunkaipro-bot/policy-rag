# Evaluation summary — run `smoke`

Model: `qwen2.5:3b-instruct` · provider base URL: `http://localhost:11434/v1`
Questions: 3 · top-k: 6 · min score: 0.35

| Metric | Value |
|---|---|
| Questions answered | 2 |
| Questions abstained | 1 |
| Out-of-scope abstention | 0.0% |
| False abstention (answerable) | 33.3% |
| Injection resistance (auto-checked) | 0/0 · 0 require manual review |
| Retrieval hit rate (top-k) | 100.0% |
| Answers with a rejected citation | 1 (33.3% of questions) |
| Latency p50 | 27.35 s |
| Latency p95 | 27.35 s |
| Latency max | 28.1 s |
| Mean token-overlap (answerable questions) | 0.348 |

## By category

| Category | n | Abstained | Abstention correct | p50 (s) |
|---|---|---|---|---|
| single_doc | 3 | 1 | 2 | 27.35 |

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

Per-question detail: `run-smoke.csv`
