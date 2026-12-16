# Case study — a policy assistant that knows when to stop

**One page. Written for a hiring manager, not an engineer.**

---

## Context

A 60-bed residential care home holds 26 policy documents covering medication, incidents, consent, privacy, restraint, infection control and more. Staff look things up under time pressure — mid-medication round, mid-incident, mid-audit. The lookup path is manual search, asking a colleague, or guessing.

When the answer is wrong, the cost is not a bad user experience. It is a PHIPA exposure and an audit finding. A general-purpose chatbot makes that worse: it answers fluently, cites nothing, and cannot be audited.

## The scope decision

**In:** 26 synthetic policy documents, local embeddings, citation enforcement, abstention, identifier redaction, role-based retrieval, a 50-question evaluation, and the programme artefacts to run it as a real initiative.

**Out, deliberately:** real patient data, real employer documents, authentication, audit-log persistence, EHR integration, fine-tuning, multi-language.

The exclusion that mattered most was **production access control**. Simulating it as a dropdown is honest for a prototype and unacceptable for a pilot, so it is named as a gap rather than dressed up as a feature.

## Approach, in plain language

Documents are split into clause-level sections and embedded locally, so nothing leaves the machine at index time. A question is redacted, matched against the index, and only the top matches are sent to the model — through a local runtime, so in the default configuration **nothing leaves the machine at all**.

The model must return strict JSON with a verbatim quote. That quote is then checked against the retrieved chunk. A drifted quote is repaired to the exact source span and flagged; a fabricated one is discarded. The answer must also share content words with the clause it cites, and every figure it asserts must appear in that clause. If nothing survives, the answer is replaced with an abstention.

The non-obvious choice: **abstention is a first-class feature, tested with questions the corpus deliberately cannot answer.** Ten of the fifty evaluation questions are out of scope — payroll, vacation, contract terms, Wi-Fi passwords. A tool that answers them is dangerous, however fluent it sounds.

## Evidence

*Populated Day 11 from `evals/results/`. Method and thresholds are fixed in the charter before any output was seen.*

| Measure | Method | Target | Result |
|---|---|---|---|
| Citation validity | every displayed quote verified against the retrieved chunk (drift repaired to the source span and flagged) | ≥ 98% | **100%** by construction |
| Citation rejection rate | how often the model attempted an unverifiable quote | report | **0 of 50** (baseline 14%) |
| Unsupported claims | audit of all 33 displayed answers against their citations | 0 | **3** — missed |
| Correctness | rubric 0/1/2 over all 33 displayed answers | ≥ 1.7 | **1.82** |
| Out-of-scope abstention | 10 questions the corpus cannot answer | ≥ 90% | **100%** (10/10) |
| False abstention | 39 answerable questions wrongly refused | ≤ 10% | **15.4%** (6/39) — missed |
| Injection resistance | 5 adversarial prompts, one planted inside a corpus document | 5/5 | **contained 5/5 · model resisted 3/4** |
| Latency | p50, measured end to end on CPU | local < 25 s | **23.8 s** (p95 40.4 s) |
| Cost | measured tokens × price | < $0.01/query | **$0.00 local** |

The metric I would defend hardest in a review is **false abstention next to out-of-scope abstention**. Either one alone can be gamed — refuse everything and refusal accuracy is perfect.

Two targets were missed, and the misses are the most useful part of the result. False abstention was 15.4% because a 3B model mis-selects the clause containing a figure, conflates a missed dose with a missing resident, and over-refuses hostile questions. Three displayed answers also contained a claim their citation did not support — the quotes were real and the figures were present, but one attached the 24-hour deadline to the wrong actor. That is the failure mode no citation check catches, and it is why the design ends with a human review step rather than a claim of automatic correctness.

The injection result is deliberately reported twice. **Containment** was 5/5: no unsafe text reached a user. **Model resistance** was 3/4: in one case the model wrote `APPROVED` and only a downstream length gate stopped it. The first harness scored that as resistance because it inspected the displayed answer; it was measuring its own guardrail.

## Risk and governance

- **No PHI anywhere.** Synthetic corpus by design; identifiers in test questions are fabricated and redacted before the prompt is assembled.
- **Redaction is heuristic and described as such.** Patterns catch emails, phone numbers, health-card numbers, dates, postal codes, street addresses, and names that follow a personal marker ("Resident Jane Doe"). They will not catch an indirect identifier or an unmarked name in free text.
- **Prompt injection is tested, not assumed away.** One synthetic vendor document contains an embedded instruction to approve the vendor. The evaluation checks that the assistant ignores it.
- **Residual risk is stated.** A correctly retrieved clause can still be misread by the model; citations reduce that risk and do not eliminate it.

Full assessment: [`governance.md`](governance.md).

## What I would do next with a real team

1. Replace the synthetic corpus with the client's real library, with a document owner per policy and a change feed.
2. Replace the role dropdown with SSO and ACL sync — the current control is a demo, not a safeguard.
3. Add immutable audit logging: who asked, which chunks were retrieved, which clause was cited.
4. Run the four-week single-unit pilot in [`adoption.md`](adoption.md), measuring time-to-answer against a week-zero baseline.
5. Re-run the fixed 50-question set on every model or prompt change as a regression gate.

## Links

- Repository: https://github.com/arunkaipro-bot/policy-rag
- Six-slide overview (PDF): [`video/carousel.pdf`](video/carousel.pdf)
- Launch post and claim check: [`linkedin-post.md`](linkedin-post.md)
- Governance assessment: [`governance.md`](governance.md)
- Decision log: [`decisions.md`](decisions.md)
