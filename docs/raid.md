# RAID Log — `policy-rag`

Owner abbreviations: **AP** = Arun Pillai (project manager / builder).

## Risks

| ID | Risk | Likelihood | Impact | Mitigation | Owner | Status |
|---|---|---|---|---|---|---|
| R-01 | PDF extraction produces garbled text, destroying answer quality | Medium | High | Prefer authored synthetic documents; validate chunk quality on Day 4; reject documents that fail readability check | AP | Open |
| R-02 | Model answers confidently without supporting evidence (hallucination) | High | High | Two-gate abstention + hard citation validation against retrieved chunk; reject and retry once, then abstain | AP | Open |
| R-03 | Citation drift — quote returned does not exactly match source text | Medium | High | Normalise whitespace and verify substring match; block display on mismatch | AP | Open |
| R-04 | Abstention tuned too aggressively, making the tool useless | Medium | Medium | Always report false-abstention rate alongside out-of-scope accuracy; tune only on the golden set | AP | Open |
| R-05 | Evaluation is subjective and unconvincing | Medium | Medium | Fixed rubric; 15 human spot-checks with reported agreement; publish raw per-question results | AP | Open |
| R-06 | Scope creep (agents, rerankers, fancy UI) eats the timeline | High | Medium | Stretch goals only after v1.0 ships; charter stop conditions enforced | AP | Open |
| R-07 | API cost exceeds cap during evaluation | Low | Low | Log token usage per call; run evaluations on the smallest adequate model; cap at $15 | AP | Open |
| R-08 | Redaction misses an identifier class | Medium | High | Document exactly what is and is not caught; use only synthetic data in demos; treat as defence-in-depth, not a guarantee | AP | Open |
| R-09 | Time overrun — 3 weeks insufficient at 8–10 h/week | Medium | High | Pre-agreed cut list: drop Day 9 experiments and Day 12 polish; never cut Days 3, 6, 8, 11, 13 | AP | Open |

## Assumptions

| ID | Assumption | If false |
|---|---|---|
| A-01 | Public policy documents are sufficient to build a credible corpus | Increase proportion of authored synthetic policies; document the shift |
| A-02 | Local embeddings on CPU are fast enough for 40–60 documents | Reduce document count or switch to a smaller embedding model |
| A-03 | A low-cost hosted LLM is acceptable for the demo (redacted text only) | Fall back to a local model via Ollama, accepting lower quality |
| A-04 | Public repository permitted for portfolio use | Move to private repo + sanitised public summary page |

## Issues

| ID | Issue | Impact | Action | Owner | Status |
|---|---|---|---|---|---|
| I-01 | Git and GitHub CLI not installed on build machine | Blocks version control and publishing | Install Git; authenticate and create repository | AP | Open |
| I-02 | No LLM API key configured | Blocks Day 5 onward | Create `.env` from `.env.example` with provider key | AP | Open |

## Dependencies

| ID | Dependency | Needed by | Impact if late |
|---|---|---|---|
| D-01 | LLM API access (key + model selection) | Day 5 | Cannot generate answers; retrieval and evaluation still possible |
| D-02 | Git installed and remote repository created | Day 1 | No version control; publish slips |
| D-03 | Stable Python 3.12 environment | Day 4 | Ingest blocked |
| D-04 | (Optional) Streamlit Community Cloud or equivalent for public demo | Day 12 | Demo runs locally only; record video instead |
