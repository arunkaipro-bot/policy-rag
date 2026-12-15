# Business Case — Citation-first Policy Assistant

> All figures are **illustrative planning assumptions** for a 60-bed residential care home, stated openly so they can be challenged. They are not extracted from any employer's data.

## 1. Problem and cost of the status quo

| Assumption | Value | Basis |
|---|---|---|
| Care + admin staff | 45 | 60-bed home, mixed shifts |
| Policy questions per staff member per week | 3 | Medication, admissions, incidents, audit prep |
| Minutes lost per question (search, ask a colleague, re-read) | 12 | Manual search across PDF manuals |
| Loaded hourly cost of staff time | $32 | Blended care/admin rate |
| Annual staff-hours on policy lookup | 45 × 3 × 12 × 52 / 60 ≈ **1,404 h** | |
| **Annual cost of lookup** | ≈ **$44,900** | |
| Wrong-answer incidents per year | 6 | Assumed, unmeasured |
| Cost per incident (rework, audit finding, privacy review) | $1,500–$4,000 | Range, deliberately wide |

**Annual cost of the status quo: ≈ $45k in time, plus $9k–$24k in error cost.**

## 2. Cost to build

| Item | Cost |
|---|---|
| Build effort (3 weeks × 9 h) | Sunk personal time; notional $0 cash |
| LLM API (evaluation + demos, ~2,000 queries) | **≤ $15** |
| Embeddings (local, CPU) | $0 |
| Hosting (local demo / free tier) | $0 |
| **Cash cost** | **≤ $15** |

## 3. Benefit

| Benefit | Annual value | Confidence |
|---|---|---|
| Time returned to care (60% adoption, 40% reduction in lookup time) | ≈ $10,800 | Medium |
| Reduced wrong-answer incidents (50% reduction of 6 × $2,000) | ≈ $6,000 | Low–Medium |
| Faster audit preparation (2 days/yr → 1 day) | ≈ $500 | Medium |
| **Total quantified** | **≈ $17,300/yr** | |

Non-financial: consistent answers, defensible citations for auditors, reduced escalation to managers, a reusable pattern for other policy domains.

## 4. Break-even

Cash break-even is immediate: **$15 build cost against ~$17k/year** of quantified benefit, even at 25% of the estimate ($4.3k).

The real constraint is **adoption**, not cost. Hence `docs/adoption.md` is treated as a primary deliverable, not an afterthought.

## 5. Sensitivity

| Scenario | Adoption | Lookup reduction | Annual benefit |
|---|---|---|---|
| Conservative | 30% | 25% | ≈ $3,900 |
| Base | 60% | 40% | ≈ $17,300 |
| Optimistic | 80% | 55% | ≈ $30,000 |

The proposal remains positive under the conservative case. If adoption is expected below 20%, the recommendation changes from "deploy" to "pilot with one unit only".

## 6. Options considered

| Option | Assessment |
|---|---|
| Do nothing | Cost continues; audit exposure unchanged |
| Buy a generic enterprise search tool | Cheaper to start, but no citation discipline, no abstention, no domain control |
| Fine-tune a model on policies | Policies change monthly; no training corpus; citations still impossible |
| **RAG with citation enforcement (chosen)** | Grounded, auditable, cheap to update, defensible in a regulated setting |

## 7. Recommendation

Proceed to a **3-week proof of value**. Success is defined by the charter thresholds (S1–S8). If S1–S4 are met, recommend a 4-week pilot with one care unit and a privacy-office review before any expansion.

## 8. Risks to the value case

- **Adoption risk** — mitigated by co-designing with the clinical educator and embedding the tool in existing workflows.
- **Trust risk** — a single confident wrong answer destroys credibility; mitigated by aggressive abstention and visible citations.
- **Data risk** — any PHI leak is disqualifying; mitigated by redaction, synthetic corpus and no logging of raw input.

---

*Actuals at v1.0 delivery: cash cost **$0.00**, not the $15 envelope — the local-model option (D-07) removed the API line entirely. Cost per query is $0.00, floor-set by electricity. Everything else in this case is modelled, not measured; see `docs/metrics.md` for what was actually measured.*
