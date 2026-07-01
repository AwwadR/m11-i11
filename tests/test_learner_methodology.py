"""YOUR tests for the evaluation methodology helpers.

Per the integration guide, write at least 3 substantive tests against the
scorer helpers in `lib/`. At least 1 assertion per test. The autograder
enforces the structure via AST.
"""

import pytest

from lib import cypher_normalizer, grounding_scorer, ner_scorer


def test_ner_scorer_handles_perfect_match():
    gold_by_doc = {
        "doc-1": [{"entity_text": "Ada Lovelace", "entity_label": "PERSON"}],
        "doc-2": [{"entity_text": "London", "entity_label": "LOC"}],
        "doc-3": [{"entity_text": "OpenAI", "entity_label": "ORG"}],
    }
    predictions_by_doc = {
        "doc-1": [{"entity_text": "Ada Lovelace", "entity_label": "PERSON"}],
        "doc-2": [{"entity_text": "London", "entity_label": "LOC"}],
        "doc-3": [{"entity_text": "OpenAI", "entity_label": "ORG"}],
    }

    precision, recall, f1 = ner_scorer.compute_micro_f1(predictions_by_doc, gold_by_doc)

    assert precision == pytest.approx(1.0)
    assert recall == pytest.approx(1.0)
    assert f1 == pytest.approx(1.0)


def test_ner_scorer_handles_disjoint_predictions():
    gold_by_doc = {
        "doc-1": [{"entity_text": "Ada Lovelace", "entity_label": "PERSON"}],
        "doc-2": [{"entity_text": "London", "entity_label": "LOC"}],
        "doc-3": [{"entity_text": "OpenAI", "entity_label": "ORG"}],
    }
    predictions_by_doc = {
        "doc-1": [{"entity_text": "Grace Hopper", "entity_label": "PERSON"}],
        "doc-2": [{"entity_text": "Paris", "entity_label": "LOC"}],
        "doc-3": [{"entity_text": "Neo4j", "entity_label": "ORG"}],
    }

    precision, recall, f1 = ner_scorer.compute_micro_f1(predictions_by_doc, gold_by_doc)

    assert precision == pytest.approx(0.0)
    assert recall == pytest.approx(0.0)
    assert f1 == pytest.approx(0.0)


def test_cypher_normalizer_collapses_whitespace_and_uppercases_keywords():
    raw = "match   (n)\n where n.name = 'Ada'   order   by n.name return  n limit 5"

    normalized = cypher_normalizer.normalize_cypher(raw)

    assert normalized == "MATCH (n) WHERE n.name = 'Ada' ORDER BY n.name RETURN n LIMIT 5"


def test_grounding_scorer_excludes_declines_from_denominator():
    responses = [{"answer": "ok"} for _ in range(10)]
    responses += [{"answer": grounding_scorer.DECLINE_STRING} for _ in range(5)]

    denominator = sum(
        1 for response in responses
        if not grounding_scorer.is_decline(response)
    )

    assert denominator == 10


def test_grounding_scorer_requires_citations_from_candidate_set():
    response = {
        "answer": "Ada Lovelace worked on the Analytical Engine.",
        "citations": [{"chunk_id": "chunk-1"}, {"chunk_id": "chunk-2"}],
    }

    assert grounding_scorer.is_grounded(response, {"chunk-1", "chunk-2"}) is True
    assert grounding_scorer.is_grounded(response, {"chunk-1"}) is False
    assert grounding_scorer.is_grounded({"answer": "ok", "citations": []}, {"chunk-1"}) is False