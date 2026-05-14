#!/usr/bin/env python3
"""
Build a section plan from normalized evidence for vector, graph, or hybrid RAG.

Purpose
-------
This script reads normalized evidence produced by normalize_evidence.py and
creates an auditable chapter/section plan for downstream drafting.

It supports three retrieval structures:

- vector RAG: manifest/source evidence only
- graph RAG: Neo4j KG evidence only
- hybrid RAG: graph evidence + vector/source evidence

The script is deterministic. It does not call an LLM. Its job is to select,
group, and order evidence so draft_section.py can write from a stable plan.

Typical usage
-------------

Vector:
python plan_section.py \
  --evidence ./data/normalized_evidence_vector.json \
  --output ./data/section_plan_vector.json \
  --report ./data/section_plan_vector.md
  --max-evidence-items "${MAX_EVIDENCE_ITEMS}" \
  --max-items-per-block "${MAX_ITEMS_PER_BLOCK}"


Graph:
python plan_section.py \
  --evidence ./data/normalized_evidence_graph.json \
  --output ./data/section_plan_graph.json \
  --report ./data/section_plan_graph.md
  --max-evidence-items "${MAX_EVIDENCE_ITEMS}" \
  --max-items-per-block "${MAX_ITEMS_PER_BLOCK}"

Hybrid:
python plan_section.py \
  --evidence ./data/normalized_evidence_hybrid.json \
  --output ./data/section_plan_hybrid.json \
  --report ./data/section_plan_hybrid.md
  --max-evidence-items "${MAX_EVIDENCE_ITEMS}" \
  --max-items-per-block "${MAX_ITEMS_PER_BLOCK}"
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Optional, Tuple


# ---------------------------------------------------------------------
# Chapter-specific planning policy
# ---------------------------------------------------------------------


DEFAULT_MAX_EVIDENCE_ITEMS = 30
DEFAULT_MAX_ITEMS_PER_BLOCK = 8


PLAN_BLOCKS_BY_CHAPTER = {
    "cyclical_movement": [
        {
            "block_id": "overview",
            "title": "Overall cyclical picture",
            "description": "Summarize the broad direction of activity, growth, and the business cycle.",
            "keywords": [
                "growth", "crescita", "gdp", "pil", "activity", "attività", "economic activity",
                "business cycle", "ciclo", "congiunturale", "euro area", "italy", "italia",
            ],
            "preferred_relations": ["INDICATES", "FORECASTS", "AFFECTS"],
        },
        {
            "block_id": "domestic_demand",
            "title": "Domestic demand, consumption and investment",
            "description": "Cover consumption, household spending, saving, investment, and demand conditions.",
            "keywords": [
                "consumption", "consumi", "consumer spending", "households", "famiglie", "savings",
                "risparmio", "investment", "investimenti", "demand", "domanda",
            ],
            "preferred_relations": ["AFFECTS", "INDICATES", "INCREASES", "DECREASES"],
        },
        {
            "block_id": "production_and_sectors",
            "title": "Production and sectoral activity",
            "description": "Cover industrial production, services, industry, firms, and sectoral signals.",
            "keywords": [
                "industrial production", "produzione industriale", "industry", "industria", "services",
                "servizi", "firms", "imprese", "manufacturing", "manifattura", "construction", "costruzioni",
            ],
            "preferred_relations": ["INDICATES", "AFFECTS", "INCREASES", "DECREASES"],
        },
        {
            "block_id": "external_context",
            "title": "External context and trade links",
            "description": "Cover exports, imports, foreign demand, global conditions, and euro-area spillovers.",
            "keywords": [
                "exports", "esportazioni", "imports", "importazioni", "trade", "commercio",
                "foreign", "estero", "global", "world", "euro area", "area dell'euro", "china", "united states",
            ],
            "preferred_relations": ["AFFECTS", "INDICATES", "FORECASTS"],
        },
        {
            "block_id": "risks_and_outlook",
            "title": "Risks and near-term outlook",
            "description": "Cover forecasts, risks, uncertainty, policy or external shocks affecting activity.",
            "keywords": [
                "forecast", "prevision", "projection", "proiezion", "outlook", "risk", "risch",
                "uncertainty", "incertezza", "tariffs", "dazi", "pnnr", "ngeb", "ngeu", "policy",
            ],
            "preferred_relations": ["FORECASTS", "AFFECTS", "CAUSES"],
        },
    ],
    "price_developments": [
        {
            "block_id": "overview",
            "title": "Overall price and inflation picture",
            "description": "Summarize the broad inflation and price environment.",
            "keywords": ["inflation", "inflazione", "prices", "prezzi", "hicp", "ipca", "consumer prices"],
            "preferred_relations": ["INDICATES", "FORECASTS", "AFFECTS"],
        },
        {
            "block_id": "components",
            "title": "Main price components",
            "description": "Cover energy, food, goods, services, and core inflation components.",
            "keywords": ["energy", "energia", "food", "alimentari", "services", "servizi", "goods", "beni", "core"],
            "preferred_relations": ["AFFECTS", "INDICATES", "INCREASES", "DECREASES"],
        },
        {
            "block_id": "expectations_and_policy",
            "title": "Expectations, policy and transmission",
            "description": "Cover inflation expectations, monetary policy, rates and related transmission channels.",
            "keywords": ["expectations", "aspettative", "ecb", "bce", "eurosystem", "tassi", "rates", "monetary"],
            "preferred_relations": ["AFFECTS", "FORECASTS", "INDICATES"],
        },
    ],
}


NOISY_TEXT_PATTERNS = [
    r"\bprivacy\b",
    r"\bcookie\b",
    r"\bcondividi\b",
    r"\bcontatti\b",
    r"\btorna su\b",
]

EXCLUDED_EVIDENCE_IDS_BY_CHAPTER = {
    "cyclical_movement": {
        "E0033",
    },
}
EXCLUDED_TEXT_PATTERNS_BY_CHAPTER = {
    "cyclical_movement": [],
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


def lower_blob(*values: Any) -> str:
    return " ".join(safe_str(v) for v in values).lower()


def first_present(row: Dict[str, Any], keys: Iterable[str], default: str = "") -> str:
    for key in keys:
        value = row.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return default


def relation_from_item(item: Dict[str, Any]) -> str:
    graph_ref = item.get("graph_ref") or {}
    if isinstance(graph_ref, dict):
        rel = graph_ref.get("relation") or graph_ref.get("measure")
        if rel:
            return safe_str(rel)
    return first_present(item, ["measure"])


def graph_edge_label(item: Dict[str, Any]) -> str:
    graph_ref = item.get("graph_ref") or {}
    if not isinstance(graph_ref, dict):
        return ""
    source = graph_ref.get("source") or graph_ref.get("source_name") or ""
    relation = graph_ref.get("relation") or graph_ref.get("measure") or ""
    target = graph_ref.get("target") or ""
    if source or relation or target:
        return f"{source} --{relation}--> {target}".strip()
    return ""


def evidence_text(item: Dict[str, Any]) -> str:
    return safe_str(item.get("text"))


def item_blob(item: Dict[str, Any]) -> str:
    return lower_blob(
        item.get("title"),
        item.get("claim"),
        item.get("topic"),
        item.get("measure"),
        item.get("category"),
        evidence_text(item),
        graph_edge_label(item),
    )


def get_evidence_id(item: Dict[str, Any]) -> str:
    """
    Return the stable evidence ID for a normalized evidence item.
    """
    return (
        item.get("evidence_id")
        or item.get("id")
        or item.get("source_id")
        or ""
    )


def evidence_is_excluded_by_id(
    item: Dict[str, Any],
    chapter_id: str,
) -> bool:
    """
    Exclude known bad evidence IDs for a specific chapter.
    """
    excluded_ids = EXCLUDED_EVIDENCE_IDS_BY_CHAPTER.get(chapter_id, set())
    return get_evidence_id(item) in excluded_ids

def get_nested_text_for_filtering(item: Dict[str, Any]) -> str:
    """
    Build a single lowercase text string from all fields that may contain
    evidence-relevant text.

    This is important for graph evidence because the bad text may appear in:
      - item["text"]
      - item["raw_excerpt"]
      - item["graph_ref"]["relationship_properties"]["evidence"]

    For vector evidence, it is usually in:
      - item["text"]
      - item["raw_excerpt"]
      - item["source_name"]
    """

    parts: List[str] = []

    # Main normalized text fields
    for key in ("text", "raw_excerpt", "source_name", "source_type"):
        value = item.get(key)
        if isinstance(value, str):
            parts.append(value)

    # Graph-specific evidence fields
    graph_ref = item.get("graph_ref")
    if isinstance(graph_ref, dict):
        for key in ("source", "target", "relation", "source_type", "target_type"):
            value = graph_ref.get(key)
            if isinstance(value, str):
                parts.append(value)

        rel_props = graph_ref.get("relationship_properties")
        if isinstance(rel_props, dict):
            for key in ("evidence", "doc_id", "chunk_id"):
                value = rel_props.get(key)
                if isinstance(value, str):
                    parts.append(value)

    # Supporting chunks, if present
    supporting_chunks = item.get("supporting_chunks")
    if isinstance(supporting_chunks, list):
        for chunk in supporting_chunks:
            if isinstance(chunk, dict):
                for key in ("text", "chunk_text", "raw_excerpt"):
                    value = chunk.get(key)
                    if isinstance(value, str):
                        parts.append(value)
            elif isinstance(chunk, str):
                parts.append(chunk)

    return " ".join(parts).lower()

def evidence_matches_excluded_text_pattern(
    item: Dict[str, Any],
    chapter_id: str,
) -> bool:
    """
    Return True if an evidence item should be excluded for this chapter
    because its text matches one of the chapter-specific exclusion patterns.
    """

    patterns = EXCLUDED_TEXT_PATTERNS_BY_CHAPTER.get(chapter_id, [])

    if not patterns:
        return False

    haystack = get_nested_text_for_filtering(item)

    for pattern in patterns:
        pattern_lc = pattern.lower().strip()
        if not pattern_lc:
            continue

        # Simple substring match is usually enough and more robust than regex.
        if pattern_lc in haystack:
            return True

    return False

def filter_excluded_evidence_items(
    evidence_items: List[Dict[str, Any]],
    chapter_id: str,
) -> List[Dict[str, Any]]:
    """
    Remove evidence items that are known to be unsuitable for this chapter.
    """

    kept: List[Dict[str, Any]] = []
    excluded: List[Dict[str, Any]] = []

    for item in evidence_items:
        if evidence_is_excluded_by_id(item, chapter_id):
            excluded.append(item)
            continue

        if evidence_matches_excluded_text_pattern(item, chapter_id):
            excluded.append(item)
            continue

        kept.append(item)

    print(
        f"[plan_section] excluded {len(excluded)} evidence items "
        f"for chapter={chapter_id}"
    )

    for item in excluded:
        eid = get_evidence_id(item) or "<unknown>"
        source_name = item.get("source_name") or item.get("source_type") or ""
        preview = get_nested_text_for_filtering(item)[:160]
        print(f"  - excluded {eid}: {source_name} | {preview}")

    return kept



# ---------------------------------------------------------------------
# Scoring and grouping
# ---------------------------------------------------------------------


def quality_penalty(item: Dict[str, Any]) -> float:
    flags = item.get("quality_flags") or []
    text = evidence_text(item).lower()
    penalty = 0.0

    if "empty_text" in flags:
        penalty += 100.0
    if "short_text" in flags:
        penalty += 3.0
    if "possible_ocr_or_source_noise" in flags:
        penalty += 4.0
    if "collection_status:error" in flags:
        penalty += 100.0

    for pattern in NOISY_TEXT_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            penalty += 4.0

    return penalty


def score_item_for_block(item: Dict[str, Any], block: Dict[str, Any]) -> float:
    blob = item_blob(item)
    relation = relation_from_item(item)
    score = 0.0

    # Keyword relevance.
    for keyword in block.get("keywords", []):
        kw = keyword.lower()
        if kw and kw in blob:
            score += 3.0

    # Relation relevance for graph items.
    if relation and relation in block.get("preferred_relations", []):
        score += 2.0

    # Backend-aware preferences.
    backend = item.get("evidence_backend")
    retrieval_mode = item.get("retrieval_mode")
    hybrid_component = item.get("hybrid_component")

    if backend == "neo4j":
        score += 1.0
    if backend == "manifest_source":
        score += 1.0
    if retrieval_mode == "hybrid" and hybrid_component == "graph":
        score += 1.0
    if retrieval_mode == "hybrid" and hybrid_component == "vector":
        score += 0.8

    # Prefer evidence with traceability.
    source_ref = item.get("source_ref") or {}
    if source_ref.get("chunk_id") or source_ref.get("url"):
        score += 1.0
    if item.get("graph_ref"):
        score += 1.0

    # Prefer substantive text.
    text_len = len(evidence_text(item))
    if text_len >= 250:
        score += 1.0
    if text_len >= 700:
        score += 0.5

    score -= quality_penalty(item)
    return score


def best_block_for_item(item: Dict[str, Any], blocks: List[Dict[str, Any]]) -> Tuple[str, float]:
    scored = [(block["block_id"], score_item_for_block(item, block)) for block in blocks]
    scored.sort(key=lambda x: x[1], reverse=True)
    if not scored:
        return "unassigned", 0.0
    return scored[0]


def select_items_for_plan(
    items: List[Dict[str, Any]],
    blocks: List[Dict[str, Any]],
    max_evidence_items: int,
    max_items_per_block: int,
) -> Tuple[List[Dict[str, Any]], Dict[str, List[Dict[str, Any]]]]:
    """Assign evidence items to blocks and select a bounded evidence set."""

    candidates: List[Dict[str, Any]] = []
    for item in items:
        status = item.get("collection_status")
        if status != "ok":
            continue
        if not evidence_text(item):
            continue

        block_id, score = best_block_for_item(item, blocks)
        if score <= 0:
            continue

        enriched = dict(item)
        enriched["planning"] = {
            "assigned_block_id": block_id,
            "planning_score": round(score, 3),
        }
        candidates.append(enriched)

    # Deterministic ordering: high score first, then evidence id.
    candidates.sort(
        key=lambda item: (
            item.get("planning", {}).get("planning_score", 0),
            item.get("evidence_id", ""),
        ),
        reverse=True,
    )

    by_block: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    selected: List[Dict[str, Any]] = []
    selected_ids = set()

    # First pass: respect per-block budget.
    for item in candidates:
        block_id = item["planning"]["assigned_block_id"]
        if len(by_block[block_id]) >= max_items_per_block:
            continue
        if item["evidence_id"] in selected_ids:
            continue
        by_block[block_id].append(item)
        selected.append(item)
        selected_ids.add(item["evidence_id"])
        if len(selected) >= max_evidence_items:
            break

    # Preserve block order.
    ordered_by_block: Dict[str, List[Dict[str, Any]]] = {}
    for block in blocks:
        block_id = block["block_id"]
        ordered = sorted(
            by_block.get(block_id, []),
            key=lambda item: (
                item.get("planning", {}).get("planning_score", 0),
                item.get("evidence_id", ""),
            ),
            reverse=True,
        )
        ordered_by_block[block_id] = ordered

    return selected, ordered_by_block


# ---------------------------------------------------------------------
# Plan construction
# ---------------------------------------------------------------------


def build_block_plan(block: Dict[str, Any], assigned_items: List[Dict[str, Any]]) -> Dict[str, Any]:
    evidence_ids = [item["evidence_id"] for item in assigned_items]

    graph_count = sum(1 for item in assigned_items if item.get("evidence_backend") == "neo4j")
    vector_count = sum(1 for item in assigned_items if item.get("evidence_backend") == "manifest_source")

    key_edges = []
    key_sources = []
    for item in assigned_items:
        edge = graph_edge_label(item)
        if edge:
            key_edges.append({
                "evidence_id": item["evidence_id"],
                "edge": edge,
            })
        source_ref = item.get("source_ref") or {}
        if source_ref.get("source_name") or source_ref.get("url") or source_ref.get("chunk_id"):
            key_sources.append({
                "evidence_id": item["evidence_id"],
                "source_name": source_ref.get("source_name"),
                "url": source_ref.get("url"),
                "chunk_id": source_ref.get("chunk_id"),
            })

    return {
        "block_id": block["block_id"],
        "title": block["title"],
        "description": block.get("description", ""),
        "writing_goal": block.get("description", ""),
        "evidence_ids": evidence_ids,
        "evidence_count": len(evidence_ids),
        "graph_evidence_count": graph_count,
        "vector_evidence_count": vector_count,
        "key_graph_edges": key_edges[:10],
        "key_sources": key_sources[:10],
        "drafting_instructions": [
            "Use only the listed evidence IDs for this block.",
            "Preserve the level of uncertainty present in the evidence.",
            "Do not introduce facts, numbers, dates, institutions, or causal claims not supported by the evidence.",
            "Write in clear institutional language suitable for an Economic Bulletin chapter.",
        ],
    }


def build_plan(
    normalized: Dict[str, Any],
    chapter_id: str,
    max_evidence_items: int,
    max_items_per_block: int,
) -> Dict[str, Any]:
    chapter_id = safe_str(normalized.get("chapter_id") or "unknown_chapter")
    retrieval_mode = safe_str(normalized.get("retrieval_mode") or "unknown")
    blocks = PLAN_BLOCKS_BY_CHAPTER.get(chapter_id)

    if not blocks:
        # Conservative fallback: one generic block.
        blocks = [
            {
                "block_id": "main",
                "title": "Main narrative",
                "description": "Build the section narrative from the available evidence.",
                "keywords": [],
                "preferred_relations": [],
            }
        ]

#    items = normalized.get("items") or []

    items = normalized.get("items", [])

    items = filter_excluded_evidence_items(
        evidence_items=items,
        chapter_id=chapter_id,
    )
    if not isinstance(items, list):
        raise ValueError("Normalized evidence must contain an 'items' list")

    selected_items, by_block = select_items_for_plan(
        items=items,
        blocks=blocks,
        max_evidence_items=max_evidence_items,
        max_items_per_block=max_items_per_block,
    )

    block_plans = [build_block_plan(block, by_block.get(block["block_id"], [])) for block in blocks]

    backend_counts = Counter(item.get("evidence_backend") or "unknown" for item in selected_items)
    component_counts = Counter(item.get("hybrid_component") or item.get("retrieval_mode") or "unknown" for item in selected_items)
    block_counts = Counter(item.get("planning", {}).get("assigned_block_id", "unassigned") for item in selected_items)

    return {
        "chapter_id": chapter_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "quarter": normalized.get("quarter"),
        "target_geography": normalized.get("target_geography"),
        "retrieval_mode": retrieval_mode,
        "source_normalized_evidence": normalized.get("source_artifacts", {}),
        "planning": {
            "script": "plan_section.py",
            "schema_version": "section_plan_v2",
            "max_evidence_items": max_evidence_items,
            "max_items_per_block": max_items_per_block,
            "deterministic": True,
        },
        "summary": {
            "available_evidence_items": len(items),
            "selected_evidence_items": len(selected_items),
            "backend_counts": dict(backend_counts),
            "component_counts": dict(component_counts),
            "block_counts": dict(block_counts),
        },
        "blocks": block_plans,
        "selected_evidence": [
            {
                "evidence_id": item.get("evidence_id"),
                "assigned_block_id": item.get("planning", {}).get("assigned_block_id"),
                "planning_score": item.get("planning", {}).get("planning_score"),
                "retrieval_mode": item.get("retrieval_mode"),
                "evidence_backend": item.get("evidence_backend"),
                "hybrid_component": item.get("hybrid_component"),
                "title": item.get("title"),
                "claim": item.get("claim"),
                "graph_ref": item.get("graph_ref"),
                "source_ref": item.get("source_ref"),
                "quality_flags": item.get("quality_flags"),
                "text_preview": safe_str(item.get("text"))[:500],
            }
            for item in selected_items
        ],
        "writing_constraints": [
            "Use only evidence IDs selected in this plan.",
            "Do not add unsupported facts, numbers, dates, institutions, forecasts, or causal claims.",
            "Preserve uncertainty and qualifications from the evidence.",
            "For hybrid mode, use graph evidence for structure and vector/source evidence for textual grounding.",
            "If evidence is conflicting or weak, state the uncertainty rather than resolving it with outside knowledge.",
        ],
    }


# ---------------------------------------------------------------------
# Markdown report
# ---------------------------------------------------------------------


def build_markdown_report(plan: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append(f"# Section plan — {plan.get('chapter_id')}")
    lines.append("")
    lines.append(f"- Retrieval mode: `{plan.get('retrieval_mode')}`")
    lines.append(f"- Quarter: `{plan.get('quarter')}`")
    lines.append(f"- Target geography: `{plan.get('target_geography')}`")
    lines.append("")

    lines.append("## Summary")
    lines.append("")
    summary = plan.get("summary") or {}
    for key, value in summary.items():
        lines.append(f"- **{key}**: `{value}`")
    lines.append("")

    lines.append("## Planned blocks")
    lines.append("")
    for block in plan.get("blocks", []):
        lines.append(f"### {block.get('title')}")
        lines.append("")
        lines.append(block.get("description") or "")
        lines.append("")
        lines.append(f"- Evidence count: `{block.get('evidence_count')}`")
        lines.append(f"- Graph evidence: `{block.get('graph_evidence_count')}`")
        lines.append(f"- Vector evidence: `{block.get('vector_evidence_count')}`")
        lines.append(f"- Evidence IDs: `{', '.join(block.get('evidence_ids') or [])}`")
        lines.append("")

        if block.get("key_graph_edges"):
            lines.append("Key graph edges:")
            lines.append("")
            for edge in block.get("key_graph_edges")[:8]:
                lines.append(f"- `{edge.get('evidence_id')}`: {edge.get('edge')}")
            lines.append("")

        if block.get("key_sources"):
            lines.append("Key sources:")
            lines.append("")
            for source in block.get("key_sources")[:8]:
                source_label = source.get("source_name") or source.get("chunk_id") or source.get("url")
                lines.append(f"- `{source.get('evidence_id')}`: {source_label}")
            lines.append("")

    lines.append("## Selected evidence preview")
    lines.append("")
    for item in plan.get("selected_evidence", [])[:30]:
        lines.append(
            f"- `{item.get('evidence_id')}` [{item.get('assigned_block_id')}, "
            f"score={item.get('planning_score')}, backend={item.get('evidence_backend')}, "
            f"component={item.get('hybrid_component')}] {item.get('title')}"
        )
    lines.append("")

    lines.append("## Writing constraints")
    lines.append("")
    for constraint in plan.get("writing_constraints", []):
        lines.append(f"- {constraint}")
    lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a deterministic section plan from normalized RAG evidence.")
    parser.add_argument("--evidence", required=True, type=Path, help="Normalized evidence JSON")
    parser.add_argument("--output", required=True, type=Path, help="Output section plan JSON")
    parser.add_argument("--report", type=Path, default=None, help="Optional Markdown report path")
    parser.add_argument(
         "--chapter-id",
         default="cyclical_movement",
         help="Chapter identifier used for chapter-specific planning rules.",
    )
    parser.add_argument(
        "--max-evidence-items",
        type=int,
        default=DEFAULT_MAX_EVIDENCE_ITEMS,
        help=f"Maximum total evidence items selected for drafting. Default: {DEFAULT_MAX_EVIDENCE_ITEMS}",
    )
    parser.add_argument(
        "--max-items-per-block",
        type=int,
        default=DEFAULT_MAX_ITEMS_PER_BLOCK,
        help=f"Maximum evidence items per plan block. Default: {DEFAULT_MAX_ITEMS_PER_BLOCK}",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    normalized = read_json(args.evidence)
    if not isinstance(normalized, dict):
        raise SystemExit(f"Normalized evidence must be a JSON object: {args.evidence}")

    plan = build_plan(
        normalized=normalized,
        chapter_id=args.chapter_id,
        max_evidence_items=args.max_evidence_items,
        max_items_per_block=args.max_items_per_block,
    )
    write_json(args.output, plan)

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(build_markdown_report(plan) + "\n", encoding="utf-8")

    print(f"Wrote section plan to {args.output}")
    if args.report:
        print(f"Wrote report to {args.report}")
    print(json.dumps(plan.get("summary", {}), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

