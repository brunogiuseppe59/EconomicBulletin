#!/usr/bin/env python3
"""
build_benchmark_comparison.py

Build a comparison table for the Economic Bulletin RAG benchmark.

The script reads verification manifests produced by verify_section.py for:

    vector
    graph
    hybrid

and writes:

    - benchmark_comparison.csv
    - benchmark_comparison.md
    - benchmark_comparison.json

Typical usage:

    python build_benchmark_comparison.py \
      --vector ./data/verification_manifest_vector.json \
      --graph ./data/verification_manifest_graph.json \
      --hybrid ./data/verification_manifest_hybrid.json \
      --csv ./data/benchmark_comparison.csv \
      --markdown ./data/benchmark_comparison.md \
      --json ./data/benchmark_comparison.json

The script does not call an LLM.
It compares deterministic verification metrics only.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------
# I/O helpers
# ---------------------------------------------------------------------

def read_json(path: Path) -> Dict[str, Any]:
    """Read a JSON object from disk."""
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in {path}")

    return data


def write_json(path: Path, data: Any) -> None:
    """Write pretty JSON to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------
# Manifest parsing
# ---------------------------------------------------------------------

def get_summary(manifest: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract the summary object from a verification manifest.

    Expected shape:

        {
          "summary": {
            "chapter_id": "...",
            "retrieval_mode": "...",
            ...
          },
          ...
        }
    """

    summary = manifest.get("summary")
    if not isinstance(summary, dict):
        raise ValueError("Verification manifest does not contain a valid 'summary' object.")

    return summary


def safe_float(value: Any, default: float = 0.0) -> float:
    """Convert a value to float safely."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def safe_int(value: Any, default: int = 0) -> int:
    """Convert a value to int safely."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


# ---------------------------------------------------------------------
# Benchmark scoring
# ---------------------------------------------------------------------

def compute_coverage_score(summary: Dict[str, Any]) -> float:
    """
    Compute a simple coverage score.

    This combines:
      - planned evidence coverage,
      - paragraph citation coverage,
      - draft length adequacy.

    The length component is intentionally mild. A very short draft should be
    penalized, but not dominate citation validity.
    """

    planned_coverage = safe_float(summary.get("planned_evidence_coverage_ratio"))
    citation_coverage = safe_float(summary.get("paragraph_citation_coverage_ratio"))
    word_count = safe_int(summary.get("draft_word_count"))

    # Length adequacy:
    # 1000 words or more gets full credit.
    # 500 words gets half credit.
    # Anything below scales proportionally.
    length_score = min(word_count / 1000.0, 1.0)

    score = 100.0 * (
        0.45 * planned_coverage
        + 0.35 * citation_coverage
        + 0.20 * length_score
    )

    return round(score, 2)


def compute_traceability_score(summary: Dict[str, Any]) -> float:
    """
    Use the traceability score already computed by verify_section.py.

    This score mainly reflects marker validity, paragraph citation coverage,
    and planned evidence use.
    """

    return round(safe_float(summary.get("traceability_score")), 2)


def compute_structure_score(summary: Dict[str, Any]) -> float:
    """
    Use the structure score already computed by verify_section.py.
    """

    return round(safe_float(summary.get("structure_score")), 2)


def compute_business_style_proxy(summary: Dict[str, Any]) -> float:
    """
    Deterministic proxy for business/editorial style.

    Since this script does not call an LLM, it cannot judge prose quality
    directly. This proxy uses:
      - sufficient draft length,
      - low number of uncited paragraphs,
      - presence of structure.

    This should be treated as a rough proxy only.
    """

    word_count = safe_int(summary.get("draft_word_count"))
    non_heading_paragraphs = safe_int(summary.get("non_heading_paragraph_count"))
    uncited = safe_int(summary.get("uncited_non_heading_paragraph_count"))
    structure_score = safe_float(summary.get("structure_score"))

    length_component = min(word_count / 1000.0, 1.0)

    if non_heading_paragraphs > 0:
        citation_component = 1.0 - min(uncited / non_heading_paragraphs, 1.0)
    else:
        citation_component = 0.0

    structure_component = min(structure_score / 100.0, 1.0)

    score = 100.0 * (
        0.45 * length_component
        + 0.25 * citation_component
        + 0.30 * structure_component
    )

    return round(score, 2)


def compute_overall_score(row: Dict[str, Any]) -> float:
    """
    Compute an overall deterministic benchmark score.

    This does not replace human qualitative review.
    It is meant to provide a consistent first comparison.
    """

    coverage = safe_float(row.get("coverage_score"))
    traceability = safe_float(row.get("traceability_score"))
    structure = safe_float(row.get("structure_score"))
    style = safe_float(row.get("business_style_score"))

    score = (
        0.30 * coverage
        + 0.35 * traceability
        + 0.15 * structure
        + 0.20 * style
    )

    return round(score, 2)


# ---------------------------------------------------------------------
# Notes and interpretation
# ---------------------------------------------------------------------

def build_notes(summary: Dict[str, Any]) -> str:
    """
    Build a compact qualitative note based on deterministic metrics.

    These notes are intentionally conservative and should be refined by
    manual review if the benchmark is used in a report.
    """

    mode = summary.get("retrieval_mode", "")
    word_count = safe_int(summary.get("draft_word_count"))
    planned_items = safe_int(summary.get("planned_evidence_items"))
    used_items = safe_int(summary.get("used_evidence_items"))
    planned_cov = safe_float(summary.get("planned_evidence_coverage_ratio"))
    citation_cov = safe_float(summary.get("paragraph_citation_coverage_ratio"))
    invalid_markers = safe_int(summary.get("invalid_marker_occurrences"))
    uncited = safe_int(summary.get("uncited_non_heading_paragraph_count"))

    notes: List[str] = []

    if invalid_markers == 0:
        notes.append("No invalid evidence markers.")
    else:
        notes.append(f"{invalid_markers} invalid evidence marker occurrence(s).")

    if planned_items > 0:
        notes.append(f"Used {used_items}/{planned_items} planned evidence items.")

    if word_count < 500:
        notes.append("Draft is short and may be narratively thin.")
    elif word_count < 900:
        notes.append("Draft has moderate length.")
    else:
        notes.append("Draft has relatively full narrative length.")

    if citation_cov >= 0.9:
        notes.append("High paragraph citation coverage.")
    elif citation_cov >= 0.75:
        notes.append("Good paragraph citation coverage.")
    else:
        notes.append("Moderate or weak paragraph citation coverage.")

    if uncited > 0:
        notes.append(f"{uncited} uncited non-heading paragraph(s).")

    if mode == "vector":
        notes.append("Vector RAG emphasizes textual/source grounding.")
    elif mode == "graph":
        notes.append("Graph RAG shows plan discipline but may be thinner narratively.")
    elif mode == "hybrid":
        notes.append("Hybrid RAG combines graph structure with textual grounding.")

    return " ".join(notes)


# ---------------------------------------------------------------------
# Row construction
# ---------------------------------------------------------------------

def build_row(summary: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert a verification summary into one benchmark-comparison row.
    """

    row: Dict[str, Any] = {
        "system": f"{summary.get('retrieval_mode', '').title()} RAG",
        "chapter_id": summary.get("chapter_id"),
        "retrieval_mode": summary.get("retrieval_mode"),

        "evidence_items_available": safe_int(summary.get("available_evidence_items")),
        "evidence_items_selected": safe_int(summary.get("planned_evidence_items")),
        "evidence_items_used": safe_int(summary.get("used_evidence_items")),

        "draft_word_count": safe_int(summary.get("draft_word_count")),
        "paragraph_count": safe_int(summary.get("paragraph_count")),
        "non_heading_paragraph_count": safe_int(summary.get("non_heading_paragraph_count")),
        "uncited_non_heading_paragraphs": safe_int(summary.get("uncited_non_heading_paragraph_count")),

        "marker_occurrences": safe_int(summary.get("marker_occurrences")),
        "valid_evidence_markers": safe_int(summary.get("valid_marker_occurrences")),
        "invalid_evidence_markers": safe_int(summary.get("invalid_marker_occurrences")),
        "invalid_evidence_ids": safe_int(summary.get("invalid_evidence_ids")),
        "out_of_plan_evidence_ids": safe_int(summary.get("evidence_ids_not_in_plan")),

        "available_evidence_coverage_ratio": safe_float(
            summary.get("available_evidence_coverage_ratio")
        ),
        "planned_evidence_coverage_ratio": safe_float(
            summary.get("planned_evidence_coverage_ratio")
        ),
        "paragraph_citation_coverage_ratio": safe_float(
            summary.get("paragraph_citation_coverage_ratio")
        ),

        # These two are placeholders for a future LLM/human factual audit.
        "unsupported_claims": "",
        "factual_drift_issues": "",

        "coverage_score": 0.0,
        "traceability_score": compute_traceability_score(summary),
        "structure_score": compute_structure_score(summary),
        "business_style_score": compute_business_style_proxy(summary),
        "overall_score": 0.0,

        "verification_status": summary.get("overall_status"),
        "notes": build_notes(summary),
    }

    row["coverage_score"] = compute_coverage_score(summary)
    row["overall_score"] = compute_overall_score(row)

    return row


# ---------------------------------------------------------------------
# Output writers
# ---------------------------------------------------------------------

def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    """Write benchmark rows to CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)

    if not rows:
        raise ValueError("No rows to write.")

    fieldnames = list(rows[0].keys())

    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def markdown_escape(value: Any) -> str:
    """Escape pipe characters for Markdown tables."""
    text = "" if value is None else str(value)
    return text.replace("|", "\\|")


def write_markdown(path: Path, rows: List[Dict[str, Any]]) -> None:
    """Write a compact Markdown benchmark report."""
    path.parent.mkdir(parents=True, exist_ok=True)

    lines: List[str] = []

    lines.append("# RAG benchmark comparison")
    lines.append("")
    lines.append("This table compares the vector, graph, and hybrid RAG drafts using deterministic verification metrics.")
    lines.append("")
    lines.append("The scores are not a substitute for human factual review. They summarize traceability, coverage, structure, and a simple length/citation-based editorial proxy.")
    lines.append("")

    compact_columns = [
        "system",
        "draft_word_count",
        "evidence_items_selected",
        "evidence_items_used",
        "valid_evidence_markers",
        "invalid_evidence_markers",
        "planned_evidence_coverage_ratio",
        "paragraph_citation_coverage_ratio",
        "coverage_score",
        "traceability_score",
        "structure_score",
        "business_style_score",
        "overall_score",
        "verification_status",
    ]

    lines.append("## Summary table")
    lines.append("")
    lines.append("| " + " | ".join(compact_columns) + " |")
    lines.append("| " + " | ".join(["---"] * len(compact_columns)) + " |")

    for row in rows:
        values = [markdown_escape(row.get(col, "")) for col in compact_columns]
        lines.append("| " + " | ".join(values) + " |")

    lines.append("")
    lines.append("## Notes")
    lines.append("")

    for row in rows:
        lines.append(f"### {row.get('system')}")
        lines.append("")
        lines.append(row.get("notes", ""))
        lines.append("")

    lines.append("## Full metric rows")
    lines.append("")

    for row in rows:
        lines.append(f"### {row.get('system')}")
        lines.append("")
        lines.append("| Metric | Value |")
        lines.append("|---|---:|")

        for key, value in row.items():
            if key == "notes":
                continue
            lines.append(f"| `{markdown_escape(key)}` | {markdown_escape(value)} |")

        lines.append("")
        lines.append("Notes:")
        lines.append("")
        lines.append(row.get("notes", ""))
        lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build benchmark comparison table from verification manifests."
    )

    parser.add_argument(
        "--vector",
        type=Path,
        required=True,
        help="Path to verification manifest for vector RAG.",
    )

    parser.add_argument(
        "--graph",
        type=Path,
        required=True,
        help="Path to verification manifest for graph RAG.",
    )

    parser.add_argument(
        "--hybrid",
        type=Path,
        required=True,
        help="Path to verification manifest for hybrid RAG.",
    )

    parser.add_argument(
        "--csv",
        type=Path,
        required=True,
        help="Output CSV comparison file.",
    )

    parser.add_argument(
        "--markdown",
        type=Path,
        required=True,
        help="Output Markdown comparison file.",
    )

    parser.add_argument(
        "--json",
        type=Path,
        required=True,
        help="Output JSON comparison file.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    manifests = [
        read_json(args.vector),
        read_json(args.graph),
        read_json(args.hybrid),
    ]

    rows = [build_row(get_summary(manifest)) for manifest in manifests]

    # Stable ordering.
    mode_order = {"vector": 0, "graph": 1, "hybrid": 2}
    rows.sort(key=lambda r: mode_order.get(str(r.get("retrieval_mode")), 99))

    output = {
        "benchmark": "Economic Bulletin RAG comparison",
        "chapter_id": rows[0].get("chapter_id") if rows else None,
        "rows": rows,
    }

    write_csv(args.csv, rows)
    write_markdown(args.markdown, rows)
    write_json(args.json, output)

    print(f"Wrote CSV: {args.csv}")
    print(f"Wrote Markdown: {args.markdown}")
    print(f"Wrote JSON: {args.json}")
    print("")
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
