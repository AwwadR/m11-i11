"""Orchestrator -- runs the three eval harnesses, reads /metrics, writes report.

Usage:
    python eval_runner.py --output reports/evaluation-report.md
"""

import argparse
import inspect
import os
import sys
from typing import Any

import eval_kg
import eval_ner
import eval_rag
from lib import metrics_reader


API_URL = os.environ.get("API_URL", "http://localhost:8000")


def _fmt(value: float) -> str:
    return f"{value:.3f}"


def _cell(value: Any) -> str:
    text = str(value).replace("\n", " ").replace("|", "\\|")
    return text[:177] + "..." if len(text) > 180 else text


def _module_methodology(module) -> str:
    return inspect.getdoc(module) or ""


def _metric_value(function_name: str, path: str):
    function = getattr(metrics_reader, function_name)

    try:
        return function(path)
    except TypeError:
        return function(API_URL, path)


def collect_metrics_signals() -> dict:
    signals = {}

    for path in ["/extract", "/kg/query", "/rag/answer"]:
        signals[path] = {
            "p95_latency": _metric_value("get_p95_latency", path),
            "error_rate": _metric_value("get_error_rate", path),
            "request_count": _metric_value("get_request_count", path),
        }

    return signals


def _ner_table(rows: list) -> str:
    lines = [
        "| document_id | gold count | prediction count | TP | FP | FN | result |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]

    for row in rows:
        result = "PASS" if row.get("passed") else "FAIL"
        lines.append(
            f"| {_cell(row.get('document_id', ''))} "
            f"| {len(row.get('gold_entities', []))} "
            f"| {len(row.get('predicted_entities', []))} "
            f"| {row.get('tp', 0)} "
            f"| {row.get('fp', 0)} "
            f"| {row.get('fn', 0)} "
            f"| {result} |"
        )

    return "\n".join(lines)


def _kg_table(rows: list) -> str:
    lines = [
        "| question_id | question | gold | prediction | result |",
        "| --- | --- | --- | --- | --- |",
    ]

    for row in rows:
        if row.get("excluded"):
            result = "EXCLUDED"
        else:
            result = "PASS" if row.get("passed") else "FAIL"

        lines.append(
            f"| {_cell(row.get('question_id', ''))} "
            f"| {_cell(row.get('question', ''))} "
            f"| {_cell(row.get('gold_cypher', ''))} "
            f"| {_cell(row.get('predicted_cypher', ''))} "
            f"| {result} |"
        )

    return "\n".join(lines)


def _rag_table(rows: list) -> str:
    lines = [
        "| question_id | question | answer | citations | result |",
        "| --- | --- | --- | --- | --- |",
    ]

    for row in rows:
        if row.get("excluded"):
            result = "EXCLUDED"
        else:
            result = "PASS" if row.get("passed") else "FAIL"

        lines.append(
            f"| {_cell(row.get('question_id', ''))} "
            f"| {_cell(row.get('question', ''))} "
            f"| {_cell(row.get('answer', ''))} "
            f"| {_cell(row.get('citations', []))} "
            f"| {result} |"
        )

    return "\n".join(lines)


def _sample_failures(rows: list, gold_key: str, prediction_key: str) -> str:
    failures = [
        row for row in rows
        if not row.get("passed") and not row.get("excluded")
    ][:3]

    lines = [
        "| item | gold | prediction | detail |",
        "| --- | --- | --- | --- |",
    ]

    if not failures:
        lines.append("| n/a | No failures observed. |  |  |")
        return "\n".join(lines)

    for index, row in enumerate(failures, start=1):
        item = row.get("document_id", row.get("question_id", index))
        lines.append(
            f"| {_cell(item)} "
            f"| {_cell(row.get(gold_key, ''))} "
            f"| {_cell(row.get(prediction_key, ''))} "
            f"| {_cell(row.get('error', ''))} |"
        )

    return "\n".join(lines)


def assemble_report(ner_result, kg_result, rag_result, metrics_signals) -> str:
    ner_precision, ner_recall, ner_f1, ner_rows = ner_result
    kg_em, kg_rows = kg_result
    rag_grounding_rate, rag_rows = rag_result

    lines = [
        "# M11 Integration Evaluation Report",
        "",
        "## Headline Metrics",
        "",
        "| Metric | Value |",
        "|--------|-------|",
        f"| NER F1 | {_fmt(ner_f1)} |",
        f"| KG EM / NL->Cypher Exact-Match Accuracy | {_fmt(kg_em)} |",
        f"| RAG Grounding Rate | {_fmt(rag_grounding_rate)} |",
        "",
        "## Per-Endpoint Detail / Per-Item Results",
        "",
        "### NER (/extract)",
        "",
        f"Precision: `{_fmt(ner_precision)}`",
        f"Recall: `{_fmt(ner_recall)}`",
        f"F1: `{_fmt(ner_f1)}`",
        "",
        _ner_table(ner_rows),
        "",
        "### KG (/kg/query)",
        "",
        f"Exact-match accuracy: `{_fmt(kg_em)}`",
        "",
        _kg_table(kg_rows),
        "",
        "### RAG (/rag/answer)",
        "",
        f"Grounding rate: `{_fmt(rag_grounding_rate)}`",
        "",
        _rag_table(rag_rows),
        "",
        "## Failures",
        "",
        "### NER Failures",
        "",
        _sample_failures(ner_rows, "gold_entities", "predicted_entities"),
        "",
        "### KG Failures",
        "",
        _sample_failures(kg_rows, "gold_cypher", "predicted_cypher"),
        "",
        "### RAG Failures",
        "",
        _sample_failures(rag_rows, "gold_citation_chunk_ids", "citations"),
        "",
        "## Methodologies / Evaluation Methodology",
        "",
        "### NER F1",
        "",
        _module_methodology(eval_ner),
        "",
        "### KG Exact-Match Accuracy",
        "",
        _module_methodology(eval_kg),
        "",
        "### RAG Grounding Rate",
        "",
        _module_methodology(eval_rag),
        "",
        "## Derived /metrics Signals",
        "",
        "| Endpoint | p95 latency | error rate | total request count |",
        "|----------|-------------|------------|---------------------|",
    ]

    for endpoint in ["/extract", "/kg/query", "/rag/answer"]:
        signals = metrics_signals[endpoint]
        lines.append(
            f"| {endpoint} "
            f"| {signals['p95_latency']} "
            f"| {signals['error_rate']} "
            f"| {signals['request_count']} |"
        )

    lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        default="reports/evaluation-report.md",
        help="Where to write the Markdown report.",
    )
    args = parser.parse_args(argv)

    ner_result = eval_ner.run()
    kg_result = eval_kg.run()
    rag_result = eval_rag.run()

    metrics_signals = collect_metrics_signals()
    report = assemble_report(ner_result, kg_result, rag_result, metrics_signals)

    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write(report)

    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())