#!/usr/bin/env python3
"""
Normalize chapter evidence across vector, graph, and hybrid RAG modes.

Purpose
-------
This script reads the output of collect_evidence.py and writes a normalized
JSON artifact that downstream scripts can consume consistently, regardless of
whether evidence came from:

- vector/source RAG
- graph/Neo4j RAG
- hybrid RAG

The normalizer preserves traceability fields such as retrieval_mode,
evidence_backend, hybrid_component, source_id, source_name, URL, graph_ref,
supporting_chunks, and raw excerpts.

Typical usage
-------------

Vector:
python normalize_evidence.py \
  --input ./data/current_evidence_vector.json \
  --output ./data/normalized_evidence_vector.json

Graph:
python normalize_evidence.py \
  --input ./data/current_evidence_graph.json \
  --output ./data/normalized_evidence_graph.json

Hybrid:
python normalize_evidence.py \
  --input ./data/current_evidence_hybrid.json \
  --output ./data/normalized_evidence_hybrid.json

Output schema
-------------
The output contains:

{
  "chapter_id": "...",
  "retrieval_mode": "vector|graph|hybrid",
  "summary": {...},
  "items": [
    {
      "evidence_id": "E0001",
      "retrieval_mode": "...",
      "evidence_backend": "...",
      "hybrid_component": "graph|vector|null",
      "source_type": "...",
      "title": "...",
      "claim": "...",
      "text": "...",
      "source_ref": {...},
      "graph_ref": {... or null},
      "supporting_chunks": [...],
      "quality_flags": [...],
      "raw_item": {... optional}
    }
  ]
}
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


MIN_TEXT_CHARS_DEFAULT = 80
MAX_TEXT_CHARS_DEFAULT = 3500


# Evidence fields that are useful but may become too bulky in downstream prompts.
# By default we keep them in raw_item only if --include-raw is passed.
BULKY_METADATA_KEYS = {
    "neo4j_record",
}


# ---------------------------------------------------------------------
# Generic utilities
# ---------------------------------------------------------------------


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def safe_str(value: Any) -> str:
    if value is None:
        return ""
    return str(value)


def first_present(row: Dict[str, Any], keys: Iterable[str], default: str = "") -> str:
    for key in keys:
        value = row.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return default


def collapse_whitespace(text: str) -> str:
    text = safe_str(text).replace("\xa0", " ")
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def truncate_text(text: str, max_chars: int) -> str:
    text = collapse_whitespace(text)
    if max_chars <= 0 or len(text) <= max_chars:
        return text

    cut = text[:max_chars]
    last_stop = max(cut.rfind(". "), cut.rfind("; "), cut.rfind(": "), cut.rfind("! "), cut.rfind("? "))
    if last_stop >= int(max_chars * 0.65):
        return cut[: last_stop + 1].strip()
    return cut.rstrip() + "..."


def normalize_retrieval_mode(mode: str) -> str:
    mode = safe_str(mode).strip().lower()
    if mode in {"vector", "graph", "hybrid"}:
        return mode
    return mode or "unknown"


def infer_hybrid_component(item: Dict[str, Any]) -> Optional[str]:
    component = first_present(item, ["hybrid_component"])
    if component:
        return component

    extra = item.get("extra_metadata") or {}
    if isinstance(extra, dict):
        component = first_present(extra, ["hybrid_component"])
        if component:
            return component

    backend = first_present(item, ["evidence_backend"])
    if backend == "neo4j":
        return "graph"
    if backend in {"manifest_source", "chromadb", "vector_store"}:
        return "vector"
    return None


def compact_metadata(metadata: Any, include_bulky: bool = False) -> Dict[str, Any]:
    if not isinstance(metadata, dict):
        return {}

    out: Dict[str, Any] = {}
    for key, value in metadata.items():
        if not include_bulky and key in BULKY_METADATA_KEYS:
            continue
        out[key] = value
    return out


# ---------------------------------------------------------------------
# Source and graph reference extraction
# ---------------------------------------------------------------------


def build_source_ref(item: Dict[str, Any], extra: Dict[str, Any]) -> Dict[str, Any]:
    """Build a stable source reference for traceability."""

    # Graph items may carry chunk metadata in supporting chunks or graph_ref.
    graph_ref = extra.get("graph_ref") if isinstance(extra.get("graph_ref"), dict) else {}

    supporting_chunks = extra.get("supporting_chunks")
    first_chunk = None
    if isinstance(supporting_chunks, list) and supporting_chunks:
        for chunk in supporting_chunks:
            if isinstance(chunk, dict):
                first_chunk = chunk
                break
    first_chunk = first_chunk or {}

    return {
        "source_id": first_present(item, ["source_id"]),
        "source_name": first_present(item, ["source_name"]),
        "url": first_present(item, ["url"]),
        "content_type": first_present(item, ["content_type"]),
        "document_id": first_present(item, ["doc_id", "document_id"]) or safe_str(first_chunk.get("doc_id")) or safe_str(graph_ref.get("doc_id")),
        "chunk_id": first_present(item, ["chunk_id"]) or safe_str(first_chunk.get("chunk_id")) or safe_str(graph_ref.get("chunk_id")),
        "file_name": first_present(item, ["file_name"]) or safe_str(first_chunk.get("file_name")),
        "page_start": first_present(item, ["page_start"]) or safe_str(first_chunk.get("page_start")),
        "page_end": first_present(item, ["page_end"]) or safe_str(first_chunk.get("page_end")),
        "chunk_index": first_present(item, ["chunk_index"]) or safe_str(first_chunk.get("chunk_index")),
    }


def build_graph_ref(item: Dict[str, Any], extra: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Return graph reference when present or infer it from graph evidence."""
    graph_ref = extra.get("graph_ref")
    if isinstance(graph_ref, dict) and graph_ref:
        return graph_ref

    if first_present(item, ["source_type"]) in {"neo4j_entity_relation", "neo4j_graph_edge"}:
        claim = first_present(item, ["claim"])
        return {
            "claim": claim,
            "source_name": first_present(item, ["source_name"]),
            "measure": first_present(item, ["measure"]),
            "topic": first_present(item, ["topic"]),
        }

    return None


def get_supporting_chunks(extra: Dict[str, Any]) -> List[Dict[str, Any]]:
    chunks = extra.get("supporting_chunks")
    if not isinstance(chunks, list):
        return []

    clean_chunks: List[Dict[str, Any]] = []
    for chunk in chunks:
        if not isinstance(chunk, dict):
            continue
        clean_chunks.append(
            {
                "chunk_id": safe_str(chunk.get("chunk_id")),
                "doc_id": safe_str(chunk.get("doc_id")),
                "file_name": safe_str(chunk.get("file_name")),
                "chunk_index": safe_str(chunk.get("chunk_index")),
                "page_start": safe_str(chunk.get("page_start")),
                "page_end": safe_str(chunk.get("page_end")),
                "text": collapse_whitespace(safe_str(chunk.get("text"))),
            }
        )
    return clean_chunks


# ---------------------------------------------------------------------
# Quality flags and normalization
# ---------------------------------------------------------------------


def quality_flags_for_item(text: str, item: Dict[str, Any], source_ref: Dict[str, Any], graph_ref: Optional[Dict[str, Any]]) -> List[str]:
    flags: List[str] = []

    status = first_present(item, ["collection_status"])
    if status and status != "ok":
        flags.append(f"collection_status:{status}")

    if not text:
        flags.append("empty_text")
    elif len(text) < MIN_TEXT_CHARS_DEFAULT:
        flags.append("short_text")

    if not source_ref.get("url") and first_present(item, ["evidence_backend"]) != "neo4j":
        flags.append("missing_url")

    if first_present(item, ["evidence_backend"]) == "neo4j" and not graph_ref:
        flags.append("missing_graph_ref")

    if first_present(item, ["evidence_backend"]) == "neo4j" and not source_ref.get("chunk_id"):
        flags.append("missing_supporting_chunk_id")

    source_name = first_present(item, ["source_name"])
    if re.search(r"BCE1|LSEG|Fonte:", source_name, flags=re.IGNORECASE):
        flags.append("possible_ocr_or_source_noise")

    return flags


def normalize_one_item(
    item: Dict[str, Any],
    index: int,
    parent_retrieval_mode: str,
    chapter_id: str,
    quarter: str,
    target_geography: str,
    include_raw: bool,
    max_text_chars: int,
) -> Dict[str, Any]:
    extra = compact_metadata(item.get("extra_metadata") or {}, include_bulky=include_raw)

    retrieval_mode = normalize_retrieval_mode(first_present(item, ["retrieval_mode"], parent_retrieval_mode))
    evidence_backend = first_present(item, ["evidence_backend"], "unknown")
    hybrid_component = infer_hybrid_component(item) if retrieval_mode == "hybrid" else None

    raw_text = first_present(item, ["raw_excerpt", "text", "excerpt", "snippet"])
    text = truncate_text(raw_text, max_chars=max_text_chars)

    source_ref = build_source_ref(item, extra)
    graph_ref = build_graph_ref(item, extra)
    supporting_chunks = get_supporting_chunks(extra)

    normalized = {
        "evidence_id": f"E{index:04d}",
        "chapter_id": chapter_id,
        "quarter": quarter,
        "target_geography": target_geography,
        "retrieval_mode": retrieval_mode,
        "evidence_backend": evidence_backend,
        "hybrid_component": hybrid_component,
        "source_type": first_present(item, ["source_type"], "unknown"),
        "category": first_present(item, ["category"]),
        "topic": first_present(item, ["topic"]),
        "measure": first_present(item, ["measure"]),
        "geography": first_present(item, ["geography"], target_geography),
        "reliability": first_present(item, ["reliability"]),
        "title": first_present(item, ["source_name"], f"Evidence {index}"),
        "claim": first_present(item, ["claim"]),
        "text": text,
        "text_char_count": len(text),
        "source_ref": source_ref,
        "graph_ref": graph_ref,
        "supporting_chunks": supporting_chunks,
        "collection_status": first_present(item, ["collection_status"], "unknown"),
        "notes": item.get("notes") or [],
        "quality_flags": quality_flags_for_item(text, item, source_ref, graph_ref),
        "metadata": extra,
    }

    if include_raw:
        normalized["raw_item"] = item

    return normalized


def normalize_payload(
    payload: Dict[str, Any],
    include_raw: bool = False,
    min_text_chars: int = MIN_TEXT_CHARS_DEFAULT,
    max_text_chars: int = MAX_TEXT_CHARS_DEFAULT,
) -> Dict[str, Any]:
    items = payload.get("items") or []
    if not isinstance(items, list):
        raise ValueError("Input evidence JSON must contain an 'items' list")

    chapter_id = safe_str(payload.get("chapter_id") or "unknown_chapter")
    quarter = safe_str(payload.get("quarter"))
    target_geography = safe_str(payload.get("target_geography"))
    parent_retrieval_mode = normalize_retrieval_mode(safe_str(payload.get("retrieval_mode") or "unknown"))

    normalized_items: List[Dict[str, Any]] = []
    for index, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            continue
        normalized_items.append(
            normalize_one_item(
                item=item,
                index=index,
                parent_retrieval_mode=parent_retrieval_mode,
                chapter_id=chapter_id,
                quarter=quarter,
                target_geography=target_geography,
                include_raw=include_raw,
                max_text_chars=max_text_chars,
            )
        )

    # Optional filter: keep all items by default, but compute usable counts.
    usable_items = [
        item for item in normalized_items
        if item.get("collection_status") == "ok" and item.get("text") and len(item.get("text", "")) >= min_text_chars
    ]

    retrieval_counts = Counter(item.get("retrieval_mode") or "unknown" for item in normalized_items)
    backend_counts = Counter(item.get("evidence_backend") or "unknown" for item in normalized_items)
    component_counts = Counter(item.get("hybrid_component") or item.get("retrieval_mode") or "unknown" for item in normalized_items)
    status_counts = Counter(item.get("collection_status") or "unknown" for item in normalized_items)

    flag_counts: Counter[str] = Counter()
    for item in normalized_items:
        for flag in item.get("quality_flags", []) or []:
            flag_counts[flag] += 1

    return {
        "chapter_id": chapter_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source_created_at": payload.get("created_at"),
        "quarter": quarter,
        "target_geography": target_geography,
        "retrieval_mode": parent_retrieval_mode,
        "source_artifacts": payload.get("source_artifacts") or {},
        "normalization": {
            "script": "normalize_evidence.py",
            "include_raw": include_raw,
            "min_text_chars": min_text_chars,
            "max_text_chars": max_text_chars,
            "schema_version": "normalized_evidence_v2",
        },
        "summary": {
            "input_item_count": len(items),
            "normalized_item_count": len(normalized_items),
            "usable_item_count": len(usable_items),
            "retrieval_counts": dict(retrieval_counts),
            "backend_counts": dict(backend_counts),
            "component_counts": dict(component_counts),
            "status_counts": dict(status_counts),
            "quality_flag_counts": dict(flag_counts),
        },
        "items": normalized_items,
    }


# ---------------------------------------------------------------------
# Optional Markdown audit report
# ---------------------------------------------------------------------


def build_markdown_report(normalized: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append(f"# Normalized evidence report — {normalized.get('chapter_id')}")
    lines.append("")
    lines.append("## Summary")
    lines.append("")

    summary = normalized.get("summary") or {}
    for key in [
        "input_item_count",
        "normalized_item_count",
        "usable_item_count",
        "retrieval_counts",
        "backend_counts",
        "component_counts",
        "status_counts",
        "quality_flag_counts",
    ]:
        lines.append(f"- **{key}**: `{summary.get(key)}`")
    lines.append("")

    lines.append("## Evidence preview")
    lines.append("")
    for item in normalized.get("items", [])[:20]:
        lines.append(f"### {item.get('evidence_id')} — {item.get('title')}")
        lines.append("")
        lines.append(f"- Retrieval mode: `{item.get('retrieval_mode')}`")
        lines.append(f"- Backend: `{item.get('evidence_backend')}`")
        if item.get("hybrid_component"):
            lines.append(f"- Hybrid component: `{item.get('hybrid_component')}`")
        if item.get("graph_ref"):
            graph_ref = item.get("graph_ref") or {}
            source = graph_ref.get("source") or graph_ref.get("source_name") or ""
            rel = graph_ref.get("relation") or graph_ref.get("measure") or ""
            target = graph_ref.get("target") or ""
            if source or rel or target:
                lines.append(f"- Graph ref: `{source} --{rel}--> {target}`")
        source_ref = item.get("source_ref") or {}
        if source_ref.get("chunk_id"):
            lines.append(f"- Chunk: `{source_ref.get('chunk_id')}`")
        if item.get("quality_flags"):
            lines.append(f"- Flags: `{', '.join(item.get('quality_flags'))}`")
        text = item.get("text") or ""
        preview = text[:500].replace("\n", " ")
        lines.append("")
        lines.append(f"> {preview}")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Normalize chapter evidence across vector, graph, and hybrid RAG modes.")
    parser.add_argument("--input", required=True, type=Path, help="Input evidence JSON from collect_evidence.py")
    parser.add_argument("--output", required=True, type=Path, help="Output normalized evidence JSON")
    parser.add_argument(
        "--report",
        type=Path,
        default=None,
        help="Optional Markdown report path for quick inspection",
    )
    parser.add_argument(
        "--include-raw",
        action="store_true",
        help="Include full original raw evidence item inside each normalized item",
    )
    parser.add_argument(
        "--min-text-chars",
        type=int,
        default=MIN_TEXT_CHARS_DEFAULT,
        help=f"Minimum text length used for usable_item_count. Default: {MIN_TEXT_CHARS_DEFAULT}",
    )
    parser.add_argument(
        "--max-text-chars",
        type=int,
        default=MAX_TEXT_CHARS_DEFAULT,
        help=f"Maximum text length kept in normalized item text. Default: {MAX_TEXT_CHARS_DEFAULT}",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    payload = read_json(args.input)
    if not isinstance(payload, dict):
        raise SystemExit(f"Input must be a JSON object: {args.input}")

    normalized = normalize_payload(
        payload,
        include_raw=args.include_raw,
        min_text_chars=args.min_text_chars,
        max_text_chars=args.max_text_chars,
    )
    write_json(args.output, normalized)

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(build_markdown_report(normalized) + "\n", encoding="utf-8")

    summary = normalized.get("summary", {})
    print(f"Wrote normalized evidence to {args.output}")
    if args.report:
        print(f"Wrote report to {args.report}")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

