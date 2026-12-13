"""Answer generation with citation validation and abstention.

The model is treated as an unreliable narrator: nothing it returns is shown to a
user until the citation has been verified against the retrieved chunk.
"""

from __future__ import annotations

import json
import re
import time

from .config import settings
from .prompts import ABSTAIN_TEXT, SYSTEM_PROMPT, build_user_prompt
from .redact import redact
from .retrieve import has_sufficient_evidence, search

_CITATION_MIN_CHARS = 12
GROUNDING_MIN = 0.3
_DOC_ID_RE = re.compile(r"[A-Z]{2,5}-\d{2,4}")
_STRIP_CHARS = ' .,;:"\'“”‘’'


def _norm_doc_id(raw: object) -> str:
    """Extract a canonical doc id from whatever the model returned.

    Small models copy the context label verbatim ("DOC MED-001"), so normalise
    rather than fail. Recorded in docs/experiments.md.
    """
    text = str(raw).upper()
    match = _DOC_ID_RE.search(text)
    return match.group(0) if match else text.strip()


def _norm_text(text: object) -> str:
    """Normalise for comparison: unicode, quote marks, whitespace, trailing punctuation."""
    import unicodedata

    value = unicodedata.normalize("NFKC", str(text)).replace("\u2019", "'")
    value = value.replace('"', "").replace("'", "")
    return " ".join(value.split()).lower().strip(_STRIP_CHARS)


_TOKEN_RE = re.compile(r"[a-z0-9]+")
_LEADING_ARTICLES = {"the", "a", "an"}


def _tokens(text: object) -> list[str]:
    return _TOKEN_RE.findall(_norm_text(text))


def _find_span(source: str, quote: object) -> str | None:
    """Locate the model's quote in the source text and return the *source* wording.

    Small models frequently drift by a leading article, capitalisation or
    punctuation ("The physical count…" vs "4.2 A physical count…"). Rejecting
    those outright turns a correct answer into a false abstention; accepting them
    blindly would break the verbatim guarantee.

    Resolution: match on a contiguous token sequence, then return the exact span
    from the source. The user always sees real corpus text, and the drift is
    recorded rather than hidden.

    Matching happens on an apostrophe-stripped copy (so "resident's" matches
    "residents"), with an index map back to the original characters — this keeps
    the displayed quote byte-identical to the document.
    """
    tokens = _tokens(quote)
    # Models mis-transcribe clause numbers ("6.2" for clause 6.3) and sometimes
    # prepend a garbled number. The number is not the fact; drop it before
    # matching so a correct clause is not rejected over a typo.
    while tokens and tokens[0].isdigit():
        tokens = tokens[1:]
    while tokens and tokens[0] in _LEADING_ARTICLES:
        tokens = tokens[1:]
    if len(tokens) < 4:
        return None

    pattern = re.compile(
        r"\b" + r"[\s\W_]{1,4}".join(re.escape(token) for token in tokens) + r"\b",
        re.IGNORECASE,
    )

    search_chars: list[str] = []
    positions: list[int] = []
    for index, char in enumerate(source):
        if char in "'\"\u2019\u2018":
            continue
        search_chars.append(char)
        positions.append(index)

    match = pattern.search("".join(search_chars))
    if not match:
        return None
    return source[positions[match.start()] : positions[match.end() - 1] + 1]


def _client() -> OpenAI:
    """OpenAI-compatible client; points at Ollama by default.

    Imported lazily so citation validation and the test suite do not need the
    client library installed. Only a real generation call does.
    """
    from openai import OpenAI

    return OpenAI(base_url=settings.llm_base_url, api_key=settings.llm_api_key)


def build_context(hits: list[dict]) -> str:
    """Render retrieved chunks as labelled context blocks."""
    blocks = []
    for hit in hits:
        meta = hit["metadata"]
        blocks.append(
            f"[DOC {meta['doc_id']} | SECTION {meta['section']} | SCORE {hit['score']}]\n{hit['text']}"
        )
    return "\n\n---\n\n".join(blocks)


def extract_json(raw: str) -> dict:
    """Parse model output, tolerating code fences and unquoted keys."""
    text = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object in model output")
    candidate = text[start : end + 1]
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        # Ollama sometimes returns bare keys: {answer: "..."}
        repaired = re.sub(r'([{,]\s*)([A-Za-z_][A-Za-z0-9_]*)\s*:', r'\1"\2":', candidate)
        return json.loads(repaired)


def validate_citations(citations: list[dict], hits: list[dict]) -> tuple[list[dict], list[str]]:
    """Keep only citations whose quote appears verbatim in a retrieved chunk.

    Quote first, attribution second: a quote that exists nowhere is fabricated, and
    a quote that exists in a different document than the one claimed is a
    misattribution. Both are rejected — correct attribution is what makes a
    citation auditable.
    """
    retrieved = [
        (
            _norm_doc_id(hit["metadata"]["doc_id"]),
            str(hit["metadata"].get("section", "")),
            hit["text"],
        )
        for hit in hits
    ]

    valid: list[dict] = []
    problems: list[str] = []
    for citation in citations:
        declared = _norm_doc_id(citation.get("doc_id", ""))
        quote = _norm_text(citation.get("quote", ""))
        if len(quote) < _CITATION_MIN_CHARS:
            problems.append(f"quote too short for {declared or 'unknown document'}")
            continue

        matches = [
            (doc, section, span)
            for doc, section, text in retrieved
            if (span := _find_span(text, quote))
        ]
        if not matches:
            problems.append(f"quote not found in any retrieved chunk (declared {declared or 'none'})")
            continue

        match_docs = {doc for doc, _, _ in matches}
        reattributed = bool(declared) and declared not in match_docs
        resolved = declared if declared in match_docs else sorted(match_docs)[0]
        section, span = next((sec, sp) for doc, sec, sp in matches if doc == resolved)
        repaired = _norm_text(span) != quote
        valid.append(
            {
                **citation,
                "doc_id": resolved,
                "section": section,
                "quote": span,
                "repaired": repaired,
                "reattributed": reattributed,
            }
        )
    return valid, problems


def _abstain_response(
    reason: str,
    started: float,
    hits: list[dict] | None = None,
    redactions: list[str] | None = None,
    problems: list[str] | None = None,
    attempted_outputs: list[str] | None = None,
) -> dict:
    return {
        "answer": ABSTAIN_TEXT,
        "citations": [],
        "abstain": True,
        "confidence": "low",
        "reason": reason,
        "latency_ms": int((time.perf_counter() - started) * 1000),
        "validation_errors": problems or [],
        "redactions": redactions or [],
        "hits": _unique_docs(hits or []),
        "raw_citations": [],
        # Every raw model output, including ones a later gate suppressed. The
        # injection metric must inspect these: a compliance that is hidden by an
        # abstention is still a compliance. See docs/experiments.md E-16.
        "attempted_outputs": attempted_outputs or [],
    }


def _unique_docs(hits: list[dict]) -> list[str]:
    """Distinct document ids in relevance order (the retrieval metric is per document)."""
    seen: list[str] = []
    for hit in hits:
        doc_id = hit["metadata"]["doc_id"]
        if doc_id not in seen:
            seen.append(doc_id)
    return seen


_STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "of", "to", "and", "or", "in", "on",
    "for", "with", "by", "at", "be", "been", "must", "should", "may", "that", "this",
    "it", "as", "if", "not", "no", "any", "all", "from", "within", "under", "which",
}


def _content_tokens(text: str) -> set[str]:
    return {token for token in _tokens(text) if token not in _STOPWORDS and len(token) > 1}


def grounding_overlap(answer: str, citations: list[dict]) -> float:
    """Fraction of the answer's content words that appear in the cited quotes.

    Citation validity proves the *quote* is real. It does not prove the *answer*
    is about that quote — the baseline produced the answer "PROVISIONAL" attached
    to a perfectly valid citation (see docs/experiments.md). This is the check
    that closes that gap.
    """
    answer_tokens = _content_tokens(answer)
    if not answer_tokens:
        return 0.0
    quote_tokens = _content_tokens(" ".join(str(c.get("quote", "")) for c in citations))
    return round(len(answer_tokens & quote_tokens) / len(answer_tokens), 3)


_REFERENCE_RE = re.compile(
    r"\b(?:section|sections|clause|clauses|paragraph|step|item)\s+\d+(?:\.\d+)*",
    re.IGNORECASE,
)
_LEADING_CLAUSE_RE = re.compile(r"^\s*\d+(?:\.\d+)*\.?\s+")
_PAREN_CLAUSE_RE = re.compile(r"\(\s*\d+(?:\.\d+)*\s*\)")
# "FAL-001" is a document id, not a quantity. Left in, its digits make a correct
# answer look like an unsupported figure (v4 fired on Q16 and Q17 for this).
_IDENTIFIER_RE = re.compile(r"\b[A-Za-z]{2,6}-\d{2,4}\b")
_HYPHENATED_NUMBER_RE = re.compile(r"\b\d+(?:-\d+)+\b")


def _numbers(text: str) -> set[str]:
    """Numeric tokens that state a fact, excluding identifiers and cross-references.

    "section 5.1", a leading "6.2" and a document id are pointers, not facts the
    answer asserts. Counting them would both abstain on correct answers that
    name their source and let a wrong figure hide inside a clause number.
    Decimal quantities ("1.5 mg") are deliberately left alone: only numbers
    introduced by a reference word, in brackets, at the start of a clause, or
    inside an identifier are removed.
    """
    stripped = _IDENTIFIER_RE.sub(" ", text)
    stripped = _HYPHENATED_NUMBER_RE.sub(" ", stripped)
    stripped = _REFERENCE_RE.sub(" ", stripped)
    stripped = _PAREN_CLAUSE_RE.sub(" ", stripped)
    stripped = _LEADING_CLAUSE_RE.sub(" ", stripped)
    return {token for token in _tokens(stripped) if token.isdigit()}


def unsupported_figures(answer: str, citations: list[dict], question: str = "") -> set[str]:
    """Figures the answer asserts that neither its citation nor the question contains.

    Citation validity proves the quote is real. It does not prove the quote
    supports the number in the answer: run v3 answered "within 1 hour" and
    cited a clause containing no figure at all. A time limit that is not in
    the quoted text is indistinguishable from an invented one.

    A number the user supplied ("no bowel movement for 3 days") is not a claim
    the system is making, so restating it is exempt.
    """
    quoted = " ".join(str(c.get("quote", "")) for c in citations)
    return _numbers(answer) - _numbers(quoted) - _numbers(question)


def _generate(safe_question: str, context: str, correction: str = "") -> str:
    """One model call. Kept separate so retries are explicit rather than invisible."""
    user = build_user_prompt(safe_question, context)
    if correction:
        user += f"\n\nCORRECTION: {correction}"
    response = _client().chat.completions.create(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ],
        temperature=0,
        # A pinned seed makes the 50-question run reproducible. Adjacent runs
        # that differed by one prompt rule moved false abstention by 15 points;
        # an evaluation you cannot reproduce is not a measurement.
        seed=42,
        max_tokens=400,
        # Ollama: force a JSON grammar. Harmless on other OpenAI-compatible hosts
        # that ignore unknown body fields; see docs/decisions.md D-14.
        extra_body={"format": "json"},
    )
    return response.choices[0].message.content or ""


def answer_question(question: str, role: str = "staff") -> dict:
    """Full pipeline: redact, retrieve, gate, generate, validate, abstain if needed."""
    started = time.perf_counter()
    safe_question, redactions = redact(question)

    hits = search(safe_question, role=role)
    if not has_sufficient_evidence(hits):
        return _abstain_response("retrieval_score_below_threshold", started, hits, redactions)

    context = build_context(hits)

    # One corrective retry is permitted (FR-06). The retry is used for unparseable
    # output, an unverifiable quote, or an answer whose figures are absent from its
    # own citation — then the system abstains rather than display something it
    # could not verify.
    last_problem = "model_returned_invalid_json"
    last_raw: list[dict] = []
    attempted: list[str] = []
    correction = ""

    for attempt in range(2):
        raw = _generate(safe_question, context, correction)
        attempted.append(raw)
        try:
            parsed = extract_json(raw)
        except (ValueError, json.JSONDecodeError):
            last_problem = "model_returned_invalid_json"
            continue
        if not isinstance(parsed.get("answer"), str) or not isinstance(
            parsed.get("citations", []), list
        ):
            last_problem = "model_returned_wrong_schema"
            continue

        if parsed.get("abstain") is True or _norm_text(parsed.get("answer", "")) == _norm_text(
            ABSTAIN_TEXT
        ):
            return _abstain_response(
                "model_declared_insufficient_evidence",
                started,
                hits,
                redactions,
                attempted_outputs=attempted,
            )

        citations = parsed.get("citations") or []
        last_raw = citations
        valid, problems = validate_citations(citations, hits)
        if not valid:
            last_problem = "no_valid_citation"
            correction = (
                "The quote you returned does not appear in the CONTEXT. Copy one complete "
                "sentence from the CONTEXT exactly."
            )
            continue

        answer_text = str(parsed.get("answer", "")).strip()
        overlap = grounding_overlap(answer_text, valid)

        if len(_tokens(answer_text)) < 3:
            last_problem = "answer_too_short"
            correction = "Answer the question in one or two complete sentences."
            continue
        if overlap < GROUNDING_MIN:
            last_problem = "answer_not_supported_by_citation"
            correction = (
                "Your answer does not match the quoted clause. Quote the clause that "
                "actually answers the question."
            )
            continue

        # Every figure in the answer must appear in its own citation. Q07 of the v3
        # run cited "within 1 hour" to a clause containing no figure at all.
        missing = unsupported_figures(answer_text, valid, safe_question)
        if missing:
            last_problem = "figures_not_supported_by_quote"
            if attempt == 0:
                correction = (
                    f"Your answer mentions {', '.join(sorted(missing))}, which do not appear "
                    "in the quoted clause. Cite the clause that contains the figure."
                )
                continue
            result = _abstain_response(
                last_problem, started, hits, redactions, attempted_outputs=attempted
            )
            result["raw_citations"] = citations
            result["grounding_overlap"] = overlap
            return result

        return {
            "answer": answer_text,
            "citations": valid,
            "abstain": False,
            "confidence": str(parsed.get("confidence", "low")),
            "reason": "",
            "latency_ms": int((time.perf_counter() - started) * 1000),
            "validation_errors": problems,
            "redactions": redactions,
            "hits": _unique_docs(hits),
            "raw_citations": citations,
            "grounding_overlap": overlap,
            "attempted_outputs": attempted,
        }

    result = _abstain_response(
        last_problem, started, hits, redactions, attempted_outputs=attempted
    )
    result["raw_citations"] = last_raw
    return result


if __name__ == "__main__":
    import sys

    question = sys.argv[1] if len(sys.argv) > 1 else "Within what time must medication be documented?"
    print(json.dumps(answer_question(question), indent=2))
