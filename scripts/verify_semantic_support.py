#!/usr/bin/env python3
"""
verify_semantic_support.py

Semantic faithfulness verifier for Economic Bulletin RAG drafts.

Purpose
-------
This script checks whether each substantive draft paragraph is supported by the
evidence IDs cited in that paragraph.

It is different from verify_section.py:

- verify_section.py checks marker validity:
    Are evidence IDs valid?
    Are citations in the plan?
    Are paragraphs cited?

- verify_semantic_support.py checks semantic faithfulness:
    Are the paragraph's claims actually supported by the cited evidence?

The script uses a local Ollama model as a strict judge.

Expected normalized evidence schema
-----------------------------------
{
  "schema_version": "normalized_evidence.v1",
  "chapter_id": "...",
  "retrieval_mode": "...",
  "items": [
    {
      "evidence_id": "E0001",
      "text": "...",
      "raw_excerpt": "...",
      "graph_ref": {...},
      "supporting_chunks": [...]
    }
  ]
}

Outputs
-------
- Markdown report
- CSV paragraph-level report
- JSON report

The JSON report contains:

{
  "summary": {
    "semantic_support_score": ...,
    ...
  },
  "rows": [...]
}

The field `semantic_support_score` is the strict RAG faithfulness score.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------
# Regex
# ---------------------------------------------------------------------

MARKER_BLOCK_RE = re.compile(r"\[([^\[\]]*?E\d{3,6}[^\[\]]*?)\]")
EVIDENCE_ID_RE = re.compile(r"\bE\d{3,6}\b")
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+")


# ---------------------------------------------------------------------
# Verdict constants
# ---------------------------------------------------------------------

STRICT_VERDICTS = {
    "supported",
    "partially_supported",
    "unsupported",
    "not_checkable",
}


# ---------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------

@dataclass
class ParagraphInput:
    paragraph_index: int
    text: str
    clean_text: str
    is_heading: bool
    word_count: int
    evidence_ids: List[str]


@dataclass
class SemanticRow:
    paragraph_index: int
    is_heading: bool
    word_count: int
    evidence_ids: List[str]
    paragraph_preview: str

    strict_verdict: str
    strict_score: float
    severity: str

    supported_claims: List[str]
    partially_supported_claims: List[str]
    unsupported_claims: List[str]
    not_checkable_claims: List[str]
    evidence_gaps: List[str]

    reasoning: str


# ---------------------------------------------------------------------
# I/O helpers
# ---------------------------------------------------------------------

def read_text(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return path.read_text(encoding="utf-8")


def read_json(path: Path) -> Any:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------
# Markdown parsing
# ---------------------------------------------------------------------

def split_paragraphs(markdown_text: str) -> List[str]:
    blocks = re.split(r"\n\s*\n", markdown_text.strip())
    return [block.strip() for block in blocks if block.strip()]


def is_heading(text: str) -> bool:
    return bool(HEADING_RE.match(text))


def count_words(text: str) -> int:
    return len(re.findall(r"\b[\w€$£%.,-]+\b", text, flags=re.UNICODE))


def extract_evidence_ids(text: str) -> List[str]:
    ids: List[str] = []
    for block_match in MARKER_BLOCK_RE.finditer(text):
        ids.extend(EVIDENCE_ID_RE.findall(block_match.group(1)))
    return ids


def strip_evidence_markers(text: str) -> str:
    return MARKER_BLOCK_RE.sub("", text).strip()


def text_preview(text: str, max_chars: int = 240) -> str:
    compact = re.sub(r"\s+", " ", text).strip()
    if len(compact) <= max_chars:
        return compact
    return compact[: max_chars - 1] + "…"


def parse_draft(draft_text: str) -> List[ParagraphInput]:
    paragraphs: List[ParagraphInput] = []

    for i, block in enumerate(split_paragraphs(draft_text), start=1):
        clean = strip_evidence_markers(block)
        paragraphs.append(
            ParagraphInput(
                paragraph_index=i,
                text=block,
                clean_text=clean,
                is_heading=is_heading(block),
                word_count=count_words(block),
                evidence_ids=extract_evidence_ids(block),
            )
        )

    return paragraphs


# ---------------------------------------------------------------------
# Evidence helpers
# ---------------------------------------------------------------------

def get_evidence_items(evidence_json: Any) -> List[Dict[str, Any]]:
    """
    Extract canonical evidence items.

    Preferred shape:
        {"items": [...]}

    A raw list is accepted for emergency compatibility.
    """

    if isinstance(evidence_json, list):
        items = evidence_json
    elif isinstance(evidence_json, dict) and isinstance(evidence_json.get("items"), list):
        items = evidence_json["items"]
    else:
        raise ValueError(
            "Could not find evidence items. Expected canonical normalized evidence "
            "with top-level key 'items'."
        )

    cleaned = [x for x in items if isinstance(x, dict)]

    if not cleaned:
        raise ValueError("Evidence file contains no evidence items.")

    return cleaned


def infer_evidence_id(item: Dict[str, Any], fallback_index: int) -> str:
    for key in ("evidence_id", "id", "source_id"):
        value = item.get(key)
        if isinstance(value, str) and EVIDENCE_ID_RE.fullmatch(value.strip()):
            return value.strip()

    return f"E{fallback_index:04d}"


def build_evidence_index(items: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    index: Dict[str, Dict[str, Any]] = {}

    for i, item in enumerate(items, start=1):
        eid = infer_evidence_id(item, i)
        item_copy = dict(item)
        item_copy["evidence_id"] = eid
        index[eid] = item_copy

    return index


def collect_text_from_evidence_item(item: Dict[str, Any]) -> str:
    """
    Collect all useful text from one evidence item.

    This supports both vector evidence and graph evidence.
    """

    parts: List[str] = []

    for key in (
        "evidence_id",
        "source_name",
        "source_type",
        "text",
        "raw_excerpt",
        "claim",
    ):
        value = item.get(key)
        if isinstance(value, str) and value.strip():
            parts.append(f"{key}: {value.strip()}")

    metadata = item.get("metadata")
    if isinstance(metadata, dict):
        for key, value in metadata.items():
            if isinstance(value, str) and value.strip():
                parts.append(f"metadata.{key}: {value.strip()}")

    graph_ref = item.get("graph_ref")
    if isinstance(graph_ref, dict):
        for key in ("source", "source_type", "relation", "target", "target_type"):
            value = graph_ref.get(key)
            if isinstance(value, str) and value.strip():
                parts.append(f"graph_ref.{key}: {value.strip()}")

        rel_props = graph_ref.get("relationship_properties")
        if isinstance(rel_props, dict):
            for key, value in rel_props.items():
                if isinstance(value, str) and value.strip():
                    parts.append(f"graph_ref.relationship_properties.{key}: {value.strip()}")
                elif isinstance(value, (int, float)):
                    parts.append(f"graph_ref.relationship_properties.{key}: {value}")

    supporting_chunks = item.get("supporting_chunks")
    if isinstance(supporting_chunks, list):
        for idx, chunk in enumerate(supporting_chunks, start=1):
            if isinstance(chunk, dict):
                for key in ("text", "chunk_text", "raw_excerpt", "source_ref"):
                    value = chunk.get(key)
                    if isinstance(value, str) and value.strip():
                        parts.append(f"supporting_chunk_{idx}.{key}: {value.strip()}")
            elif isinstance(chunk, str) and chunk.strip():
                parts.append(f"supporting_chunk_{idx}: {chunk.strip()}")

    return "\n".join(parts).strip()


def build_cited_evidence_context(
    evidence_ids: Sequence[str],
    evidence_index: Dict[str, Dict[str, Any]],
    max_chars_per_evidence: int,
) -> Tuple[str, List[str]]:
    blocks: List[str] = []
    missing_ids: List[str] = []

    for eid in evidence_ids:
        item = evidence_index.get(eid)

        if item is None:
            missing_ids.append(eid)
            continue

        item_text = collect_text_from_evidence_item(item)

        if len(item_text) > max_chars_per_evidence:
            item_text = item_text[:max_chars_per_evidence] + "\n...[truncated]"

        blocks.append(f"### {eid}\n{item_text}")

    return "\n\n".join(blocks), missing_ids


# ---------------------------------------------------------------------
# Ollama client
# ---------------------------------------------------------------------

def call_ollama_generate(
    prompt: str,
    model: str,
    ollama_url: str,
    temperature: float,
    top_p: float,
    repeat_penalty: float,
    timeout_seconds: int,
) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": temperature,
            "top_p": top_p,
            "repeat_penalty": repeat_penalty,
        },
    }

    request = urllib.request.Request(
        ollama_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Ollama request failed: {exc}") from exc

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Ollama returned invalid JSON envelope: {raw[:500]}") from exc

    response_text = parsed.get("response")

    if not isinstance(response_text, str):
        raise RuntimeError(f"Ollama response did not contain string field 'response': {parsed}")

    return response_text.strip()


def extract_json_object(text: str) -> Dict[str, Any]:
    """
    Extract first JSON object from an LLM response.

    The prompt requests strict JSON, but this makes the script robust if the
    model accidentally adds text around it.
    """

    text = text.strip()

    try:
        value = json.loads(text)
        if isinstance(value, dict):
            return value
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or end <= start:
        raise ValueError(f"No JSON object found in model response: {text[:500]}")

    candidate = text[start : end + 1]

    try:
        value = json.loads(candidate)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Could not parse JSON object from model response: {candidate[:500]}") from exc

    if not isinstance(value, dict):
        raise ValueError("Parsed JSON was not an object.")

    return value


# ---------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------

def build_strict_support_prompt(
    chapter_id: str,
    retrieval_mode: str,
    paragraph: ParagraphInput,
    evidence_context: str,
    missing_evidence_ids: Sequence[str],
) -> str:
    missing_text = ", ".join(missing_evidence_ids) if missing_evidence_ids else "None"

    return f"""
You are a strict factual-support auditor for an Economic Bulletin RAG benchmark.

Your task:
Evaluate whether the paragraph's substantive claims are supported by the cited evidence.

Rules:
1. Use ONLY the cited evidence provided below.
2. Do NOT use your general knowledge.
3. Do NOT use external institutional knowledge.
4. If a claim might be true but is not supported by the cited evidence, mark it unsupported or not_checkable.
5. Be strict with:
   - numbers
   - dates
   - forecasts
   - causal claims
   - institutional attributions
   - direction of change, such as increase/decrease
   - geography, such as Italy vs euro area
6. Do not penalize headings or purely transitional text.
7. Return strict JSON only. No markdown. No prose outside JSON.

Chapter ID:
{chapter_id}

Retrieval mode:
{retrieval_mode}

Paragraph index:
{paragraph.paragraph_index}

Paragraph:
{paragraph.clean_text}

Cited evidence IDs:
{", ".join(paragraph.evidence_ids) if paragraph.evidence_ids else "None"}

Missing evidence IDs:
{missing_text}

Cited evidence:
{evidence_context if evidence_context else "No cited evidence text was available."}

Return JSON with exactly these keys:
{{
  "strict_verdict": "supported | partially_supported | unsupported | not_checkable",
  "strict_score": 0,
  "supported_claims": [],
  "partially_supported_claims": [],
  "unsupported_claims": [],
  "not_checkable_claims": [],
  "evidence_gaps": [],
  "severity": "none | low | medium | high",
  "reasoning": ""
}}

Scoring guidance:
- 100 = all substantive claims are directly supported by cited evidence.
- 70 = most claims supported, with minor partial support issues.
- 40 = important claims are only partially supported or some claims are unsupported.
- 0 = mostly unsupported, contradicted, or not checkable.
""".strip()


# ---------------------------------------------------------------------
# Result normalization
# ---------------------------------------------------------------------

def as_string_list(value: Any) -> List[str]:
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def clamp_score(value: Any) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        score = 0.0

    return max(0.0, min(100.0, round(score, 2)))


def normalize_severity(value: Any) -> str:
    severity = str(value or "none").strip().lower()
    if severity not in {"none", "low", "medium", "high"}:
        return "medium"
    return severity


def normalize_verdict(value: Any) -> str:
    verdict = str(value or "not_checkable").strip().lower()
    if verdict not in STRICT_VERDICTS:
        return "not_checkable"
    return verdict


def row_for_heading(paragraph: ParagraphInput) -> SemanticRow:
    return SemanticRow(
        paragraph_index=paragraph.paragraph_index,
        is_heading=True,
        word_count=paragraph.word_count,
        evidence_ids=paragraph.evidence_ids,
        paragraph_preview=text_preview(paragraph.clean_text),
        strict_verdict="supported",
        strict_score=100.0,
        severity="none",
        supported_claims=[],
        partially_supported_claims=[],
        unsupported_claims=[],
        not_checkable_claims=[],
        evidence_gaps=[],
        reasoning="Heading; semantic support check not required.",
    )


def row_for_uncited_paragraph(paragraph: ParagraphInput) -> SemanticRow:
    return SemanticRow(
        paragraph_index=paragraph.paragraph_index,
        is_heading=False,
        word_count=paragraph.word_count,
        evidence_ids=[],
        paragraph_preview=text_preview(paragraph.clean_text),
        strict_verdict="not_checkable",
        strict_score=0.0,
        severity="medium",
        supported_claims=[],
        partially_supported_claims=[],
        unsupported_claims=[],
        not_checkable_claims=[paragraph.clean_text],
        evidence_gaps=["Paragraph has no cited evidence markers."],
        reasoning="No evidence markers are present, so strict RAG faithfulness cannot be checked.",
    )


def row_from_llm(paragraph: ParagraphInput, parsed: Dict[str, Any]) -> SemanticRow:
    return SemanticRow(
        paragraph_index=paragraph.paragraph_index,
        is_heading=paragraph.is_heading,
        word_count=paragraph.word_count,
        evidence_ids=paragraph.evidence_ids,
        paragraph_preview=text_preview(paragraph.clean_text),
        strict_verdict=normalize_verdict(parsed.get("strict_verdict")),
        strict_score=clamp_score(parsed.get("strict_score")),
        severity=normalize_severity(parsed.get("severity")),
        supported_claims=as_string_list(parsed.get("supported_claims")),
        partially_supported_claims=as_string_list(parsed.get("partially_supported_claims")),
        unsupported_claims=as_string_list(parsed.get("unsupported_claims")),
        not_checkable_claims=as_string_list(parsed.get("not_checkable_claims")),
        evidence_gaps=as_string_list(parsed.get("evidence_gaps")),
        reasoning=str(parsed.get("reasoning", "")).strip(),
    )


# ---------------------------------------------------------------------
# Verification engine
# ---------------------------------------------------------------------

def verify_paragraph(
    paragraph: ParagraphInput,
    chapter_id: str,
    retrieval_mode: str,
    evidence_index: Dict[str, Dict[str, Any]],
    args: argparse.Namespace,
) -> SemanticRow:
    if paragraph.is_heading:
        return row_for_heading(paragraph)

    if not paragraph.clean_text:
        return row_for_heading(paragraph)

    if not paragraph.evidence_ids and not args.check_uncited_paragraphs:
        return row_for_uncited_paragraph(paragraph)

    evidence_context, missing_ids = build_cited_evidence_context(
        evidence_ids=paragraph.evidence_ids,
        evidence_index=evidence_index,
        max_chars_per_evidence=args.max_chars_per_evidence,
    )

    prompt = build_strict_support_prompt(
        chapter_id=chapter_id,
        retrieval_mode=retrieval_mode,
        paragraph=paragraph,
        evidence_context=evidence_context,
        missing_evidence_ids=missing_ids,
    )

    if args.dry_run:
        return SemanticRow(
            paragraph_index=paragraph.paragraph_index,
            is_heading=paragraph.is_heading,
            word_count=paragraph.word_count,
            evidence_ids=paragraph.evidence_ids,
            paragraph_preview=text_preview(paragraph.clean_text),
            strict_verdict="not_checkable",
            strict_score=0.0,
            severity="medium",
            supported_claims=[],
            partially_supported_claims=[],
            unsupported_claims=[],
            not_checkable_claims=[paragraph.clean_text],
            evidence_gaps=[],
            reasoning="Dry run: LLM semantic check was not executed.",
        )

    response_text = call_ollama_generate(
        prompt=prompt,
        model=args.model,
        ollama_url=args.ollama_url,
        temperature=args.temperature,
        top_p=args.top_p,
        repeat_penalty=args.repeat_penalty,
        timeout_seconds=args.timeout_seconds,
    )

    parsed = extract_json_object(response_text)
    return row_from_llm(paragraph, parsed)


def run_verification(
    paragraphs: Sequence[ParagraphInput],
    evidence_index: Dict[str, Dict[str, Any]],
    args: argparse.Namespace,
) -> List[SemanticRow]:
    rows: List[SemanticRow] = []

    for paragraph in paragraphs:
        print(
            f"[semantic] paragraph={paragraph.paragraph_index} "
            f"words={paragraph.word_count} "
            f"evidence={','.join(paragraph.evidence_ids) if paragraph.evidence_ids else '-'}"
        )

        row = verify_paragraph(
            paragraph=paragraph,
            chapter_id=args.chapter_id,
            retrieval_mode=args.retrieval_mode,
            evidence_index=evidence_index,
            args=args,
        )

        rows.append(row)

        if args.sleep_seconds > 0:
            time.sleep(args.sleep_seconds)

    return rows


# ---------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------

def summarize_rows(
    rows: Sequence[SemanticRow],
    chapter_id: str,
    retrieval_mode: str,
    draft_path: Path,
    evidence_path: Path,
) -> Dict[str, Any]:
    non_heading_rows = [row for row in rows if not row.is_heading]

    strict_counts = Counter(row.strict_verdict for row in non_heading_rows)

    supported = strict_counts.get("supported", 0)
    partially_supported = strict_counts.get("partially_supported", 0)
    unsupported = strict_counts.get("unsupported", 0)
    not_checkable = strict_counts.get("not_checkable", 0)

    total = len(non_heading_rows)

    if total:
        semantic_support_score = 100.0 * (
            supported + 0.5 * partially_supported
        ) / total
    else:
        semantic_support_score = 0.0

    unsupported_claims = [
        claim
        for row in non_heading_rows
        for claim in row.unsupported_claims
    ]

    not_checkable_claims = [
        claim
        for row in non_heading_rows
        for claim in row.not_checkable_claims
    ]

    high_severity = sum(1 for row in non_heading_rows if row.severity == "high")
    medium_severity = sum(1 for row in non_heading_rows if row.severity == "medium")

    if high_severity > 0:
        status = "fail"
    elif unsupported > 0 or medium_severity > 0 or not_checkable > 0:
        status = "warning"
    else:
        status = "pass"

    return {
        "chapter_id": chapter_id,
        "retrieval_mode": retrieval_mode,
        "draft_path": str(draft_path),
        "evidence_path": str(evidence_path),

        "paragraph_count": len(rows),
        "non_heading_paragraph_count": total,

        "strict_supported_paragraphs": supported,
        "strict_partially_supported_paragraphs": partially_supported,
        "strict_unsupported_paragraphs": unsupported,
        "strict_not_checkable_paragraphs": not_checkable,

        "strict_counts": dict(strict_counts),

        # This is the faithfulness score used downstream.
        "semantic_support_score": round(semantic_support_score, 2),
        "strict_rag_faithfulness_score": round(semantic_support_score, 2),

        "unsupported_claim_count": len(unsupported_claims),
        "not_checkable_claim_count": len(not_checkable_claims),

        "medium_severity_paragraphs": medium_severity,
        "high_severity_paragraphs": high_severity,

        "overall_semantic_status": status,
    }


# ---------------------------------------------------------------------
# Writers
# ---------------------------------------------------------------------

def list_to_cell(values: Sequence[str]) -> str:
    return " | ".join(values)


def write_csv(path: Path, rows: Sequence[SemanticRow]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "paragraph_index",
        "is_heading",
        "word_count",
        "evidence_ids",
        "strict_verdict",
        "strict_score",
        "severity",
        "supported_claims",
        "partially_supported_claims",
        "unsupported_claims",
        "not_checkable_claims",
        "evidence_gaps",
        "reasoning",
        "paragraph_preview",
    ]

    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for row in rows:
            writer.writerow(
                {
                    "paragraph_index": row.paragraph_index,
                    "is_heading": row.is_heading,
                    "word_count": row.word_count,
                    "evidence_ids": list_to_cell(row.evidence_ids),
                    "strict_verdict": row.strict_verdict,
                    "strict_score": row.strict_score,
                    "severity": row.severity,
                    "supported_claims": list_to_cell(row.supported_claims),
                    "partially_supported_claims": list_to_cell(row.partially_supported_claims),
                    "unsupported_claims": list_to_cell(row.unsupported_claims),
                    "not_checkable_claims": list_to_cell(row.not_checkable_claims),
                    "evidence_gaps": list_to_cell(row.evidence_gaps),
                    "reasoning": row.reasoning,
                    "paragraph_preview": row.paragraph_preview,
                }
            )


def markdown_escape(value: Any) -> str:
    text = "" if value is None else str(value)
    return text.replace("|", "\\|")


def write_markdown(path: Path, summary: Dict[str, Any], rows: Sequence[SemanticRow]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    lines: List[str] = []

    lines.append(f"# Semantic support verification — {summary['retrieval_mode']}")
    lines.append("")
    lines.append(f"Chapter: `{summary['chapter_id']}`")
    lines.append("")
    lines.append(f"Overall semantic status: **{summary['overall_semantic_status'].upper()}**")
    lines.append("")

    lines.append("## Summary")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---:|")

    summary_keys = [
        "paragraph_count",
        "non_heading_paragraph_count",
        "strict_supported_paragraphs",
        "strict_partially_supported_paragraphs",
        "strict_unsupported_paragraphs",
        "strict_not_checkable_paragraphs",
        "semantic_support_score",
        "strict_rag_faithfulness_score",
        "unsupported_claim_count",
        "not_checkable_claim_count",
        "medium_severity_paragraphs",
        "high_severity_paragraphs",
    ]

    for key in summary_keys:
        lines.append(f"| `{key}` | {markdown_escape(summary.get(key))} |")

    lines.append("")

    lines.append("## Strict verdict counts")
    lines.append("")
    lines.append("| Verdict | Count |")
    lines.append("|---|---:|")

    counts = summary.get("strict_counts", {})
    if isinstance(counts, dict):
        for verdict in ("supported", "partially_supported", "unsupported", "not_checkable"):
            lines.append(f"| {verdict} | {counts.get(verdict, 0)} |")

    lines.append("")

    lines.append("## Paragraph-level checks")
    lines.append("")
    lines.append("| # | Verdict | Score | Severity | Evidence IDs | Preview |")
    lines.append("|---:|---|---:|---|---|---|")

    for row in rows:
        ids = ", ".join(f"`{eid}`" for eid in row.evidence_ids)
        lines.append(
            f"| {row.paragraph_index} "
            f"| {row.strict_verdict} "
            f"| {row.strict_score:.2f} "
            f"| {row.severity} "
            f"| {ids} "
            f"| {markdown_escape(row.paragraph_preview)} |"
        )

    lines.append("")

    lines.append("## Detailed findings")
    lines.append("")

    for row in rows:
        if row.is_heading:
            continue

        lines.append(f"### Paragraph {row.paragraph_index}")
        lines.append("")
        lines.append(f"Preview: {row.paragraph_preview}")
        lines.append("")
        lines.append(f"- Evidence IDs: {', '.join(row.evidence_ids) if row.evidence_ids else 'None'}")
        lines.append(f"- Verdict: **{row.strict_verdict}**")
        lines.append(f"- Score: `{row.strict_score:.2f}`")
        lines.append(f"- Severity: `{row.severity}`")
        lines.append("")

        if row.supported_claims:
            lines.append("Supported claims:")
            for claim in row.supported_claims:
                lines.append(f"- {claim}")
            lines.append("")

        if row.partially_supported_claims:
            lines.append("Partially supported claims:")
            for claim in row.partially_supported_claims:
                lines.append(f"- {claim}")
            lines.append("")

        if row.unsupported_claims:
            lines.append("Unsupported claims:")
            for claim in row.unsupported_claims:
                lines.append(f"- {claim}")
            lines.append("")

        if row.not_checkable_claims:
            lines.append("Not-checkable claims:")
            for claim in row.not_checkable_claims:
                lines.append(f"- {claim}")
            lines.append("")

        if row.evidence_gaps:
            lines.append("Evidence gaps:")
            for gap in row.evidence_gaps:
                lines.append(f"- {gap}")
            lines.append("")

        lines.append("Reasoning:")
        lines.append("")
        lines.append(row.reasoning or "_No reasoning provided._")
        lines.append("")

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_full_json(path: Path, summary: Dict[str, Any], rows: Sequence[SemanticRow]) -> None:
    output = {
        "summary": summary,
        "rows": [asdict(row) for row in rows],
    }
    write_json(path, output)


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Semantic faithfulness verifier for RAG-generated Economic Bulletin drafts."
    )

    parser.add_argument("--chapter-id", required=True)
    parser.add_argument("--retrieval-mode", required=True, choices=["vector", "graph", "hybrid"])

    parser.add_argument("--draft", required=True, type=Path)
    parser.add_argument("--evidence", required=True, type=Path)

    parser.add_argument("--output-md", required=True, type=Path)
    parser.add_argument("--output-csv", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)

    parser.add_argument("--model", default="gemma4:31b")
    parser.add_argument("--ollama-url", default="http://localhost:11434/api/generate")

    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--top-p", type=float, default=1.0)
    parser.add_argument("--repeat-penalty", type=float, default=1.05)

    parser.add_argument("--timeout-seconds", type=int, default=180)
    parser.add_argument("--sleep-seconds", type=float, default=0.0)

    parser.add_argument(
        "--max-chars-per-evidence",
        type=int,
        default=3500,
        help="Maximum characters included per cited evidence item.",
    )

    parser.add_argument(
        "--check-uncited-paragraphs",
        action="store_true",
        help=(
            "If set, uncited paragraphs are also sent to the LLM. "
            "By default they are marked not_checkable."
        ),
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Do not call Ollama; emit structural not_checkable outputs.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    draft_text = read_text(args.draft)
    evidence_json = read_json(args.evidence)

    evidence_items = get_evidence_items(evidence_json)
    evidence_index = build_evidence_index(evidence_items)

    paragraphs = parse_draft(draft_text)

    rows = run_verification(
        paragraphs=paragraphs,
        evidence_index=evidence_index,
        args=args,
    )

    summary = summarize_rows(
        rows=rows,
        chapter_id=args.chapter_id,
        retrieval_mode=args.retrieval_mode,
        draft_path=args.draft,
        evidence_path=args.evidence,
    )

    write_csv(args.output_csv, rows)
    write_markdown(args.output_md, summary, rows)
    write_full_json(args.output_json, summary, rows)

    print("")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print("")
    print(f"Wrote Markdown: {args.output_md}")
    print(f"Wrote CSV: {args.output_csv}")
    print(f"Wrote JSON: {args.output_json}")


if __name__ == "__main__":
    main()
