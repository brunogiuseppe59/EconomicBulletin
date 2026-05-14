#!/usr/bin/env python3
"""
rebuild_normalized_evidence.py

Convert older chapter-local evidence bundles or current_evidence files into the
canonical normalized_evidence.v1 schema.

Canonical output shape:

{
  "schema_version": "normalized_evidence.v1",
  "chapter_id": "...",
  "retrieval_mode": "vector|graph|hybrid",
  "summary": {...},
  "items": [...]
}

This script is intentionally permissive on input and strict on output.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------
# I/O helpers
# ---------------------------------------------------------------------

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
# Evidence extraction from old shapes
# ---------------------------------------------------------------------

def find_candidate_evidence_lists(data: Any) -> List[tuple[str, List[Dict[str, Any]]]]:
    """
    Find evidence-like lists inside a JSON object.

    Supports:
    - new-ish keys: items, evidence, records, sources, results
    - old cyclical prototype keys:
      current_items, headline_activity, industry, demand, confidence,
      external_context, forecast_context, historical_analogs, graph_context,
      style_examples
    """

    candidates: List[tuple[str, List[Dict[str, Any]]]] = []

    if isinstance(data, list):
        records = [x for x in data if isinstance(x, dict)]
        if records:
            candidates.append(("items", records))
        return candidates

    if not isinstance(data, dict):
        return candidates

    preferred_keys = [
        "items",
        "evidence",
        "records",
        "sources",
        "results",
        "normalized_evidence",
        "normalized_items",
        "evidence_items",
    ]

    legacy_keys = [
        "current_items",
        "headline_activity",
        "industry",
        "demand",
        "confidence",
        "external_context",
        "forecast_context",
        "historical_analogs",
        "graph_context",
        "style_examples",
        "key_messages",
    ]

    for key in preferred_keys + legacy_keys:
        value = data.get(key)
        if isinstance(value, list):
            records = []

            for x in value:
                if isinstance(x, dict):
                    records.append(x)
                elif isinstance(x, str):
                    # Convert plain strings such as key messages into evidence-like records.
                    records.append(
                        {
                            "text": x,
                            "source_type": key,
                            "source_name": key,
                        }
                    )

            if records:
                candidates.append((key, records))

    return candidates


def infer_text(item: Dict[str, Any]) -> str:
    """
    Extract the best available text from an evidence item.
    """

    for key in ("text", "raw_excerpt", "excerpt", "content", "body", "description"):
        value = item.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()

    graph_ref = item.get("graph_ref")
    if isinstance(graph_ref, dict):
        rel_props = graph_ref.get("relationship_properties")
        if isinstance(rel_props, dict):
            evidence = rel_props.get("evidence")
            if isinstance(evidence, str) and evidence.strip():
                return evidence.strip()

    supporting_chunks = item.get("supporting_chunks")
    if isinstance(supporting_chunks, list):
        parts = []
        for chunk in supporting_chunks:
            if isinstance(chunk, dict):
                for key in ("text", "chunk_text", "raw_excerpt"):
                    value = chunk.get(key)
                    if isinstance(value, str) and value.strip():
                        parts.append(value.strip())
            elif isinstance(chunk, str) and chunk.strip():
                parts.append(chunk.strip())
        if parts:
            return "\n\n".join(parts)

    return ""


def infer_evidence_backend(item: Dict[str, Any], retrieval_mode: str, group_name: str) -> str:
    """
    Infer evidence backend.
    """

    value = item.get("evidence_backend")
    if isinstance(value, str) and value.strip():
        return value.strip()

    backend = item.get("backend")
    if isinstance(backend, str) and backend.strip():
        return backend.strip()

    source_type = str(item.get("source_type", "")).lower()

    if "neo4j" in source_type or "graph" in group_name.lower() or item.get("graph_ref"):
        return "neo4j"

    if "historical" in group_name.lower() or "style" in group_name.lower():
        return "history"

    if retrieval_mode == "graph":
        return "neo4j"

    return "manifest_source"


def infer_hybrid_component(item: Dict[str, Any], retrieval_mode: str, group_name: str) -> Optional[str]:
    """
    Infer hybrid component.
    """

    value = item.get("hybrid_component")
    if isinstance(value, str) and value.strip():
        return value.strip()

    component = item.get("component")
    if isinstance(component, str) and component.strip():
        return component.strip()

    backend = infer_evidence_backend(item, retrieval_mode, group_name)

    if retrieval_mode == "hybrid":
        if backend == "neo4j":
            return "graph"
        if backend == "history":
            return "history"
        return "vector"

    if retrieval_mode in {"vector", "graph"}:
        return retrieval_mode

    return None


def infer_source_name(item: Dict[str, Any], group_name: str) -> str:
    """
    Infer source name.
    """

    for key in ("source_name", "title", "name"):
        value = item.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()

    graph_ref = item.get("graph_ref")
    if isinstance(graph_ref, dict):
        source = graph_ref.get("source")
        relation = graph_ref.get("relation")
        target = graph_ref.get("target")
        if source and relation and target:
            return f"KG edge: {source} --{relation}--> {target}"

    return group_name


def normalize_one_item(
    item: Dict[str, Any],
    evidence_id: str,
    chapter_id: str,
    retrieval_mode: str,
    group_name: str,
) -> Dict[str, Any]:
    """
    Convert one old evidence item into canonical normalized_evidence.v1 item.
    """

    text = infer_text(item)

    source_type = item.get("source_type")
    if not isinstance(source_type, str) or not source_type.strip():
        source_type = group_name

    evidence_backend = infer_evidence_backend(item, retrieval_mode, group_name)
    hybrid_component = infer_hybrid_component(item, retrieval_mode, group_name)

    return {
        "evidence_id": evidence_id,
        "chapter_id": chapter_id,
        "retrieval_mode": retrieval_mode,
        "evidence_backend": evidence_backend,
        "hybrid_component": hybrid_component,
        "source_id": item.get("source_id") or item.get("id") or evidence_id,
        "source_name": infer_source_name(item, group_name),
        "source_type": source_type,
        "text": text,
        "raw_excerpt": item.get("raw_excerpt") or item.get("excerpt") or text,
        "source_ref": item.get("source_ref") or {},
        "graph_ref": item.get("graph_ref") or {},
        "supporting_chunks": item.get("supporting_chunks") or [],
        "quality_flags": item.get("quality_flags") or [],
        "metadata": {
            "original_group": group_name,
            "original_source_id": item.get("source_id"),
            "original_id": item.get("id"),
        },
    }


def build_canonical_normalized_evidence(
    input_data: Any,
    chapter_id: str,
    retrieval_mode: str,
) -> Dict[str, Any]:
    """
    Build canonical normalized evidence object.
    """

    candidates = find_candidate_evidence_lists(input_data)

    items: List[Dict[str, Any]] = []
    seen_fingerprints = set()

    counter = 1

    for group_name, records in candidates:
        for record in records:
            text = infer_text(record)

            # Skip completely empty records.
            if not text and not record.get("graph_ref"):
                continue

            fingerprint = (
                group_name,
                str(record.get("source_id") or record.get("id") or ""),
                text[:300],
            )

            if fingerprint in seen_fingerprints:
                continue

            seen_fingerprints.add(fingerprint)

            evidence_id = record.get("evidence_id")

            if not isinstance(evidence_id, str) or not evidence_id.startswith("E"):
                evidence_id = f"E{counter:04d}"

            normalized = normalize_one_item(
                item=record,
                evidence_id=evidence_id,
                chapter_id=chapter_id,
                retrieval_mode=retrieval_mode,
                group_name=group_name,
            )

            items.append(normalized)
            counter += 1

    backend_counts = Counter(item["evidence_backend"] for item in items)
    component_counts = Counter(
        item["hybrid_component"] for item in items if item.get("hybrid_component")
    )

    output = {
        "schema_version": "normalized_evidence.v1",
        "chapter_id": chapter_id,
        "retrieval_mode": retrieval_mode,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "item_count": len(items),
            "backend_counts": dict(backend_counts),
            "component_counts": dict(component_counts),
        },
        "items": items,
    }

    return output


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Rebuild canonical normalized_evidence.json from older evidence JSON."
    )

    parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="Input evidence JSON file, old or new shape.",
    )

    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Output canonical normalized_evidence.json.",
    )

    parser.add_argument(
        "--chapter-id",
        required=True,
        help="Chapter ID, e.g. cyclical_movement.",
    )

    parser.add_argument(
        "--retrieval-mode",
        required=True,
        choices=["vector", "graph", "hybrid"],
        help="Retrieval mode.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    input_data = read_json(args.input)

    output = build_canonical_normalized_evidence(
        input_data=input_data,
        chapter_id=args.chapter_id,
        retrieval_mode=args.retrieval_mode,
    )

    write_json(args.output, output)

    print(f"Wrote canonical normalized evidence to {args.output}")
    print(json.dumps(output["summary"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
