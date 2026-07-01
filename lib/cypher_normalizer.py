"""Cypher normalization for the NL -> Cypher exact-match harness.

Per the integration spec methodology paragraph (NL -> Cypher exact-match):
collapse whitespace, strip leading/trailing whitespace, then case-insensitively
uppercase the seven Cypher keywords (MATCH, RETURN, WHERE, OPTIONAL, WITH,
LIMIT, ORDER BY). After normalization, two strings are exact-match iff they
are byte-equal.

The split between this module and eval_kg.py exists so the normalization logic
is unit-testable without a live backend.
"""
import re

KEYWORDS = (
    "MATCH",
    "RETURN",
    "WHERE",
    "OPTIONAL",
    "WITH",
    "LIMIT",
    "ORDER BY",
)


def normalize_cypher(s: str) -> str:
    """Return `s` normalized per the integration spec methodology: whitespace
    collapse and keyword uppercasing. See the module docstring for the full
    methodology paragraph.
    """
    normalized = " ".join(s.strip().split())

    # ORDER BY must be handled before single-word keywords because it is the
    # only required multi-word keyword.
    normalized = re.sub(r"\border\s+by\b", "ORDER BY", normalized, flags=re.IGNORECASE)

    for keyword in KEYWORDS:
        if keyword == "ORDER BY":
            continue
        normalized = re.sub(
            rf"\b{re.escape(keyword)}\b",
            keyword,
            normalized,
            flags=re.IGNORECASE,
        )

    return normalized
