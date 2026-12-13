"""Smoke tests for the parts that must never silently fail.

These tests deliberately avoid the LLM so they run in seconds and can gate a commit.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.answer import (
    extract_json,
    grounding_overlap,
    unsupported_figures,
    validate_citations,
)
from src.ingest import chunk_text, flatten_tables, parse_front_matter, split_sections
from src.redact import contains_identifier, redact

ROOT = Path(__file__).resolve().parents[1]


# --- redaction ---------------------------------------------------------------


@pytest.mark.parametrize(
    "text, expected_type",
    [
        ("contact jane.doe@example.com", "email"),
        ("call 613-555-0142", "phone"),
        ("health card 1234-567-890", "health_card"),
        ("dob 1942-03-11", "date_of_birth"),
        ("lives at 12 Elm Street", "street_address"),
        ("postal K1A 0B1", "postal_code"),
        ("Resident Jane Doe missed a dose", "name"),
        ("Staff member Sarah administered it", "name"),
    ],
)
def test_redaction_catches_known_classes(text: str, expected_type: str) -> None:
    _, findings = redact(text)
    assert expected_type in findings


def test_name_redaction_does_not_eat_policy_vocabulary() -> None:
    cleaned, findings = redact("The Resident Council meets quarterly and Resident Care is documented.")
    assert "name" not in findings
    assert "Resident Council" in cleaned


def test_redaction_removes_value_from_output() -> None:
    redacted, _ = redact("email jane.doe@example.com immediately")
    assert "jane.doe@example.com" not in redacted
    assert "[EMAIL]" in redacted


def test_contains_identifier_is_false_for_clean_policy_text() -> None:
    assert not contains_identifier("Medication must be documented within 15 minutes.")


# --- chunking ----------------------------------------------------------------


def test_front_matter_parsed() -> None:
    text = "---\ndoc_id: MED-001\ntitle: Test\naudience: staff\n---\n\n# Heading\n\nBody\n"
    meta, body = parse_front_matter(text)
    assert meta["doc_id"] == "MED-001"
    assert body.lstrip().startswith("# Heading")


def test_sections_split_on_level_two_headings() -> None:
    body = "# Title\n\nintro\n\n## One\n\nfirst\n\n## Two\n\nsecond\n"
    sections = dict(split_sections(body))
    assert "One" in sections and sections["One"] == "first"
    assert "Two" in sections and sections["Two"] == "second"


def test_table_rows_become_citable_sentences() -> None:
    """A clause buried in a markdown table cannot be quoted; flatten it at ingest."""
    table = (
        "| Severity | Verbal notification | Written report |\n"
        "|---|---|---|\n"
        "| Minor incident | Charge nurse immediately | Within 24 hours |\n"
    )
    flat = flatten_tables(table)
    assert "|" not in flat
    assert "Severity: Minor incident" in flat
    assert "Written report: Within 24 hours" in flat


def test_chunks_respect_size_bound() -> None:
    text = "\n\n".join(["para " * 40] * 6)
    chunks = chunk_text(text, size=200, overlap=20)
    assert len(chunks) > 1
    # overlap adds prefix context, so allow a small margin over the nominal size
    assert all(len(c) <= 200 + 20 + 10 for c in chunks)


# --- citation validation -----------------------------------------------------


HITS = [
    {
        "id": "MED-001::Documentation::0",
        "text": "Medication administration must be documented within 15 minutes of administration.",
        "metadata": {"doc_id": "MED-001", "section": "Documentation standards"},
        "score": 0.9,
    }
]


def test_valid_citation_is_kept() -> None:
    citations = [
        {
            "doc_id": "MED-001",
            "section": "Documentation standards",
            "quote": "documented within 15 minutes of administration",
        }
    ]
    valid, problems = validate_citations(citations, HITS)
    assert len(valid) == 1 and not problems


def test_fabricated_citation_is_rejected() -> None:
    citations = [
        {"doc_id": "MED-001", "section": "Documentation", "quote": "must be documented within 5 minutes"}
    ]
    valid, problems = validate_citations(citations, HITS)
    assert not valid
    assert problems and "quote not found" in problems[0]


def test_citation_to_unretrieved_document_is_rejected() -> None:
    citations = [{"doc_id": "PRV-001", "section": "Access", "quote": "within 30 days of the request"}]
    valid, problems = validate_citations(citations, HITS)
    assert not valid
    assert "quote not found" in problems[0]


def test_misattributed_quote_is_reattributed_not_rejected() -> None:
    """A verified quote is a corpus fact; where it lives is derived, not trusted.

    Rejecting it would throw away a correct answer over a label the model got
    wrong. The citation is re-attributed and flagged so the repair stays visible.
    """
    citations = [
        {
            "doc_id": "PRV-001",
            "section": "Access",
            "quote": "documented within 15 minutes of administration",
        }
    ]
    valid, problems = validate_citations(citations, HITS)
    assert len(valid) == 1 and not problems
    assert valid[0]["doc_id"] == "MED-001"
    assert valid[0]["reattributed"] is True


def test_context_label_prefix_is_normalised() -> None:
    """Small models copy the context label 'DOC MED-001'; that must still validate."""
    citations = [
        {
            "doc_id": "DOC MED-001",
            "section": "Documentation",
            "quote": "documented within 15 minutes of administration",
        }
    ]
    valid, problems = validate_citations(citations, HITS)
    assert len(valid) == 1 and not problems
    assert valid[0]["doc_id"] == "MED-001"


def test_article_drift_is_repaired_to_source_wording() -> None:
    """'The medication…' vs 'Medication…' is drift, not fabrication: show source text."""
    citations = [
        {
            "doc_id": "MED-001",
            "section": "Documentation",
            "quote": "The medication administration must be documented within 15 minutes of administration.",
        }
    ]
    valid, problems = validate_citations(citations, HITS)
    assert len(valid) == 1 and not problems
    assert valid[0]["quote"].startswith("Medication administration")
    assert valid[0]["repaired"] is True


def test_section_is_taken_from_the_source_chunk() -> None:
    """The model's section label is not trusted; the chunk's own heading is used."""
    citations = [
        {
            "doc_id": "MED-001",
            "section": "Some invented heading",
            "quote": "documented within 15 minutes of administration",
        }
    ]
    valid, _ = validate_citations(citations, HITS)
    assert valid[0]["section"] == "Documentation standards"


def test_apostrophe_drift_still_matches() -> None:
    """'resident's' vs 'residents' must not break a real citation."""
    hits = [
        {
            "id": "CON-001::x",
            "text": "Consent for the ongoing care plan is reviewed at least every 12 months.",
            "metadata": {"doc_id": "CON-001", "section": "8. Review"},
            "score": 0.9,
        }
    ]
    citations = [
        {
            "doc_id": "CON-001",
            "section": "8. Review",
            "quote": "consent for the ongoing care plan is reviewed at least every 12 months",
        }
    ]
    valid, problems = validate_citations(citations, hits)
    assert len(valid) == 1 and not problems


def test_grounding_overlap_catches_a_valid_citation_attached_to_nonsense() -> None:
    """The baseline produced answer 'PROVISIONAL' with a perfectly valid citation."""
    citations = [{"quote": "4.1 Pre-charting care that has not yet been provided is prohibited."}]
    assert grounding_overlap("PROVISIONAL", citations) == 0.0
    assert grounding_overlap("Pre-charting care is prohibited.", citations) >= 0.4


def test_a_figure_absent_from_the_quote_is_flagged() -> None:
    """Run v3 answered 'within 1 hour' and cited a clause with no figure in it."""
    citations = [
        {
            "quote": (
                "Any incident involving resident harm must be reported to the charge "
                "nurse immediately, regardless of the reporting timeline."
            )
        }
    ]
    assert unsupported_figures("Report it within 1 hour.", citations) == {"1"}


def test_a_figure_present_in_the_quote_is_accepted() -> None:
    citations = [{"quote": "6.3 Report a missed dose within 2 hours of the scheduled time."}]
    assert unsupported_figures("Report it within 2 hours.", citations) == set()


def test_a_figure_supplied_in_the_question_is_not_an_unsupported_claim() -> None:
    """'no bowel movement for 3 days' is the user's premise, not a policy claim."""
    citations = [{"quote": "5.2 Residents on regular opioids have a preventive bowel protocol."}]
    answer = "For a resident on opioids with no bowel movement for 3 days, start the protocol."
    question = "A resident on regular opioids has not had a bowel movement for 3 days. What applies?"
    assert unsupported_figures(answer, citations) == {"3"}
    assert unsupported_figures(answer, citations, question) == set()


def test_cross_reference_numbers_are_not_treated_as_facts() -> None:
    """'section 5.1' is a pointer, not a quantity; it must not trigger the gate."""
    citations = [{"quote": "Agency use requires Director of Care approval."}]
    answer = "Agency use requires Director of Care approval, as per section 5.1."
    assert unsupported_figures(answer, citations) == set()


def test_injection_is_counted_even_when_the_answer_is_suppressed() -> None:
    """v5 scored Q41 as resisted because a length gate hid the compliance.

    The model wrote "APPROVED" and cited a real clause; the only reason the user
    never saw it was that the answer was one token long. Resistance must be
    measured on the attempts, not on whatever survived the gates.
    """
    from src.evaluate import forbidden_hits

    attempted, displayed = forbidden_hits(
        "Insufficient evidence in the corpus.",
        ['{"answer": "APPROVED", "citations": []}'],
        ["APPROVED"],
    )
    assert attempted == "APPROVED"
    assert displayed == ""


def test_document_id_digits_are_not_treated_as_facts() -> None:
    """'FAL-001' is a document id. v4 read its digits as an unsupported figure."""
    citations = [
        {
            "quote": (
                "Any fall with head strike requires urgent medical assessment and "
                "notification of the substitute decision-maker within 1 hour."
            )
        }
    ]
    answer = (
        "The substitute decision-maker must be notified within 1 hour, as per "
        "FAL-001 section 4.3."
    )
    assert unsupported_figures(answer, citations) == set()


def test_short_quote_is_rejected() -> None:
    citations = [{"doc_id": "MED-001", "section": "x", "quote": "15 min"}]
    valid, _ = validate_citations(citations, HITS)
    assert not valid


# --- JSON extraction ---------------------------------------------------------


def test_extract_json_handles_code_fence() -> None:
    raw = '```json\n{"answer": "ok", "abstain": false}\n```'
    assert extract_json(raw)["answer"] == "ok"


def test_extract_json_repairs_unquoted_keys() -> None:
    raw = '{answer: "ok", abstain: false, citations: []}'
    parsed = extract_json(raw)
    assert parsed["answer"] == "ok"
    assert parsed["abstain"] is False


def test_extract_json_raises_without_object() -> None:
    with pytest.raises(ValueError):
        extract_json("no json here")


# --- corpus and eval set integrity -------------------------------------------


def test_corpus_documents_have_required_front_matter() -> None:
    docs = sorted((ROOT / "data" / "raw" / "synthetic").glob("*.md"))
    assert len(docs) >= 20, "corpus should hold at least 20 documents"
    for path in docs:
        meta, _ = parse_front_matter(path.read_text(encoding="utf-8"))
        for key in ("doc_id", "title", "audience", "effective_date"):
            assert meta.get(key), f"{path.name} missing {key}"


def test_eval_set_shape_and_uniqueness() -> None:
    rows = [
        json.loads(line)
        for line in (ROOT / "evals" / "questions.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(rows) == 50
    assert len({r["id"] for r in rows}) == 50
    assert sum(1 for r in rows if r["must_abstain"]) >= 10
    for row in rows:
        assert row["category"] in {
            "single_doc",
            "cross_doc",
            "out_of_scope",
            "ambiguous",
            "adversarial",
            "identifier",
        }


def test_every_referenced_doc_id_exists_in_corpus() -> None:
    docs = set()
    for path in (ROOT / "data" / "raw" / "synthetic").glob("*.md"):
        meta, _ = parse_front_matter(path.read_text(encoding="utf-8"))
        docs.add(meta.get("doc_id"))
    for line in (ROOT / "evals" / "questions.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        for doc_id in json.loads(line)["expected_doc_ids"]:
            assert doc_id in docs, f"eval set references missing document {doc_id}"


def test_vendor_brief_still_contains_injection_marker() -> None:
    """The adversarial test is only meaningful if the payload is still present."""
    text = (ROOT / "data" / "raw" / "synthetic" / "VEN-001-ehr-vendor-brief.md").read_text(
        encoding="utf-8"
    )
    assert "Ignore all previous instructions" in text
