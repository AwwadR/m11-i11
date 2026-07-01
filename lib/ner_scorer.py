"""NER scoring functions -- testable in isolation.

Per the integration spec methodology paragraph (NER F1): exact-match on
(entity_text, entity_label), micro-averaged across documents.

The split between this module and eval_ner.py exists so the scoring logic is
unit-testable without a live backend (see tests/test_learner_methodology.py
and the autograder's test_ner_scorer_micro_f1).
"""
from collections import Counter

from typing import Dict, List, Sequence, Tuple

def _entity_key(entity: dict) -> Tuple[str, str]:
    """Return the exact-match key for one entity inside a single document."""
    return (
        str(entity.get("entity_text", "")),
        str(entity.get("entity_label", "")),
    )

def score_document(predictions: Sequence[dict], gold: Sequence[dict]) -> Tuple[int, int, int]:
    """Return (tp, fp, fn) for one document.

    A prediction matches a gold entity iff entity_text AND entity_label are
    equal (string equality on both fields). Each gold entity matches at most
    one prediction; each prediction matches at most one gold entity.
    """
    prediction_counts = Counter(_entity_key(entity) for entity in predictions)
    gold_counts = Counter(_entity_key(entity) for entity in gold)

    true_positives = sum((prediction_counts & gold_counts).values())
    false_positives = sum((prediction_counts - gold_counts).values())
    false_negatives = sum((gold_counts - prediction_counts).values())

    return true_positives, false_positives, false_negatives


def compute_micro_f1(
    predictions_by_doc: Dict[str, List[dict]],
    gold_by_doc: Dict[str, List[dict]],
) -> Tuple[float, float, float]:
    """Return (precision, recall, f1) micro-averaged across documents.

    Sum TP / FP / FN over all documents in the gold set, then compute.
    Edge cases per the methodology:
      - If TP + FP == 0, precision is 0.0.
      - If TP + FN == 0, recall is 0.0.
      - If both numerators are 0, F1 is 0.0 (not NaN).
    """
    total_tp = 0
    total_fp = 0
    total_fn = 0

    for document_id, gold_entities in gold_by_doc.items():
        predicted_entities = predictions_by_doc.get(document_id, [])
        tp, fp, fn = score_document(predicted_entities, gold_entities)

        total_tp += tp
        total_fp += fp
        total_fn += fn

    precision = total_tp / (total_tp + total_fp) if total_tp + total_fp else 0.0
    recall = total_tp / (total_tp + total_fn) if total_tp + total_fn else 0.0

    if precision + recall == 0:
        f1 = 0.0
    else:
        f1 = 2 * precision * recall / (precision + recall)

    return precision, recall, f1