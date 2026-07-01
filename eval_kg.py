"""NL -> Cypher exact-match evaluation harness for the M11 Integration.

Methodology (NL -> Cypher exact-match -- post-normalization string equality):

Filter predictions to the question_ids in the gold fixture
(`data/kg_questions.json`). Normalize both predicted Cypher and gold Cypher
using `re.sub(r"\\s+", " ", s).strip()` (whitespace collapse + leading/trailing
strip), then uppercase the seven Cypher keywords MATCH, RETURN, WHERE,
OPTIONAL, WITH, LIMIT, ORDER BY in both strings using case-insensitive
substitution. Exact-match = the normalized predicted string equals the
normalized gold string. Aggregate as fraction of questions where exact-match
is True. Exclude from the denominator any question for which the `/kg/query`
endpoint returned HTTP 422 with `UnsupportedQueryError` (the W9B mapper's
documented "not supported by the bounded schema" response). Threshold floor:
exact-match >= 0.80. Tie-breaking: not applicable (the comparison is binary).

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.
"""

import json
import os
from typing import Tuple

import httpx

from lib.cypher_normalizer import normalize_cypher


API_URL = os.environ.get("API_URL", "http://localhost:8000")
FIXTURE_PATH = os.path.join(os.path.dirname(__file__), "data", "kg_questions.json")


def load_fixture():
    """Return the gold fixture as a list of {question_id, question, gold_cypher}."""
    with open(FIXTURE_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def _response_text(response: httpx.Response) -> str:
    text = getattr(response, "text", "")
    if text:
        return text

    try:
        return json.dumps(response.json())
    except Exception:
        return ""


def _is_unsupported_query(response: httpx.Response) -> bool:
    return response.status_code == 422


def _extract_cypher(response_json: dict) -> str:
    value = response_json.get("cypher", "")
    return str(value) if value is not None else ""


def run() -> Tuple[float, list]:
    """Run the harness end-to-end. Returns (exact_match_rate, per_question_results)."""
    fixture = load_fixture()

    per_question_results = []
    matched_count = 0
    denominator = 0

    for item in fixture:
        question_id = str(item["question_id"])
        question = item["question"]
        gold_cypher = item["gold_cypher"]
        normalized_gold = normalize_cypher(gold_cypher)

        predicted_cypher = ""
        normalized_prediction = ""
        status_code = None
        error = ""
        excluded = False
        passed = False

        try:
            response = httpx.post(
                f"{API_URL.rstrip('/')}/kg/query",
                json={"question": question},
                timeout=60.0,
            )
            status_code = response.status_code

            if _is_unsupported_query(response):
                excluded = True
                error = _response_text(response)
            elif response.status_code >= 500:
                denominator += 1
                error = _response_text(response)
            else:
                response.raise_for_status()
                response_json = response.json()

                predicted_cypher = _extract_cypher(response_json)
                normalized_prediction = normalize_cypher(predicted_cypher)

                denominator += 1
                passed = normalized_prediction == normalized_gold

                if passed:
                    matched_count += 1

        except Exception as exc:
            denominator += 1
            error = f"{type(exc).__name__}: {exc}"

        per_question_results.append(
            {
                "question_id": question_id,
                "question": question,
                "gold_cypher": gold_cypher,
                "predicted_cypher": predicted_cypher,
                "normalized_gold": normalized_gold,
                "normalized_prediction": normalized_prediction,
                "status_code": status_code,
                "excluded": excluded,
                "passed": passed,
                "error": error,
            }
        )

    exact_match_rate = matched_count / denominator if denominator else 0.0
    return exact_match_rate, per_question_results


if __name__ == "__main__":
    exact_match_rate, rows = run()
    excluded = sum(1 for row in rows if row["excluded"])
    denominator = sum(1 for row in rows if not row["excluded"])

    print(f"KG exact-match rate: {exact_match_rate:.3f}")
    print(f"Supported denominator: {denominator}")
    print(f"Excluded 422 unsupported: {excluded}")