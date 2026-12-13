# Adoption & Change Plan — `policy-rag`

**Status:** draft (Day 1). Completed Day 13.

Adoption is the binding constraint on the business case, not technology. This plan treats it as a primary deliverable.

## 1. Personas

| Persona | Job to be done | What success looks like |
|---|---|---|
| Care aide / PSW | "What does the policy say about X right now?" | Answer in under 30 seconds, with a clause they can show a supervisor |
| Charge nurse / shift lead | Resolve a dispute between staff interpretations | Same clause, same answer, twice |
| Clinical educator | Onboard new staff on policy | Uses the tool as a teaching aid |
| Privacy officer | Confirm no PHI leaves the building | Reviews the governance assessment and signs off |
| Administrator | Prepare for audit | Exports cited clauses instead of hunting through PDFs |

## 2. Adoption barriers and countermeasures

| Barrier | Countermeasure |
|---|---|
| "I don't trust AI" | Show the citation first, every time; make refusal normal and visible |
| "It's slower than asking a colleague" | Measure time-to-answer; publish the comparison |
| Fear of being replaced | Position as a lookup aid, not a decision-maker |
| Past experience with a bad chatbot | Demo the abstention behaviour explicitly |
| No time to learn | 10-minute onboarding embedded in an existing huddle |

## 3. Pilot design (post v1.0)

| Element | Plan |
|---|---|
| Scope | One care unit, 15–20 staff, 4 weeks |
| Baseline measure | Time-to-answer and escalation count in week 0 |
| Training | 10-minute huddle demo + one-page card + 3 worked examples |
| Feedback loop | Weekly 15-minute retrospective; in-app "this answer is wrong" flag |
| Success measures | Time-to-answer down ≥ 30%; ≥ 60% weekly active use; zero reported wrong-answer incidents |
| Rollback | Tool withdrawn; policy PDFs remain the system of record throughout |

## 4. Communications

| Audience | Message | Channel | Timing |
|---|---|---|---|
| Staff | "Faster answers, with the clause attached" | Huddle + card | Pilot start |
| Managers | "Fewer escalations, auditable answers" | 1-page brief | Pilot start |
| Privacy officer | "No PHI, redaction before egress" | Governance review | Before pilot |
| Sponsor | "Measured outcome against charter thresholds" | Monthly report | Weekly |

## 5. Training approach

- Demonstrate **one** task, not the feature list: "find the medication documentation clause".
- Teach the refusal behaviour first, so staff learn that "I don't know" is a feature.
- Provide three worked examples with screenshots (synthetic data only).
- Pair each staff member with a champion on their shift for week 1.

## 6. Feedback and iteration

- In-app flag for incorrect answers, triaged weekly.
- Any flagged answer becomes a new evaluation question — this is how the golden set stays alive.
- Publish a change note for every model, prompt or chunking change.

## 7. Measures of adoption success

| Metric | Target |
|---|---|
| Weekly active users (of pilot group) | ≥ 60% |
| Median time-to-answer | ≤ 30 seconds |
| Repeat-use rate week 2 vs week 1 | Increasing |
| Reported wrong-answer incidents | 0 |
| Staff confidence (1–5 survey) | ≥ 4.0 |

## 8. Exit criteria

Adoption is judged successful if time-to-answer falls ≥ 30% with no wrong-answer incidents. If trust is not established after 4 weeks, stop the pilot and publish the findings — a documented negative result is still a credible outcome.
