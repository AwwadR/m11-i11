"""NER F1 evaluation harness for the M11 Integration.

Methodology (NER F1 -- token-level entity exact-match):

Filter the predictions to the document_ids present in the gold fixture
(`data/ner_conll30.json`); discard predictions for any other document_id. An
entity is a true positive (TP) iff a gold entity with the same `entity_text`
AND the same `entity_label` exists in the same `document_id` (string-equality
on `entity_text`; string-equality on `entity_label`; whitespace is not
normalized -- the M6 NER pipeline already returns trimmed entity text). An
entity in predictions with no matching gold entity is a false positive (FP).
A gold entity with no matching prediction is a false negative (FN). Compute
precision = TP / (TP + FP), recall = TP / (TP + FN), F1 = 2*P*R / (P + R).
Aggregate micro-averaged across documents -- sum TPs / FPs / FNs across all 30
documents, then compute. Threshold floor: F1 >= 0.65. NaN handling: if
TP + FP = 0, precision is 0; if TP + FN = 0, recall is 0; if both are 0, F1
is 0 (not NaN -- the report writes `0.0`, not `nan`).

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.
"""

import json
import os
from typing import Tuple

import httpx

from lib.ner_scorer import compute_micro_f1, score_document


API_URL = os.environ.get("API_URL", "http://localhost:8000")
FIXTURE_PATH = os.path.join(os.path.dirname(__file__), "data", "ner_conll30.json")


def load_fixture():
    """Return the gold fixture as a list of {document_id, text, gold_entities}."""
    with open(FIXTURE_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def _entity_text(entity: dict) -> str:
    return str(entity.get("entity_text", entity.get("text", "")))


def _entity_label(entity: dict) -> str:
    return str(entity.get("entity_label", entity.get("label", "")))


def _normalize_entity(entity: dict, document_id: str) -> dict:
    return {
        "document_id": document_id,
        "entity_text": _entity_text(entity),
        "entity_label": _entity_label(entity),
    }


def _extract_entities(response_json: dict) -> list:
    entities = response_json.get("entities", [])
    return entities if isinstance(entities, list) else []


def run() -> Tuple[float, float, float, list]:
    """Run the harness end-to-end. Returns (precision, recall, f1, per_doc_results)."""
    fixture = load_fixture()

    predictions_by_doc = {}
    gold_by_doc = {}
    per_doc_results = []

    for document in fixture:
        document_id = str(document["document_id"])
        text = document["text"]

        gold_entities = [
            _normalize_entity(entity, document_id)
            for entity in document.get("gold_entities", [])
        ]

        response = httpx.post(
            f"{API_URL.rstrip('/')}/extract",
            json={"text": text},
            timeout=60.0,
        )
        response.raise_for_status()

        predicted_entities = [
            _normalize_entity(entity, document_id)
            for entity in _extract_entities(response.json())
        ]

        predictions_by_doc[document_id] = predicted_entities
        gold_by_doc[document_id] = gold_entities

        tp, fp, fn = score_document(predicted_entities, gold_entities)

        per_doc_results.append(
            {
                "document_id": document_id,
                "text": text,
                "gold_entities": gold_entities,
                "predicted_entities": predicted_entities,
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "passed": fp == 0 and fn == 0,
            }
        )

    precision, recall, f1 = compute_micro_f1(predictions_by_doc, gold_by_doc)
    return precision, recall, f1, per_doc_results


if __name__ == "__main__":
    precision, recall, f1, _ = run()
    print(f"NER precision: {precision:.3f}")
    print(f"NER recall: {recall:.3f}")
    print(f"NER F1: {f1:.3f}")