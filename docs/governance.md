# Governance & Privacy Assessment — `policy-rag`

**Status:** draft (Day 1). Completed on Day 13.

> This assessment describes a portfolio prototype built entirely on synthetic and public documents. It is not a production compliance certification.

## 1. Data classification

| Class | In this project | Handling |
|---|---|---|
| PHI / personal health information | **None** | Explicitly prohibited |
| Personal information (identifiers) | Synthetic only, planted for testing | Redacted before any external call |
| Employer-confidential documents | **None** | Not used |
| Public guidance | Yes | Logged in `data/MANIFEST.md` with source and licence |
| Authored synthetic policies | Yes | Owned by the project, MIT |
| Query logs | Prompts only, from synthetic tests | Stored locally, not committed |

## 2. What leaves the machine

| Stage | Runs locally | Leaves the machine |
|---|---|---|
| PDF parsing | ✅ | ✗ |
| Chunking | ✅ | ✗ |
| Embedding | ✅ (CPU) | ✗ |
| Retrieval | ✅ | ✗ |
| Redaction | ✅ | ✗ |
| Answer generation | ✗ | ✅ redacted question + top-k chunks |
| Evaluation | ✅ orchestration; generation remote | ✅ same as above |

**Key control:** redaction is applied to the assembled prompt after retrieval and before transmission.

## 3. PHIPA / PIPEDA considerations (illustrative)

| Principle | How this project addresses it | Gap for production |
|---|---|---|
| Limiting collection | Only documents required to answer | None material |
| Limiting use and disclosure | No PHI collected; external call carries redacted text | Needs DLP + vendor data-processing agreement |
| Accuracy | Citations validated against source | Needs human review workflow |
| Safeguards | Local index, redaction, role filter | Needs encryption at rest, audit logging, SSO |
| Accountability | Decision log + governance record | Needs named privacy officer sign-off |
| Access control | Simulated role metadata filter | Needs IdP/ACL sync, not a dropdown |

## 4. Known limitations (state these openly)

1. Redaction is heuristic. It removes emails, phone numbers, health-card numbers, dates, postal codes, street addresses, and person names that follow a personal marker ("Resident Jane Doe", "Mr Smith", "Staff member Sarah"). It does **not** reliably catch names in free text without a marker, nor indirect identifiers (a rare diagnosis plus a room number). It is defence in depth, not a guarantee. A baseline run of this project leaked a name for exactly this reason; the pattern set was extended and the limitation is kept in the record.
2. Role filtering is simulated in the UI, not enforced by an identity provider.
3. No audit trail of who asked what.
4. Corpus is synthetic/public, so quality does not generalise to a real policy library.
5. The model can still misread a correctly retrieved clause; citations reduce but do not eliminate that risk.

## 5. What an enterprise deployment would require

- SSO + ACL synchronisation from the document management system (not a UI toggle).
- DLP scanning before egress, plus a vendor agreement covering no-training and retention.
- Immutable audit logging (who, what, which documents were retrieved, which clause was cited).
- Model change control and regression testing on a fixed evaluation set per release.
- Human-in-the-loop for high-risk answer categories.
- A red-team cycle and a published failure register.
- Incident response runbook for a wrong-answer event.

## 6. Residual risk statement

For the prototype, residual risk is **low** because no real personal information is present. For a production pilot, residual risk would be **medium** until items in section 5 are delivered.
