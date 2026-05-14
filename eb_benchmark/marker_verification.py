#!/usr/bin/env python3
"""
verify_section.py

Verification script for the Economic Bulletin RAG benchmark.

It verifies one generated chapter draft against:

1. The normalized evidence file for the same retrieval mode.
2. The section plan for the same retrieval mode.
3. The evidence markers used inside the draft.

Supported retrieval modes:

    vector
    graph
    hybrid

Typical usage:

    python verify_section.py                             \
      --chapter-id cyclical_movement                     \
      --retrieval-mode vector                            \
      --draft ./data/draft_section_vector.md             \
      --evidence ./data/normalized_evidence_vector.json  \
      --plan ./data/section_plan_vector.json             \
      --report ./data/verification_vector.md             \
      --csv ./data/verification_vector.csv               \
      --manifest ./data/verification_manifest_vector.json

This script is intentionally deterministic.
It does NOT call an LLM.
It checks traceability and structural consistency.

A later version can add an LLM-based factual-support audit.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple


# ---------------------------------------------------------------------
# Evidence marker parsing
# ---------------------------------------------------------------------

# Matches markers such as:
#   [E0001]
#   [E0001, E0004]
#   [E0001; E0004]
#   [E0001 E0004]
#
# The inner parser then extracts each E-number.
MARKER_BLOCK_RE = re.compile(r"\[([^\[\]]*?E\d{3,6}[^\[\]]*?)\]")
EVIDENCE_ID_RE = re.compile(r"\bE\d{3,6}\b")


# ---------------------------------------------------------------------
# Data containers
# ---------------------------------------------------------------------

@dataclass
class ParagraphCheck:
    """
    Verification information for one paragraph-like unit in the draft.

    A paragraph here means a non-empty text block separated by blank lines.
    Markdown headings are tracked but not penalized as uncited paragraphs.
    """

    paragraph_index: int
    is_heading: bool
    word_count: int
    text_preview: str
    evidence_ids: List[str]
    invalid_evidence_ids: List[str]
    evidence_ids_not_in_plan: List[str]
    status: str
    notes: str


@dataclass
class VerificationSummary:
    """
    High-level metrics for one verification run.

    These fields are designed to become rows in the final benchmark table.
    """

    chapter_id: str
    retrieval_mode: str

    draft_path: str
    evidence_path: str
    plan_path: str

    draft_word_count: int
    paragraph_count: int
    non_heading_paragraph_count: int
    uncited_non_heading_paragraph_count: int

    available_evidence_items: int
    planned_evidence_items: int
    used_evidence_items: int

    marker_occurrences: int
    valid_marker_occurrences: int
    invalid_marker_occurrences: int

    invalid_evidence_ids: int
    evidence_ids_not_in_plan: int

    available_evidence_coverage_ratio: float
    planned_evidence_coverage_ratio: float
    paragraph_citation_coverage_ratio: float

    traceability_score: float
    structure_score: float
    overall_status: str


# ---------------------------------------------------------------------
# JSON loading helpers
# ---------------------------------------------------------------------

def load_json(path: Path) -> Any:
    """Load JSON with a clear error if the file is missing or malformed."""
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc


def read_text(path: Path) -> str:
    """Read UTF-8 text with a clear error if the file is missing."""
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    return path.read_text(encoding="utf-8")


# ---------------------------------------------------------------------
# Evidence extraction helpers
# ---------------------------------------------------------------------

def get_evidence_items(evidence_json: Any) -> List[Dict[str, Any]]:
    """
    Extract evidence items from normalized evidence JSON.

    The normalizer may write either:
      - a list of evidence objects directly, or
      - a dictionary with an evidence/items/results key.

    This function accepts all common shapes.
    """

    if isinstance(evidence_json, list):
        return evidence_json

    if isinstance(evidence_json, dict):
        for key in ( "evidence", "items", "results", "records","sources",
            "normalized_evidence", "normalized_items", "evidence_items",
        ):
            value = evidence_json.get(key)
            if isinstance(value, list):
                return value

    raise ValueError(
        "Could not find evidence items. Expected a list, or a dict containing "
        "one of: evidence, items, results, records, sources."
    )


def infer_evidence_id(item: Dict[str, Any], fallback_index: int) -> str:
    """
    Infer the evidence ID for one normalized evidence item.

    Preferred fields:
      - evidence_id
      - id
      - source_id, if it already looks like E0001

    If none exists, generate a stable fallback E-number based on item order.
    """

    for key in ("evidence_id", "id", "evidenceId"):
        value = item.get(key)
        if isinstance(value, str) and EVIDENCE_ID_RE.fullmatch(value.strip()):
            return value.strip()

    source_id = item.get("source_id")
    if isinstance(source_id, str) and EVIDENCE_ID_RE.fullmatch(source_id.strip()):
        return source_id.strip()

    return f"E{fallback_index:04d}"


def build_evidence_index(evidence_items: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """
    Build evidence_id -> evidence_item index.

    If an item lacks a clear evidence ID, assign E0001, E0002, etc.
    """

    index: Dict[str, Dict[str, Any]] = {}

    for i, item in enumerate(evidence_items, start=1):
        evidence_id = infer_evidence_id(item, i)

        item_copy = dict(item)
        item_copy.setdefault("evidence_id", evidence_id)

        if evidence_id in index:
            # Keep the first item but record duplicate information.
            existing = index[evidence_id]
            existing.setdefault("_duplicate_items", []).append(item_copy)
        else:
            index[evidence_id] = item_copy

    return index


# ---------------------------------------------------------------------
# Plan extraction helpers
# ---------------------------------------------------------------------

def collect_evidence_ids_from_anything(obj: Any) -> Set[str]:
    """
    Recursively collect all E-numbers from an arbitrary JSON object.

    This makes the script robust to slightly different section_plan.json shapes.
    """

    found: Set[str] = set()

    if isinstance(obj, str):
        found.update(EVIDENCE_ID_RE.findall(obj))

    elif isinstance(obj, list):
        for value in obj:
            found.update(collect_evidence_ids_from_anything(value))

    elif isinstance(obj, dict):
        for value in obj.values():
            found.update(collect_evidence_ids_from_anything(value))

    return found


def get_planned_evidence_ids(plan_json: Any) -> Set[str]:
    """
    Extract planned/selected evidence IDs from the section plan.

    This accepts several possible structures, for example:

      {
        "selected_evidence_ids": ["E0001", "E0002"]
      }

      {
        "blocks": [
          {"evidence_ids": ["E0001", "E0002"]}
        ]
      }

    If the plan contains E-number strings anywhere, they will be found.
    """

    return collect_evidence_ids_from_anything(plan_json)


# ---------------------------------------------------------------------
# Draft parsing helpers
# ---------------------------------------------------------------------

def split_paragraphs(markdown_text: str) -> List[str]:
    """
    Split markdown into paragraph-like units.

    Blank lines separate units.
    Empty units are discarded.
    """

    blocks = re.split(r"\n\s*\n", markdown_text.strip())
    return [block.strip() for block in blocks if block.strip()]


def is_markdown_heading(paragraph: str) -> bool:
    """Return True if a paragraph is a Markdown heading."""
    return bool(re.match(r"^\s{0,3}#{1,6}\s+", paragraph))


def count_words(text: str) -> int:
    """
    Count words in a simple deterministic way.

    This is not linguistically perfect, but is stable enough for benchmarking.
    """

    return len(re.findall(r"\b[\w€$£%-]+\b", text, flags=re.UNICODE))


def extract_evidence_ids_from_text(text: str) -> List[str]:
    """
    Extract evidence IDs from marker blocks in a piece of text.

    Example:
        "Growth softened. [E0001, E0004]"
        -> ["E0001", "E0004"]
    """

    ids: List[str] = []

    for block_match in MARKER_BLOCK_RE.finditer(text):
        block_text = block_match.group(1)
        ids.extend(EVIDENCE_ID_RE.findall(block_text))

    return ids


def count_marker_occurrences(text: str) -> int:
    """
    Count individual evidence ID occurrences, not bracket blocks.

    Example:
        [E0001, E0004]
        counts as 2.
    """

    return len(extract_evidence_ids_from_text(text))


def text_preview(text: str, max_chars: int = 220) -> str:
    """Compact a paragraph for CSV/Markdown reporting."""
    compact = re.sub(r"\s+", " ", text).strip()
    if len(compact) <= max_chars:
        return compact
    return compact[: max_chars - 1] + "…"


# ---------------------------------------------------------------------
# Verification logic
# ---------------------------------------------------------------------

def verify_paragraphs(
    draft_text: str,
    evidence_index: Dict[str, Dict[str, Any]],
    planned_ids: Set[str],
) -> List[ParagraphCheck]:
    """
    Verify each paragraph for evidence marker validity and plan consistency.
    """

    available_ids = set(evidence_index.keys())
    paragraphs = split_paragraphs(draft_text)

    checks: List[ParagraphCheck] = []

    for i, paragraph in enumerate(paragraphs, start=1):
        heading = is_markdown_heading(paragraph)
        ids = extract_evidence_ids_from_text(paragraph)

        invalid_ids = sorted({eid for eid in ids if eid not in available_ids})
        not_in_plan = sorted({eid for eid in ids if planned_ids and eid not in planned_ids})

        if heading:
            status = "heading"
            notes = "Markdown heading; citation not required."
        elif not ids:
            status = "warning"
            notes = "Non-heading paragraph has no evidence marker."
        elif invalid_ids:
            status = "fail"
            notes = "Paragraph cites evidence IDs not present in normalized evidence."
        elif not_in_plan:
            status = "warning"
            notes = "Paragraph cites valid evidence IDs that were not selected in the plan."
        else:
            status = "pass"
            notes = "Paragraph has valid planned evidence markers."

        checks.append(
            ParagraphCheck(
                paragraph_index=i,
                is_heading=heading,
                word_count=count_words(paragraph),
                text_preview=text_preview(paragraph),
                evidence_ids=ids,
                invalid_evidence_ids=invalid_ids,
                evidence_ids_not_in_plan=not_in_plan,
                status=status,
                notes=notes,
            )
        )

    return checks


def compute_scores(
    paragraph_checks: Sequence[ParagraphCheck],
    available_ids: Set[str],
    planned_ids: Set[str],
    used_ids: Set[str],
    invalid_id_count: int,
) -> Tuple[float, float, float, float, float]:
    """
    Compute benchmark-friendly coverage and traceability scores.

    Scores are simple and deterministic.

    available_evidence_coverage_ratio:
        used evidence IDs / all available normalized evidence IDs

    planned_evidence_coverage_ratio:
        used planned evidence IDs / all planned evidence IDs

    paragraph_citation_coverage_ratio:
        cited non-heading paragraphs / all non-heading paragraphs

    traceability_score:
        combines marker validity and citation coverage

    structure_score:
        currently a simple score based on presence of paragraphs and headings;
        can be expanded later.
    """

    non_heading = [p for p in paragraph_checks if not p.is_heading]
    cited_non_heading = [p for p in non_heading if p.evidence_ids]

    available_coverage = (
        len(used_ids & available_ids) / len(available_ids)
        if available_ids
        else 0.0
    )

    planned_coverage = (
        len(used_ids & planned_ids) / len(planned_ids)
        if planned_ids
        else 0.0
    )

    paragraph_citation_coverage = (
        len(cited_non_heading) / len(non_heading)
        if non_heading
        else 0.0
    )

    total_marker_occurrences = sum(len(p.evidence_ids) for p in paragraph_checks)
    valid_marker_occurrences = total_marker_occurrences - invalid_id_count

    marker_validity_ratio = (
        valid_marker_occurrences / total_marker_occurrences
        if total_marker_occurrences
        else 0.0
    )

    # Heuristic deterministic traceability score.
    traceability_score = round(
        100.0
        * (
            0.55 * marker_validity_ratio
            + 0.30 * paragraph_citation_coverage
            + 0.15 * planned_coverage
        ),
        2,
    )

    heading_count = sum(1 for p in paragraph_checks if p.is_heading)
    has_structure = bool(paragraph_checks) and len(non_heading) >= 3
    has_heading = heading_count >= 1

    if has_structure and has_heading:
        structure_score = 100.0
    elif has_structure:
        structure_score = 80.0
    elif paragraph_checks:
        structure_score = 50.0
    else:
        structure_score = 0.0

    return (
        round(available_coverage, 4),
        round(planned_coverage, 4),
        round(paragraph_citation_coverage, 4),
        traceability_score,
        structure_score,
    )


def build_summary(
    chapter_id: str,
    retrieval_mode: str,
    draft_path: Path,
    evidence_path: Path,
    plan_path: Path,
    draft_text: str,
    evidence_index: Dict[str, Dict[str, Any]],
    planned_ids: Set[str],
    paragraph_checks: Sequence[ParagraphCheck],
) -> VerificationSummary:
    """
    Build high-level verification summary.
    """

    available_ids = set(evidence_index.keys())
    used_ids: Set[str] = set()

    invalid_ids_all: List[str] = []
    ids_not_in_plan_all: List[str] = []

    marker_occurrences = 0
    invalid_marker_occurrences = 0

    for check in paragraph_checks:
        marker_occurrences += len(check.evidence_ids)
        used_ids.update(check.evidence_ids)

        invalid_ids_all.extend(check.invalid_evidence_ids)
        ids_not_in_plan_all.extend(check.evidence_ids_not_in_plan)

        invalid_marker_occurrences += len(check.invalid_evidence_ids)

    valid_marker_occurrences = marker_occurrences - invalid_marker_occurrences

    non_heading_count = sum(1 for p in paragraph_checks if not p.is_heading)
    uncited_non_heading_count = sum(
        1 for p in paragraph_checks
        if not p.is_heading and not p.evidence_ids
    )

    (
        available_coverage,
        planned_coverage,
        paragraph_citation_coverage,
        traceability_score,
        structure_score,
    ) = compute_scores(
        paragraph_checks=paragraph_checks,
        available_ids=available_ids,
        planned_ids=planned_ids,
        used_ids=used_ids,
        invalid_id_count=invalid_marker_occurrences,
    )

    if invalid_marker_occurrences > 0:
        overall_status = "fail"
    elif uncited_non_heading_count > 0 or ids_not_in_plan_all:
        overall_status = "warning"
    else:
        overall_status = "pass"

    return VerificationSummary(
        chapter_id=chapter_id,
        retrieval_mode=retrieval_mode,

        draft_path=str(draft_path),
        evidence_path=str(evidence_path),
        plan_path=str(plan_path),

        draft_word_count=count_words(draft_text),
        paragraph_count=len(paragraph_checks),
        non_heading_paragraph_count=non_heading_count,
        uncited_non_heading_paragraph_count=uncited_non_heading_count,

        available_evidence_items=len(available_ids),
        planned_evidence_items=len(planned_ids),
        used_evidence_items=len(used_ids & available_ids),

        marker_occurrences=marker_occurrences,
        valid_marker_occurrences=valid_marker_occurrences,
        invalid_marker_occurrences=invalid_marker_occurrences,

        invalid_evidence_ids=len(set(invalid_ids_all)),
        evidence_ids_not_in_plan=len(set(ids_not_in_plan_all)),

        available_evidence_coverage_ratio=available_coverage,
        planned_evidence_coverage_ratio=planned_coverage,
        paragraph_citation_coverage_ratio=paragraph_citation_coverage,

        traceability_score=traceability_score,
        structure_score=structure_score,
        overall_status=overall_status,
    )


# ---------------------------------------------------------------------
# Output writers
# ---------------------------------------------------------------------

def write_csv(path: Path, paragraph_checks: Sequence[ParagraphCheck]) -> None:
    """
    Write paragraph-level verification details to CSV.

    This is useful for manual inspection and later benchmark aggregation.
    """

    path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "paragraph_index",
        "is_heading",
        "word_count",
        "status",
        "evidence_ids",
        "invalid_evidence_ids",
        "evidence_ids_not_in_plan",
        "notes",
        "text_preview",
    ]

    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for check in paragraph_checks:
            row = asdict(check)
            row["evidence_ids"] = "; ".join(check.evidence_ids)
            row["invalid_evidence_ids"] = "; ".join(check.invalid_evidence_ids)
            row["evidence_ids_not_in_plan"] = "; ".join(check.evidence_ids_not_in_plan)
            writer.writerow(row)


def write_manifest(
    path: Path,
    summary: VerificationSummary,
    paragraph_checks: Sequence[ParagraphCheck],
    evidence_index: Dict[str, Dict[str, Any]],
    planned_ids: Set[str],
) -> None:
    """
    Write machine-readable verification manifest.

    This can be used later to build the final benchmark comparison table.
    """

    path.parent.mkdir(parents=True, exist_ok=True)

    used_ids = sorted(
        {
            eid
            for check in paragraph_checks
            for eid in check.evidence_ids
            if eid in evidence_index
        }
    )

    manifest = {
        "summary": asdict(summary),
        "planned_evidence_ids": sorted(planned_ids),
        "used_valid_evidence_ids": used_ids,
        "unused_planned_evidence_ids": sorted(planned_ids - set(used_ids)),
        "paragraph_checks": [asdict(check) for check in paragraph_checks],
    }

    path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def write_markdown_report(
    path: Path,
    summary: VerificationSummary,
    paragraph_checks: Sequence[ParagraphCheck],
    evidence_index: Dict[str, Dict[str, Any]],
    planned_ids: Set[str],
) -> None:
    """
    Write a human-readable Markdown verification report.
    """

    path.parent.mkdir(parents=True, exist_ok=True)

    status_counts = Counter(check.status for check in paragraph_checks)

    used_ids = {
        eid
        for check in paragraph_checks
        for eid in check.evidence_ids
        if eid in evidence_index
    }

    invalid_ids = sorted(
        {
            eid
            for check in paragraph_checks
            for eid in check.invalid_evidence_ids
        }
    )

    ids_not_in_plan = sorted(
        {
            eid
            for check in paragraph_checks
            for eid in check.evidence_ids_not_in_plan
        }
    )

    unused_planned_ids = sorted(planned_ids - used_ids)

    lines: List[str] = []

    lines.append(f"# Verification report — {summary.retrieval_mode}")
    lines.append("")
    lines.append(f"Chapter: `{summary.chapter_id}`")
    lines.append("")
    lines.append(f"Overall status: **{summary.overall_status.upper()}**")
    lines.append("")

    lines.append("## Input files")
    lines.append("")
    lines.append(f"- Draft: `{summary.draft_path}`")
    lines.append(f"- Evidence: `{summary.evidence_path}`")
    lines.append(f"- Plan: `{summary.plan_path}`")
    lines.append("")

    lines.append("## Summary metrics")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---:|")
    lines.append(f"| Draft word count | {summary.draft_word_count} |")
    lines.append(f"| Paragraph count | {summary.paragraph_count} |")
    lines.append(f"| Non-heading paragraph count | {summary.non_heading_paragraph_count} |")
    lines.append(f"| Uncited non-heading paragraphs | {summary.uncited_non_heading_paragraph_count} |")
    lines.append(f"| Available evidence items | {summary.available_evidence_items} |")
    lines.append(f"| Planned evidence items | {summary.planned_evidence_items} |")
    lines.append(f"| Used evidence items | {summary.used_evidence_items} |")
    lines.append(f"| Marker occurrences | {summary.marker_occurrences} |")
    lines.append(f"| Valid marker occurrences | {summary.valid_marker_occurrences} |")
    lines.append(f"| Invalid marker occurrences | {summary.invalid_marker_occurrences} |")
    lines.append(f"| Invalid unique evidence IDs | {summary.invalid_evidence_ids} |")
    lines.append(f"| Valid IDs not selected in plan | {summary.evidence_ids_not_in_plan} |")
    lines.append(f"| Available evidence coverage ratio | {summary.available_evidence_coverage_ratio:.4f} |")
    lines.append(f"| Planned evidence coverage ratio | {summary.planned_evidence_coverage_ratio:.4f} |")
    lines.append(f"| Paragraph citation coverage ratio | {summary.paragraph_citation_coverage_ratio:.4f} |")
    lines.append(f"| Traceability score | {summary.traceability_score:.2f} |")
    lines.append(f"| Structure score | {summary.structure_score:.2f} |")
    lines.append("")

    lines.append("## Paragraph status counts")
    lines.append("")
    lines.append("| Status | Count |")
    lines.append("|---|---:|")
    for status in ("pass", "warning", "fail", "heading"):
        lines.append(f"| {status} | {status_counts.get(status, 0)} |")
    lines.append("")

    lines.append("## Evidence ID diagnostics")
    lines.append("")

    if invalid_ids:
        lines.append("### Invalid evidence IDs")
        lines.append("")
        for eid in invalid_ids:
            lines.append(f"- `{eid}`")
        lines.append("")
    else:
        lines.append("No invalid evidence IDs were found.")
        lines.append("")

    if ids_not_in_plan:
        lines.append("### Valid evidence IDs used but not selected in the plan")
        lines.append("")
        for eid in ids_not_in_plan:
            lines.append(f"- `{eid}`")
        lines.append("")
    else:
        lines.append("No out-of-plan evidence IDs were found.")
        lines.append("")

    if unused_planned_ids:
        lines.append("### Planned evidence IDs not used in the draft")
        lines.append("")
        for eid in unused_planned_ids:
            lines.append(f"- `{eid}`")
        lines.append("")
    else:
        lines.append("All planned evidence IDs were used at least once.")
        lines.append("")

    lines.append("## Paragraph-level checks")
    lines.append("")
    lines.append("| # | Status | Words | Evidence IDs | Notes | Preview |")
    lines.append("|---:|---|---:|---|---|---|")

    for check in paragraph_checks:
        ids = ", ".join(f"`{eid}`" for eid in check.evidence_ids) if check.evidence_ids else ""
        preview = check.text_preview.replace("|", "\\|")
        notes = check.notes.replace("|", "\\|")
        lines.append(
            f"| {check.paragraph_index} "
            f"| {check.status} "
            f"| {check.word_count} "
            f"| {ids} "
            f"| {notes} "
            f"| {preview} |"
        )

    lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Verify a generated Economic Bulletin section against normalized "
            "evidence and a section plan."
        )
    )

    parser.add_argument(
        "--chapter-id",
        required=True,
        help="Chapter identifier, e.g. cyclical_movement.",
    )

    parser.add_argument(
        "--retrieval-mode",
        required=True,
        choices=["vector", "graph", "hybrid"],
        help="RAG mode being verified.",
    )

    parser.add_argument(
        "--draft",
        required=True,
        type=Path,
        help="Path to generated draft markdown file.",
    )

    parser.add_argument(
        "--evidence",
        required=True,
        type=Path,
        help="Path to normalized evidence JSON file.",
    )

    parser.add_argument(
        "--plan",
        required=True,
        type=Path,
        help="Path to section plan JSON file.",
    )

    parser.add_argument(
        "--report",
        required=True,
        type=Path,
        help="Output Markdown verification report.",
    )

    parser.add_argument(
        "--csv",
        required=True,
        type=Path,
        help="Output paragraph-level CSV verification file.",
    )

    parser.add_argument(
        "--manifest",
        required=True,
        type=Path,
        help="Output machine-readable JSON verification manifest.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    draft_text = read_text(args.draft)
    evidence_json = load_json(args.evidence)
    plan_json = load_json(args.plan)

    evidence_items = get_evidence_items(evidence_json)
    evidence_index = build_evidence_index(evidence_items)
    planned_ids = get_planned_evidence_ids(plan_json)

    paragraph_checks = verify_paragraphs(
        draft_text=draft_text,
        evidence_index=evidence_index,
        planned_ids=planned_ids,
    )

    summary = build_summary(
        chapter_id=args.chapter_id,
        retrieval_mode=args.retrieval_mode,
        draft_path=args.draft,
        evidence_path=args.evidence,
        plan_path=args.plan,
        draft_text=draft_text,
        evidence_index=evidence_index,
        planned_ids=planned_ids,
        paragraph_checks=paragraph_checks,
    )

    write_csv(args.csv, paragraph_checks)
    write_manifest(
        args.manifest,
        summary=summary,
        paragraph_checks=paragraph_checks,
        evidence_index=evidence_index,
        planned_ids=planned_ids,
    )
    write_markdown_report(
        args.report,
        summary=summary,
        paragraph_checks=paragraph_checks,
        evidence_index=evidence_index,
        planned_ids=planned_ids,
    )

    print(json.dumps(asdict(summary), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
