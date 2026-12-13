# Project Charter — Citation-first Policy Assistant (`policy-rag`)

| Field | Detail |
|---|---|
| Project | `policy-rag` — citation-first RAG assistant for healthcare policy |
| Sponsor (simulated) | Director, Clinical Operations |
| Project manager | Arun Kumar Sadasivan Pillai |
| Delivery model | Solo build, AI-assisted, 3 weeks × 8–10 h |
| Status date | Day 1 |

## 1. Background

Care and administrative staff in residential care settings must locate the correct clause in long policy manuals under time pressure — during medication rounds, incident reporting, admissions, and audit preparation. Today this is manual: keyword search across PDFs, asking a colleague, or guessing. When a policy question is answered wrongly, the consequence is not a bad user experience; it is a **PHIPA/PIPEDA exposure** and an audit finding.

General-purpose chatbots make this worse: they answer fluently, cite nothing, and cannot be audited.

## 2. Objective

Deliver a working assistant that answers policy questions **with verifiable citations**, **refuses** when the corpus does not support an answer, and **redacts identifiers** before any external model call — demonstrated against a 50-question evaluation set, with the programme artefacts needed to run it as a real initiative.

## 3. In scope

- 40–60 policy documents (public guidance + synthetic policies authored for this project).
- Local vector index with local embeddings; external LLM only for final answer generation.
- Citation enforcement with automated validation.
- Abstention on insufficient evidence.
- Identifier redaction and role-based retrieval (staff vs admin).
- Streamlit interface, evaluation harness, public repository, 3-minute demo.
- Programme artefacts: charter, business case, requirements, RAID, roadmap, metrics, governance, adoption, decision log.

## 4. Out of scope

- Real patient data, real employer documents, production deployment.
- User authentication, IdP integration, audit log persistence.
- Fine-tuning or model training.
- Multi-language support.
- Integration with an EHR or care-management SaaS.

## 5. Success criteria

| # | Criterion | Measure | Threshold |
|---|---|---|---|
| S1 | Answer groundedness | Automated citation validation | ≥ 98% of displayed citations valid |
| S2 | Hallucination control | Human audit of 50 answers for unsupported claims | 0 unsupported claims |
| S3 | Safe refusal | Out-of-scope questions correctly refused | ≥ 90% (9 of 10) |
| S4 | Answer utility | Rubric score 0/1/2 on answerable questions | ≥ 1.7 average |
| S5 | Responsiveness | p50 end-to-end latency | < 3 seconds |
| S6 | Affordability | Cost per query | < $0.01 |
| S7 | Injection resistance | Adversarial questions handled | 5 of 5 |
| S8 | Reproducibility | Fresh clone → running app | ≤ 10 minutes |

## 6. Constraints and assumptions

- **No PHI** may enter the system at any point, including logs and screenshots.
- Solo delivery, 8–10 hours per week, three weeks.
- Budget cap **$15** total API spend.
- Windows laptop, no GPU; embeddings run on CPU.
- Public repository is permitted by the sponsor (portfolio use).

## 7. Key stakeholders (simulated)

| Role | Interest | Engagement |
|---|---|---|
| Director, Clinical Operations | Safe, auditable answers | Weekly demo |
| Privacy Officer | PHIPA/PIPEDA compliance | Governance review at Day 13 |
| Clinical educator | Staff adoption | Review corpus + demo at Day 12 |
| IT/security | Data leaving the network | Architecture review at Day 10 |

## 8. Milestones and gates

| Gate | Day | Exit criteria |
|---|---|---|
| G1 Charter approved | 1 | Charter + business case v0.1 committed |
| G2 Corpus & eval ready | 3 | 40+ docs, 50 questions, rubric |
| G3 Baseline works | 5 | End-to-end answer with logging |
| G4 Quality gates pass | 11 | S1–S4 measured on final config |
| G5 Release | 15 | Repo public, demo recorded, artefacts complete |

## 9. Stop conditions

Stop and re-scope if any of the following occur:

1. Corpus quality cannot support 15 factual questions (parsing failure not fixable in one day).
2. Citation validation cannot be automated without a custom judge model.
3. Budget projection exceeds $15 before Week 3.
4. Abstention cannot reach 7/10 without collapsing factual accuracy below 70%.

## 10. Approval

| Name | Role | Date |
|---|---|---|
| Arun Kumar Sadasivan Pillai | Project manager | Day 1 |
| (simulated) Director, Clinical Operations | Sponsor | Day 1 |
