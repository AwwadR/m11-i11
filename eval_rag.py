"""RAG grounding-rate evaluation harness for the M11 Integration.

Methodology (RAG grounding rate -- citation-resolves-to-retrieved-chunk):

Filter to the question_ids in the gold fixture (`data/rag_questions.json`).
For each question: (i) call POST /rag/answer; (ii) read the candidate set
from the response's `retrieved` field (each entry carries a `chunk_id`).
A response is grounded iff (a) `response.citations` has length >= 1, AND
(b) every `chunk_id` in `response.citations` is in the candidate set for
the same question. Decline-exclusion: if
`response.answer` is exactly the canonical decline string (case-sensitive,
punctuation-sensitive, exact match against "I cannot answer this from the
available sources."), the question is excluded from the denominator (counted
as "declined", not "ungrounded"). Aggregate as grounding rate = grounded /
(total - declined). Threshold floor: grounding rate >= 0.85. Edge case: if
every question declines, the denominator is 0; the report writes `0.0 (all
declined)` rather than dividing by zero.

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.
"""

import json
import os
from typing import Iterable, Tuple

import httpx

from lib.grounding_scorer import is_decline, is_grounded


API_URL = os.environ.get("API_URL", "http://localhost:8000")
FIXTURE_PATH = os.path.join(os.path.dirname(__file__), "data", "rag_questions.json")


def load_fixture():
    """Return the gold fixture as a list of {question_id, question, k, ...}."""
    with open(FIXTURE_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def _as_list(value):
    return value if isinstance(value, list) else []


def _chunk_id(item) -> str:
    if isinstance(item, dict):
        return str(item.get("chunk_id", ""))
    return str(item)


def _candidate_ids(retrieved: Iterable) -> set:
    return {_chunk_id(item) for item in retrieved if _chunk_id(item)}


def run() -> Tuple[float, list]:
    """Run the harness end-to-end. Returns (grounding_rate, per_question_results)."""
    fixture = load_fixture()

    per_question_results = []
    grounded_count = 0
    denominator = 0

    for item in fixture:
        question_id = str(item["question_id"])
        question = item["question"]
        k = item["k"]
        gold_citation_chunk_ids = item.get("gold_citation_chunk_ids", [])

        error = ""
        response_json = {"answer": "", "citations": [], "retrieved": []}

        try:
            response = httpx.post(
                f"{API_URL.rstrip('/')}/rag/answer",
                json={"question": question, "k": k},
                timeout=60.0,
            )
            response.raise_for_status()
            response_json = response.json()
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"

        citations = _as_list(response_json.get("citations", []))
        retrieved = _as_list(response_json.get("retrieved", []))
        candidates = _candidate_ids(retrieved)

        declined = is_decline(response_json)

        if declined:
            grounded = False
            passed = False
            excluded = True
        else:
            denominator += 1
            grounded = is_grounded(response_json, candidates)
            passed = grounded
            excluded = False

            if grounded:
                grounded_count += 1

        per_question_results.append(
            {
                "question_id": question_id,
                "question": question,
                "k": k,
                "gold_citation_chunk_ids": gold_citation_chunk_ids,
                "answer": response_json.get("answer", ""),
                "citations": citations,
                "retrieved": retrieved,
                "candidate_ids": sorted(candidates),
                "declined": declined,
                "excluded": excluded,
                "grounded": grounded,
                "passed": passed,
                "error": error,
            }
        )

    grounding_rate = grounded_count / denominator if denominator else 0.0
    return grounding_rate, per_question_results


if __name__ == "__main__":
    grounding_rate, rows = run()
    declined = sum(1 for row in rows if row["declined"])
    denominator = sum(1 for row in rows if not row["declined"])

    print(f"RAG grounding rate: {grounding_rate:.3f}")
    print(f"Answered denominator: {denominator}")
    print(f"Declined: {declined}")