# Roadmap

Three weeks, 8–10 hours per week. Each day ends with a committed checkpoint.

## Week 1 — Charter, corpus, baseline

| Day | Work | Checkpoint | Artefacts |
|---|---|---|---|
| 1 | Charter, business case v0.1, repo, environment | `streamlit hello` runs | charter, business-case, RAID, decisions |
| 2 | Requirements; corpus assembly; manifest | Requirement → document mapping | requirements, MANIFEST |
| 3 | Golden set (50) + rubric | Eval fixed before outputs | questions.jsonl, rubric |
| 4 | Ingest + retrieval | Correct doc in top-3 for 8 questions | ingest.py, retrieve.py |
| 5 | End-to-end answer + logging | Naive demo committed | answer.py, prompts.py |

**Gate G2 (Day 3):** corpus and evaluation ready.
**Gate G3 (Day 5):** baseline end-to-end works.

## Week 2 — Quality and risk control

| Day | Work | Checkpoint |
|---|---|---|
| 6 | Strict JSON + citation validation | Invalid citation impossible |
| 7 | Two-gate abstention + calibration | ≥ 9/10 abstention |
| 8 | Eval run #1 + error taxonomy | Baseline metrics recorded |
| 9 | One-variable retrieval experiments | Experiment table with deltas |
| 10 | Redaction + role filter | Staff/admin scope differs |

**Gate G4 (Day 11):** quality gates pass.

## Week 3 — Evidence, adoption, distribution

| Day | Work | Checkpoint |
|---|---|---|
| 11 | Eval run #2 (baseline vs final) | metrics.md complete |
| 12 | UI polish, demo questions | 3-minute run-through clean |
| 13 | Governance + adoption docs | Compliance-reviewable |
| 14 | README, tests, portfolio entry | Clone-and-run ≤ 10 min |
| 15 | Demo video, publish, tag v1.0 | Resume + LinkedIn live |

## Cut list (if behind)

Cut **Day 9 experiments** and **Day 12 polish** first.
Never cut Days 3, 6, 8, 11, 13 — they carry the credibility.
