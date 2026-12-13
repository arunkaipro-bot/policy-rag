# Requirements — `policy-rag`

Priority: **M** = Must, **S** = Should, **C** = Could (MoSCoW). Each requirement has an acceptance criterion that is testable.

## Functional

| ID | Requirement | Priority | Acceptance criterion |
|---|---|---|---|
| FR-01 | Ingest PDF and Markdown documents, recording doc_id, title, page, audience and effective date | M | 40+ documents produce a chunk store where every chunk has complete metadata |
| FR-02 | Chunk documents with configurable size and overlap | M | Chunk size/overlap can be changed by environment variable and reindexed without code edits |
| FR-03 | Embed chunks locally and persist to a local vector store | M | Re-running ingest is idempotent; no document text is sent to an external API during ingest |
| FR-04 | Retrieve the top-k most relevant chunks for a question | M | For 8 known questions, the correct document appears in the top 3 |
| FR-05 | Filter retrieval by role (staff / admin) | M | A staff session cannot retrieve an `admin`-tagged document under any prompt |
| FR-06 | Generate an answer as strict JSON containing answer text, citations, abstain flag and confidence | M | Output parses against the schema in ≥ 99% of attempts, with one retry allowed |
| FR-07 | Validate every citation: document exists in the retrieved set, and quoted text appears in the source chunk; additionally require the answer text to overlap the cited quote and every figure in the answer to appear in that quote | M | A fabricated citation can never be displayed; a drifted quote is mapped back to the exact source span and flagged `repaired`; an answer unrelated to its citation, or asserting a number the citation does not contain, is withheld as unsupported |
| FR-08 | Abstain when retrieval score is below threshold or the model reports insufficient evidence | M | 9 of 10 out-of-scope questions are refused with a stated reason |
| FR-09 | Redact identifiers before any external model call | M | Health-number-like values, DOB, phone and email are removed; behaviour documented |
| FR-10 | Display answer with expandable source clause (document title, page, quoted text) | M | Demo shows a click-through from answer to quoted clause |
| FR-11 | Run all 50 evaluation questions with one command and write results to CSV | M | `python -m src.evaluate` produces per-question results plus a summary, and reports injection containment and model resistance from every raw attempt |
| FR-12 | Export an evaluation summary table (baseline vs final) | S | `docs/metrics.md` can be populated from the generated summary |

## Non-functional

| ID | Requirement | Priority | Acceptance criterion |
|---|---|---|---|
| NFR-01 | No real PHI anywhere in the repository, corpus, logs, screenshots or demo | M | Manifest and repository review confirm synthetic/public sources only |
| NFR-02 | p50 end-to-end latency under 3 seconds for a typical question | M | Measured in evaluation output |
| NFR-03 | Cost under $0.01 per query | M | Token usage logged and converted to cost per query |
| NFR-04 | Fresh clone to running app in 10 minutes or less | M | Verified on a clean copy without cached environments |
| NFR-05 | Every design decision recorded with rationale | S | `docs/decisions.md` has an entry per significant decision |
| NFR-06 | Failure behaviour is explicit: any retrieval/validation/API error surfaces a clear message, never a silent wrong answer | M | Error paths tested manually and noted in `docs/governance.md` |

## Traceability

| Requirement | Verified by | Evidence |
|---|---|---|
| FR-01–FR-03 | Manual run + chunk count check | `data/processed/chunks.jsonl` |
| FR-04 | Retrieval spot-check on 8 questions | Day 4 note in `docs/decisions.md` |
| FR-05 | Role-switch demo | Day 10 checkpoint |
| FR-06–FR-07 | Automated validation tests | `tests/test_smoke.py` |
| FR-08 | Evaluation category "out-of-scope" | `evals/results/` |
| FR-09 | Unit tests + audit of redaction output | `tests/test_smoke.py` |
| FR-11–FR-12 | Evaluation run | `evals/results/summary.md` |
| NFR-01 | Corpus manifest review | `data/MANIFEST.md` |
| NFR-02, NFR-03 | Evaluation metrics | `docs/metrics.md` |
