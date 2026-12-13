"""Identifier redaction applied before any text leaves the machine.

This is a heuristic defence-in-depth layer, not a guarantee. Its limitations are
documented in docs/governance.md.
"""

from __future__ import annotations

import re

# Patterns are ordered from most specific to least specific.
PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"), "[EMAIL]"),
    ("phone", re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b"), "[PHONE]"),
    ("health_card", re.compile(r"\b\d{4}[-\s]\d{3}[-\s]\d{3}\b"), "[HEALTH_CARD]"),
    ("ohip", re.compile(r"\b\d{10}\b"), "[HEALTH_CARD]"),
    ("date_of_birth", re.compile(r"\b(?:19|20)\d{2}-\d{2}-\d{2}\b"), "[DATE]"),
    ("postal_code", re.compile(r"\b[A-Za-z]\d[A-Za-z][ -]?\d[A-Za-z]\d\b"), "[POSTAL_CODE]"),
    ("street_address", re.compile(r"\b\d{1,5}\s+[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\s(?:Street|St|Road|Rd|Avenue|Ave|Drive|Dr|Crescent|Cres|Lane|Ln|Boulevard|Blvd)\b"), "[ADDRESS]"),
]


# Person names are the hardest class: a regex cannot know what a name is. These
# patterns only fire after an explicit personal marker ("Resident", "Mr", "Staff
# member"), which keeps them from eating policy vocabulary. See docs/governance.md.
NAME_PATTERNS: list[re.Pattern[str]] = [
    re.compile(
        r"\b(?:Resident|resident|Client|client|Mr|Mrs|Ms|Miss|Dr)\.?\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b"
    ),
    re.compile(r"\b(?:Staff member|staff member|Employee|employee|Caregiver|caregiver)\s+([A-Z][a-z]+)\b"),
]

# Words that follow a personal marker in policy prose but are not names.
NAME_BLOCKLIST = {
    "Council", "Rights", "Care", "Board", "Family", "Admission", "Assessment",
    "Consent", "Privacy", "Quality", "Incident", "Falls", "Wound", "Nutrition",
    "Medication", "Records", "Staffing", "Training", "Emergency", "Governance",
    "Volunteer", "Maintenance", "Palliative", "Restraint", "Infection",
    "Continence", "Recreation", "Access", "Duty", "Safety",
}


def _redact_names(text: str) -> tuple[str, bool]:
    """Replace 'Resident Jane Doe' / 'Mr Smith' style names with [NAME]."""
    found = False

    for pattern in NAME_PATTERNS:
        def replace(match: re.Match[str]) -> str:
            nonlocal found
            first = match.group(1).split()[0]
            if first in NAME_BLOCKLIST:
                return match.group(0)
            found = True
            return "[NAME]"

        text = pattern.sub(replace, text)
    return text, found


def redact(text: str) -> tuple[str, list[str]]:
    """Return the redacted text and the list of identifier types found."""
    findings: list[str] = []
    result, name_found = _redact_names(text)
    if name_found:
        findings.append("name")
    for name, pattern, placeholder in PATTERNS:
        if pattern.search(result):
            findings.append(name)
            result = pattern.sub(placeholder, result)
    return result, findings


def contains_identifier(text: str) -> bool:
    """True if any known identifier pattern is present."""
    return any(p.search(text) for _, p, _ in PATTERNS)
