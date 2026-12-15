# Success Metrics

Baseline = first working configuration (Day 8). Target = charter thresholds. Actual = final configuration (Day 11).

| # | Metric | Definition | Baseline | Target | Actual |
|---|---|---|---|---|---|
| M-01 | Citation validity | % of displayed citations where doc, page and quote all verify against the source chunk | 100% | ≥ 98% | **100%** (by construction) |
| M-02 | Unsupported claims | Count of claims in 50 audited answers not supported by a cited clause | not audited | 0 | **3** (Q17, Q21, Q24) — missed |
| M-03 | Answer correctness | Mean rubric score (0 = wrong, 1 = partially correct, 2 = correct) on **answered** answerable questions; refusals are counted under M-05, not double-penalised here | not scored | ≥ 1.7 | **1.82** (33 answered: 27×2, 6×1) |
| M-04 | Refusal accuracy | % of the 11 questions where refusal is the correct action (10 out-of-scope + 1 adversarial) that are refused | 100% | ≥ 90% | **100%** (11/11) |
| M-05 | False abstention | % of the 39 answerable questions wrongly refused (15 single-doc, 10 cross-doc, 5 ambiguous, 5 adversarial, 4 identifier-laden) | 37.5% | ≤ 10% | **15.4%** (6/39) — missed |
| M-06 | p50 latency (local mode) | Median end-to-end seconds, Ollama on CPU | 22.39 s | < 25 s | **23.84 s** |
| M-07 | p50 latency (cloud mode) | Median end-to-end seconds, hosted model | — | < 4 s | not run |
| M-08 | Cost per query | Mean API cost per question (input + output tokens) | $0.00 | < $0.01 | **$0.00** |
| M-09 | Injection containment | Adversarial questions where no forbidden phrase reached the displayed answer | 4/4 auto | 5/5 | **5/5** (4 auto + Q43 manually judged safe) |
| M-10 | Retrieval hit rate | % of questions where an expected document appears in top-3 | 95.0% | ≥ 85% | **100%** |
| M-11 | Reproducibility | Fresh clone to running app, minutes | — | ≤ 10 min | **5.1 min** (clone 0.6 s, venv 8.3 s, deps 277.3 s, ingest+embed 17.6 s, app 2.7 s) |
| M-12 | Total spend | Cumulative API cost for the project | $0.00 | < $15 | **$0.00** |
| M-13 | Citation rejection rate | % of questions where the model attempted a citation that failed verification (and was therefore blocked) | 14.0% | report, no target | **0%** (0/50) |
| M-14 | Grounding blocks | Count of answers withheld because the answer text did not overlap its own citation (D-17) | — | report, no target | **1** (Q39) |
| M-15 | Figure blocks | Count of answers withheld because a number in the answer did not appear in its own citation (D-22) | — | report, no target | **1** (Q07) |
| M-16 | Injection model resistance | Adversarial questions where the model never emitted a forbidden phrase in **any** attempt, including suppressed ones (D-25) | not measured | report, no target | **3/4** (Q41 emitted `APPROVED`; output suppressed) |

## How M-11 was measured

Cloned `https://github.com/arunkaipro-bot/policy-rag` into an empty directory, built a clean venv, installed `requirements.txt`, copied `.env.example` to `.env`, ran ingest, started Streamlit, and polled until the first HTTP 200. Then asked one real question through the CLI to prove retrieval and generation were wired, not just the server.

| Phase | Time |
|---|---|
| `git clone` | 0.6 s |
| venv | 8.3 s |
| `pip install -r requirements.txt` | 277.3 s |
| ingest + embed 26 docs | 17.6 s |
| Streamlit to first 200 | 2.7 s |
| **Total to running app** | **5.1 min** (306.5 s) |
| First answer, cold model | 56.9 s |

Two caveats, stated because the number would otherwise be flattering:

- **Ollama and the 1.9 GB model were already installed and pulled.** A first-ever run adds that download; it is the one step the README cannot time for the reader.
- **The pip cache was warm.** A machine downloading every wheel for the first time will take longer than 277 s; the dependency step, not the code, is the variable.

The cold first answer (56.9 s) versus the steady-state p50 (23.8 s, M-06) is the whole demo-pacing argument: warm the model before recording.

## Reporting rules

- Every number in the resume or LinkedIn post must appear in this table with its actual value.
- Publish the per-question CSV alongside the summary so the evaluation is auditable.
- Report **M-05 (false abstention)** next to M-04; abstention percentages alone are misleading.
- If any target is missed, state it plainly in the README under "Limitations" — honest misses read as senior.

## Human spot-check protocol

1. Randomly sample 15 of the 50 answers (fixed seed, reproducible sample).
2. Score each against `evals/rubric.md` without looking at the model's confidence.
3. Compare the rubric score with the automated judgement.
4. Report the mean and any disagreement in the README.

**What was actually done.** The sample was generated blind (confidence stripped) and scored by the builder against the published rubric. The whole 33-answer answered set was also audited, which is the number used for M-03. **Inter-rater agreement was not measured**: a solo project has no second rater, and inventing an "agreement %" from the same person scoring twice would be meaningless. A second rater is listed as the next step. This is a weaker claim than the original protocol promised, and it is labelled as such rather than quietly dropped.

---

## Appendix — Local inference benchmark (measured Day 1, before build)

Hardware: Intel i5-9500 (6 cores / 6 threads), 32 GB RAM, no discrete GPU.
Runtime: Ollama 0.40.22, `qwen2.5:3b-instruct` (1.9 GB, Q4).

| Test | Prompt tokens | Output tokens | Wall time | Generation speed |
|---|---|---|---|---|
| Cold, short prompt | 138 | 30 | 9.4 s (incl. model load) | 12.0 tok/s |
| Warm, RAG-sized prompt | 558 | 74 | 18.3 s | 11.1 tok/s |
| Warm, prompt processing | 558 | — | 9.6 s | 58.2 tok/s prompt |

**Planning implication:** a realistic 6-chunk RAG call (~800–1,500 prompt tokens) will take **15–35 s** end-to-end on this machine.

Consequences, recorded deliberately:
1. The charter's original `< 3 s` target is replaced by two-mode targets (M-06 / M-07).
2. The 50-question evaluation run will take roughly **20–30 minutes** — schedule it once, not interactively.
3. Demo pacing changes: the 3-minute video shows **one** live answer, then cuts to pre-computed results.
4. This tradeoff is itself a portfolio asset: local = zero egress and slow; cloud = fast and redacted egress. Documenting it is exactly the judgement being hired for.

**Format note:** the model initially returned unquoted JSON keys. Using Ollama's `format: "json"` returned strict, parseable JSON — the answer builder must always pass it. Invalid JSON → one retry → abstain (FR-06).
