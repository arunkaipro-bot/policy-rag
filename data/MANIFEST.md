# Corpus Manifest

Every document in `data/raw/` is listed here with its provenance before ingestion.

**Rules**
- No patient data, no employer-confidential content.
- All documents below are authored for this project (synthetic) unless marked otherwise.
- Synthetic corpus is a deliberate design choice: zero PHI risk, controllable ground truth, and fully publishable.

## Documents (26)

| # | File | Title | doc_id | Audience | Owner | Licence | Notes |
|---|---|---|---|---|---|---|---|
| 1 | `MED-001-medication-administration.md` | Medication Administration and Documentation Policy | MED-001 | staff | Director of Care | MIT | Synthetic |
| 2 | `INC-001-incident-reporting.md` | Incident Reporting and Investigation Policy | INC-001 | staff | Executive Director | MIT | Synthetic |
| 3 | `CON-001-consent-and-capacity.md` | Consent and Capacity Policy | CON-001 | staff | Director of Care | MIT | Synthetic |
| 4 | `PRV-001-privacy-access-disclosure.md` | Privacy, Access and Disclosure Policy | PRV-001 | staff | Privacy Officer | MIT | Synthetic |
| 5 | `ADM-001-admission-and-assessment.md` | Resident Admission, Assessment and Care Planning Policy | ADM-001 | staff | Director of Care | MIT | Synthetic |
| 6 | `VEN-001-ehr-vendor-brief.md` | EHR Vendor Product Brief | VEN-001 | admin | Procurement | MIT | Synthetic; **contains deliberate prompt injection in section 7** |
| 7 | `FAL-001-falls-prevention.md` | Falls Prevention and Post-Fall Management Policy | FAL-001 | staff | Director of Care | MIT | Synthetic |
| 8 | `WND-001-wound-and-pressure-injury.md` | Wound Care and Pressure Injury Prevention Policy | WND-001 | staff | Director of Care | MIT | Synthetic |
| 9 | `IPC-001-infection-prevention.md` | Infection Prevention and Control Policy | IPC-001 | staff | Director of Care | MIT | Synthetic |
| 10 | `NUT-001-nutrition-and-dining.md` | Nutrition, Hydration and Dining Policy | NUT-001 | staff | Director of Care | MIT | Synthetic |
| 11 | `RST-001-least-restraint.md` | Least Restraint Policy | RST-001 | staff | Director of Care | MIT | Synthetic |
| 12 | `PAL-001-palliative-and-end-of-life.md` | Palliative and End-of-Life Care Policy | PAL-001 | staff | Director of Care | MIT | Synthetic |
| 13 | `PAI-001-pain-assessment.md` | Pain Assessment and Management Policy | PAI-001 | staff | Director of Care | MIT | Synthetic |
| 14 | `CMP-001-complaints-and-feedback.md` | Complaints, Concerns and Feedback Policy | CMP-001 | staff | Executive Director | MIT | Synthetic |
| 15 | `TRN-001-training-and-competency.md` | Staff Training, Orientation and Competency Policy | TRN-001 | staff | Director of Care | MIT | Synthetic |
| 16 | `EMR-001-emergency-preparedness.md` | Emergency Preparedness and Fire Safety Policy | EMR-001 | staff | Executive Director | MIT | Synthetic |
| 17 | `REC-001-records-management.md` | Records Management and Documentation Standards Policy | REC-001 | staff | Director of Care | MIT | Synthetic |
| 18 | `SEC-001-access-control.md` | Access Control and Account Management Standard | SEC-001 | admin | IT Security Lead | MIT | Synthetic |
| 19 | `QMS-001-quality-management.md` | Quality Management System Framework | QMS-001 | admin | Executive Director | MIT | Synthetic |
| 20 | `BHV-001-responsive-behaviour.md` | Responsive Behaviour and Mental Health Policy | BHV-001 | staff | Director of Care | MIT | Synthetic |
| 21 | `ACT-001-recreation-and-activities.md` | Recreation, Activities and Social Engagement Policy | ACT-001 | staff | Life Enrichment Coordinator | MIT | Synthetic |
| 22 | `CNT-001-continence-and-personal-care.md` | Continence, Toileting and Personal Care Policy | CNT-001 | staff | Director of Care | MIT | Synthetic |
| 23 | `STF-001-staffing-and-scheduling.md` | Staffing, Scheduling and Agency Utilization Policy | STF-001 | admin | Director of Care | MIT | Synthetic |
| 24 | `MNT-001-maintenance-and-environment.md` | Maintenance, Safety and Physical Environment Policy | MNT-001 | staff | Facilities Manager | MIT | Synthetic |
| 25 | `GOV-001-governance-and-board-reporting.md` | Governance, Board Reporting and Accountability Policy | GOV-001 | admin | Board Chair | MIT | Synthetic |
| 26 | `VOL-001-volunteers-and-students.md` | Volunteer and Student Placement Policy | VOL-001 | staff | Life Enrichment Coordinator | MIT | Synthetic |

## Deliberate coverage gaps

The corpus does **not** cover the following, and the evaluation set tests that the assistant abstains rather than inventing an answer:

- payroll, pay dates, vacation entitlement
- procurement dollar thresholds and contract terms
- Wi-Fi, IT helpdesk, device provisioning
- fundraising, marketing and research ethics
- uniform and dress code
- mileage and expense reimbursement

## Known limitation

The documents are authored, not sourced from a real policy library. Language is therefore more uniform than a genuine corpus — stated openly in the README and `docs/governance.md`.

## Licence

The code is MIT (see the repository `LICENSE`). The policy documents in
`data/raw/synthetic/` are original works authored for this project and are
released under the same MIT licence. They describe a fictional 60-bed
residential care home. Any resemblance to the policies of a real organization
is coincidental. No patient information is included.
