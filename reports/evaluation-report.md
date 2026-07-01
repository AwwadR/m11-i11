# M11 Integration Evaluation Report

## Headline Metrics

| Metric | Value |
|--------|-------|
| NER F1 | 1.000 |
| KG EM / NL->Cypher Exact-Match Accuracy | 1.000 |
| RAG Grounding Rate | 1.000 |

## Per-Endpoint Detail / Per-Item Results

### NER (/extract)

Precision: `1.000`
Recall: `1.000`
F1: `1.000`

| document_id | gold count | prediction count | TP | FP | FN | result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| doc-001 | 3 | 3 | 3 | 0 | 0 | PASS |
| doc-002 | 3 | 3 | 3 | 0 | 0 | PASS |
| doc-003 | 1 | 1 | 1 | 0 | 0 | PASS |
| doc-004 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-005 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-006 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-007 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-008 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-009 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-010 | 3 | 3 | 3 | 0 | 0 | PASS |
| doc-011 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-012 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-013 | 3 | 3 | 3 | 0 | 0 | PASS |
| doc-014 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-015 | 3 | 3 | 3 | 0 | 0 | PASS |
| doc-016 | 3 | 3 | 3 | 0 | 0 | PASS |
| doc-017 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-018 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-019 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-020 | 3 | 3 | 3 | 0 | 0 | PASS |
| doc-021 | 3 | 3 | 3 | 0 | 0 | PASS |
| doc-022 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-023 | 3 | 3 | 3 | 0 | 0 | PASS |
| doc-024 | 3 | 3 | 3 | 0 | 0 | PASS |
| doc-025 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-026 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-027 | 3 | 3 | 3 | 0 | 0 | PASS |
| doc-028 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-029 | 2 | 2 | 2 | 0 | 0 | PASS |
| doc-030 | 3 | 3 | 3 | 0 | 0 | PASS |

### KG (/kg/query)

Exact-match accuracy: `1.000`

| question_id | question | gold | prediction | result |
| --- | --- | --- | --- | --- |
| kg-001 | List all Italian restaurants in the North End. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) WHERE r.neighborhood = 'North End' RETURN r.name | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) WHERE r.neighborhood = 'North End' RETURN r.name | PASS |
| kg-002 | Which restaurants serve seafood? | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Seafood'}) RETURN r.name | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Seafood'}) RETURN r.name | PASS |
| kg-003 | Show neighborhoods that have a Thai restaurant. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Thai'}) RETURN DISTINCT r.neighborhood | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Thai'}) RETURN DISTINCT r.neighborhood | PASS |
| kg-004 | Find all restaurants with a rating above 4.5. | MATCH (r:Restaurant) WHERE r.rating > 4.5 RETURN r.name ORDER BY r.rating DESC | MATCH (r:Restaurant) WHERE r.rating > 4.5 RETURN r.name ORDER BY r.rating DESC | PASS |
| kg-005 | Which cuisines does Acme Bistro serve? | MATCH (r:Restaurant {name: 'Acme Bistro'})-[:SERVES]->(c:Cuisine) RETURN c.name | MATCH (r:Restaurant {name: 'Acme Bistro'})-[:SERVES]->(c:Cuisine) RETURN c.name | PASS |
| kg-006 | List restaurants in Back Bay. | MATCH (r:Restaurant) WHERE r.neighborhood = 'Back Bay' RETURN r.name | MATCH (r:Restaurant) WHERE r.neighborhood = 'Back Bay' RETURN r.name | PASS |
| kg-007 | Show all Mexican restaurants. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Mexican'}) RETURN r.name | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Mexican'}) RETURN r.name | PASS |
| kg-008 | Which restaurants have a price tier of $$? | MATCH (r:Restaurant) WHERE r.price_tier = '$$' RETURN r.name | MATCH (r:Restaurant) WHERE r.price_tier = '$$' RETURN r.name | PASS |
| kg-009 | List the top 10 highest-rated restaurants. | MATCH (r:Restaurant) RETURN r.name ORDER BY r.rating DESC LIMIT 10 | MATCH (r:Restaurant) RETURN r.name ORDER BY r.rating DESC LIMIT 10 | PASS |
| kg-010 | Find Chinese restaurants in Chinatown. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Chinese'}) WHERE r.neighborhood = 'Chinatown' RETURN r.name | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Chinese'}) WHERE r.neighborhood = 'Chinatown' RETURN r.name | PASS |
| kg-011 | What restaurants are open late? | MATCH (r:Restaurant) WHERE r.open_late = true RETURN r.name | MATCH (r:Restaurant) WHERE r.open_late = true RETURN r.name | PASS |
| kg-012 | Show vegetarian options in Cambridge. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Vegetarian'}) WHERE r.neighborhood = 'Cambridge' RETURN r.name | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Vegetarian'}) WHERE r.neighborhood = 'Cambridge' RETURN r.name | PASS |
| kg-013 | Which neighborhoods have the most restaurants? | MATCH (r:Restaurant) WITH r.neighborhood AS hood, count(*) AS n RETURN hood ORDER BY n DESC LIMIT 5 | MATCH (r:Restaurant) WITH r.neighborhood AS hood, count(*) AS n RETURN hood ORDER BY n DESC LIMIT 5 | PASS |
| kg-014 | List Japanese restaurants with rating above 4.0. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Japanese'}) WHERE r.rating > 4.0 RETURN r.name | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Japanese'}) WHERE r.rating > 4.0 RETURN r.name | PASS |
| kg-015 | Find pizza places in Beacon Hill. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Pizza'}) WHERE r.neighborhood = 'Beacon Hill' RETURN r.name | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Pizza'}) WHERE r.neighborhood = 'Beacon Hill' RETURN r.name | PASS |
| kg-016 | Show French restaurants. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'French'}) RETURN r.name | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'French'}) RETURN r.name | PASS |
| kg-017 | What is the average rating across all restaurants? | MATCH (r:Restaurant) RETURN avg(r.rating) | MATCH (r:Restaurant) RETURN avg(r.rating) | PASS |
| kg-018 | Find Indian restaurants near MIT. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Indian'}) WHERE r.neighborhood = 'Cambridge' RETURN r.name | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Indian'}) WHERE r.neighborhood = 'Cambridge' RETURN r.name | PASS |
| kg-019 | List restaurants that serve both Italian and Mediterranean. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) MATCH (r)-[:SERVES]->(:Cuisine {name: 'Mediterranean'}) RETURN r.name | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) MATCH (r)-[:SERVES]->(:Cuisine {name: 'Mediterranean'}) RETURN r.name | PASS |
| kg-020 | Which neighborhoods have BBQ restaurants? | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'BBQ'}) RETURN DISTINCT r.neighborhood | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'BBQ'}) RETURN DISTINCT r.neighborhood | PASS |
| kg-021 | Show Korean restaurants in Allston. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Korean'}) WHERE r.neighborhood = 'Allston' RETURN r.name | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Korean'}) WHERE r.neighborhood = 'Allston' RETURN r.name | PASS |
| kg-022 | Which restaurants have outdoor seating? | MATCH (r:Restaurant) WHERE r.outdoor_seating = true RETURN r.name | MATCH (r:Restaurant) WHERE r.outdoor_seating = true RETURN r.name | PASS |
| kg-023 | Compute the average price of an entree in the Italian cuisine category. | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) RETURN avg(r.avg_entree_price) | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) RETURN avg(r.avg_entree_price) | PASS |
| kg-024 | List restaurants by chef Maria Garcia. | MATCH (c:Chef {name: 'Maria Garcia'})-[:CHEF_AT]->(r:Restaurant) RETURN r.name | MATCH (c:Chef {name: 'Maria Garcia'})-[:CHEF_AT]->(r:Restaurant) RETURN r.name | PASS |
| kg-025 | Find restaurants that only opened in the last year. | MATCH (r:Restaurant) WHERE r.opened_year >= 2025 RETURN r.name |  | EXCLUDED |

### RAG (/rag/answer)

Grounding rate: `1.000`

| question_id | question | answer | citations | result |
| --- | --- | --- | --- | --- |
| rag-001 | Which restaurants in the North End are known for Italian food? | Match for question_id=rag-001. | [{'chunk_id': 'chunk-italian-northend-1'}, {'chunk_id': 'chunk-italian-northend-2'}] | PASS |
| rag-002 | What seafood restaurants are near the Boston waterfront? | Match for question_id=rag-002. | [{'chunk_id': 'chunk-seafood-1'}, {'chunk_id': 'chunk-waterfront-1'}] | PASS |
| rag-003 | Recommend Thai food in Allston. | Match for question_id=rag-003. | [{'chunk_id': 'chunk-thai-allston-1'}] | PASS |
| rag-004 | Best brunch spots in Cambridge? | Match for question_id=rag-004. | [{'chunk_id': 'chunk-brunch-cambridge-1'}, {'chunk_id': 'chunk-brunch-cambridge-2'}] | PASS |
| rag-005 | Where can I find good pizza in Beacon Hill? | Match for question_id=rag-005. | [{'chunk_id': 'chunk-pizza-bh-1'}] | PASS |
| rag-006 | Vegetarian-friendly restaurants near MIT? | Match for question_id=rag-006. | [{'chunk_id': 'chunk-veg-mit-1'}] | PASS |
| rag-007 | Where to eat tapas in Boston? | Match for question_id=rag-007. | [{'chunk_id': 'chunk-tapas-1'}] | PASS |
| rag-008 | Ramen in Back Bay? | Match for question_id=rag-008. | [{'chunk_id': 'chunk-ramen-bb-1'}] | PASS |
| rag-009 | Mexican restaurants in Jamaica Plain? | Match for question_id=rag-009. | [{'chunk_id': 'chunk-mexican-jp-1'}] | PASS |
| rag-010 | Where to find Ethiopian food? | Match for question_id=rag-010. | [{'chunk_id': 'chunk-ethiopian-1'}] | PASS |
| rag-011 | Korean BBQ in Allston? | Match for question_id=rag-011. | [{'chunk_id': 'chunk-kbbq-allston-1'}] | PASS |
| rag-012 | Late-night dining in Chinatown? | Match for question_id=rag-012. | [{'chunk_id': 'chunk-late-chinatown-1'}] | PASS |
| rag-013 | Best Sunday brunch downtown? | Match for question_id=rag-013. | [{'chunk_id': 'chunk-brunch-downtown-1'}] | PASS |
| rag-014 | Greek restaurants in Brookline? | Match for question_id=rag-014. | [{'chunk_id': 'chunk-greek-brookline-1'}] | PASS |
| rag-015 | Where can I find good ice cream? | Match for question_id=rag-015. | [{'chunk_id': 'chunk-icecream-1'}] | PASS |
| rag-016 | Fine dining for an anniversary? | Match for question_id=rag-016. | [{'chunk_id': 'chunk-finedining-1'}, {'chunk_id': 'chunk-finedining-2'}] | PASS |
| rag-017 | Vegan options in Cambridge? | Match for question_id=rag-017. | [{'chunk_id': 'chunk-vegan-cam-1'}] | PASS |
| rag-018 | Best burgers in Somerville? | Match for question_id=rag-018. | [{'chunk_id': 'chunk-burgers-som-1'}] | PASS |
| rag-019 | Where to get dim sum on a Sunday? | Match for question_id=rag-019. | [{'chunk_id': 'chunk-dimsum-1'}] | PASS |
| rag-020 | Family-friendly restaurants near Fenway? | Match for question_id=rag-020. | [{'chunk_id': 'chunk-fenway-family-1'}] | PASS |

## Failures

### NER Failures

| item | gold | prediction | detail |
| --- | --- | --- | --- |
| n/a | No failures observed. |  |  |

### KG Failures

| item | gold | prediction | detail |
| --- | --- | --- | --- |
| n/a | No failures observed. |  |  |

### RAG Failures

| item | gold | prediction | detail |
| --- | --- | --- | --- |
| n/a | No failures observed. |  |  |

## Methodologies / Evaluation Methodology

### NER F1

NER F1 evaluation harness for the M11 Integration.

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

### KG Exact-Match Accuracy

NL -> Cypher exact-match evaluation harness for the M11 Integration.

Methodology (NL -> Cypher exact-match -- post-normalization string equality):

Filter predictions to the question_ids in the gold fixture
(`data/kg_questions.json`). Normalize both predicted Cypher and gold Cypher
using `re.sub(r"\s+", " ", s).strip()` (whitespace collapse + leading/trailing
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

### RAG Grounding Rate

RAG grounding-rate evaluation harness for the M11 Integration.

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

## Derived /metrics Signals

| Endpoint | p95 latency | error rate | total request count |
|----------|-------------|------------|---------------------|
| /extract | 0.04885964912280702 | 0.0 | 92.0 |
| /kg/query | 0.04745192307692307 | 0.09433962264150944 | 53.0 |
| /rag/answer | 0.04744047619047619 | 0.0 | 43.0 |
