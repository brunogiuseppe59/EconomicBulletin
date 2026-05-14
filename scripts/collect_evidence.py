#!/usr/bin/env python3
"""
Collect current evidence for a chapter, with explicit retrieval-mode support.

Purpose
-------
This script reads a source manifest, fetches/collects source material, extracts
substantive evidence, and writes a structured JSON artifact.

Retrieval modes
---------------
- vector:
    Current behavior. Uses manifest-based source collection, currently with
    implemented support for generic_html and conservative placeholders for
    other manifest source types.

- graph:
    Placeholder mode for Neo4j/Knowledge Graph evidence collection. It writes a
    stable, explicit placeholder artifact so downstream scripts and benchmark
    folders can be tested before the Neo4j collector is implemented.

- hybrid:
    Placeholder mode for combined Graph RAG + Vector RAG evidence collection.
    It currently runs vector collection and appends an explicit graph-placeholder
    item. Later, this should become: graph retrieval -> graph-derived vector
    queries -> ChromaDB retrieval -> merged evidence.

Design principles
-----------------
- conservative and auditable: preserve source ids, URLs, raw excerpts, and metadata
- retrieval-mode explicit: vector, graph, hybrid
- current vector workflow preserved by default
- standard-library only: keep setup simple and reproducible
"""

from __future__ import annotations

import argparse
import json
import re
import ssl
from dataclasses import dataclass
from datetime import datetime, timezone
from html import unescape
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from collect_from_neo4j import  collect_graph_evidence

# ---------------------------------------------------------------------
# Chapter-local default paths
# ---------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_MANIFEST = BASE_DIR / "config" / "source_manifest.json"
DEFAULT_OUTPUT = BASE_DIR / "data" / "current_evidence.json"

# ---------------------------------------------------------------------
# Supported manifest values and retrieval modes
# ---------------------------------------------------------------------

SUPPORTED_RETRIEVAL_MODES = {
    "vector",
    "graph",
    "hybrid",
}

SUPPORTED_SOURCE_TYPES = {
    "generic_html",
    "json_api",
    "csv",
    "pdf",
}

SUPPORTED_CATEGORIES = {
    "headline_activity",
    "industry",
    "demand",
    "consumption",
    "industrial_production",
    "production_and_sectors",
    "confidence",
    "external_context",
    "forecast_context",
}


# ---------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------

@dataclass
class SourceSpec:
    """
    In-memory representation of one source-manifest row.

    This mirrors the shape already used in the price-section pipeline, so
    chapter-specific collectors remain compatible with the same general pattern.
    """
    source_id: str
    source_name: str
    source_type: str
    url: str
    topic: str
    geography: str
    measure: str
    category: Optional[str] = None
    reliability: str = "high"
    claim: Optional[str] = None
    parser_hints: Optional[Dict[str, Any]] = None
    notes: Optional[List[str]] = None


# ---------------------------------------------------------------------
# Manifest parsing
# ---------------------------------------------------------------------

def parse_manifest_item(row: Dict[str, Any]) -> SourceSpec:
    """
    Validate and parse one manifest item.

    The required fields are kept identical to the working price prototype so
    chapter-specific collectors remain compatible with the same general pattern.
    """
    required = ["source_id", "source_name", "source_type", "url", "topic", "geography", "measure"]
    missing = [k for k in required if k not in row]
    if missing:
        raise ValueError(f"Manifest item missing required fields {missing}: {row}")

    if row["source_type"] not in SUPPORTED_SOURCE_TYPES:
        raise ValueError(f"Unsupported source_type '{row['source_type']}' in item {row['source_id']}")

    category = row.get("category")
    if category is not None and category not in SUPPORTED_CATEGORIES:
        raise ValueError(f"Unsupported category '{category}' in item {row['source_id']}")

    return SourceSpec(
        source_id=row["source_id"],
        source_name=row["source_name"],
        source_type=row["source_type"],
        url=row["url"],
        topic=row["topic"],
        geography=row["geography"],
        measure=row["measure"],
        category=row.get("category"),
        reliability=row.get("reliability", "high"),
        claim=row.get("claim"),
        parser_hints=row.get("parser_hints", {}) or {},
        notes=row.get("notes"),
    )


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------
# Fetching helpers
# ---------------------------------------------------------------------

def fetch_url(url: str, timeout: int = 30) -> Tuple[bytes, Optional[str]]:
    """
    Fetch raw bytes and content type for a URL.

    Notes:
    - We use a browser-like User-Agent because some institutional sites respond
      differently to non-browser clients.
    - SSL verification is left enabled through the default context.
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.8,it;q=0.7",
    }
    req = Request(url, headers=headers, method="GET")
    context = ssl.create_default_context()

    with urlopen(req, timeout=timeout, context=context) as response:
        raw = response.read()
        content_type = response.headers.get("Content-Type")
        return raw, content_type


def decode_bytes(raw: bytes) -> str:
    """
    Decode bytes into text using a conservative fallback sequence.
    """
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


# ---------------------------------------------------------------------
# HTML cleaning and passage extraction
# ---------------------------------------------------------------------

def strip_html_tags(html: str) -> str:
    """
    Convert HTML into plain text.

    This is intentionally lightweight and standard-library only. The goal is not
    perfect HTML parsing; it is to get clean enough text for passage scoring.
    """
    text = html

    # Remove script/style/noscript blocks first: they add noise and no content.
    text = re.sub(r"(?is)<script\b.*?>.*?</script>", " ", text)
    text = re.sub(r"(?is)<style\b.*?>.*?</style>", " ", text)
    text = re.sub(r"(?is)<noscript\b.*?>.*?</noscript>", " ", text)

    # Preserve paragraph-like boundaries before removing all remaining tags.
    text = re.sub(r"(?i)</p\s*>", "\n\n", text)
    text = re.sub(r"(?i)<br\s*/?>", "\n", text)
    text = re.sub(r"(?i)</div\s*>", "\n", text)
    text = re.sub(r"(?i)</li\s*>", "\n", text)
    text = re.sub(r"(?i)</h[1-6]\s*>", "\n\n", text)

    # Remove remaining tags.
    text = re.sub(r"(?s)<[^>]+>", " ", text)

    # Decode HTML entities.
    text = unescape(text)

    return text


def collapse_whitespace(text: str) -> str:
    """
    Normalize spacing while preserving paragraph breaks.
    """
    text = text.replace("\xa0", " ")
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_text_into_paragraphs(text: str) -> List[str]:
    """
    Split cleaned text into paragraph-like blocks.

    Fallback logic is included because some HTML pages collapse into long text
    streams after tag stripping.
    """
    text = collapse_whitespace(text)

    parts = [p.strip() for p in re.split(r"\n\s*\n+", text) if p.strip()]
    paragraphs = [p for p in parts if len(p) >= 60]

    if paragraphs:
        return paragraphs

    # Fallback: rebuild pseudo-paragraphs from sentence boundaries.
    chunks = re.split(r"(?<=[\.\!\?])\s+(?=[A-ZÀ-ÖØ-Þ])", text)
    merged: List[str] = []
    buf: List[str] = []
    cur_len = 0

    for chunk in chunks:
        c = chunk.strip()
        if not c:
            continue
        buf.append(c)
        cur_len += len(c) + 1
        if cur_len >= 220:
            merged.append(" ".join(buf).strip())
            buf = []
            cur_len = 0

    if buf:
        merged.append(" ".join(buf).strip())

    return [p for p in merged if len(p) >= 80]


def truncate_at_boundary(text: str, max_chars: int) -> str:
    """
    Truncate text conservatively at a natural boundary when possible.
    """
    text = collapse_whitespace(text)
    if len(text) <= max_chars:
        return text

    cut = text[:max_chars]
    last_stop = max(cut.rfind(". "), cut.rfind("; "), cut.rfind(": "), cut.rfind("! "), cut.rfind("? "))
    if last_stop >= int(max_chars * 0.6):
        return cut[: last_stop + 1].strip()

    return cut.strip()


def extract_best_passage(text: str, parser_hints: Optional[Dict[str, Any]], max_chars: int = 1200) -> str:
    """
    Extract the most relevant passage from noisy institutional text.

    Strategy:
    - optionally trim before/after markers from parser_hints
    - split into paragraph-like units
    - score paragraphs by:
      - focus keyword matches
      - cyclical-activity vocabulary
      - presence of numbers
      - change-language (increase/decrease/growth/fall)
      - penalties for obvious boilerplate
    - optionally keep a strong neighboring paragraph for continuity
    """
    parser_hints = parser_hints or {}

    focus_keywords = [str(x).strip() for x in parser_hints.get("focus_keywords", []) if str(x).strip()]
    prefer_after_markers = [str(x).strip() for x in parser_hints.get("prefer_after_markers", []) if str(x).strip()]
    drop_before_markers = [str(x).strip() for x in parser_hints.get("drop_before_markers", []) if str(x).strip()]

    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    lower_cleaned = cleaned.lower()

    # Drop very early page chrome if a strong "start after here" marker exists.
    for marker in drop_before_markers:
        idx = lower_cleaned.find(marker.lower())
        if idx != -1:
            cleaned = cleaned[idx + len(marker):]
            lower_cleaned = cleaned.lower()
            break

    # Prefer content after a known substantive marker if present.
    for marker in prefer_after_markers:
        idx = lower_cleaned.find(marker.lower())
        if idx != -1:
            cleaned = cleaned[idx:]
            lower_cleaned = cleaned.lower()
            break

    paragraphs = split_text_into_paragraphs(cleaned)
    if not paragraphs:
        return truncate_at_boundary(cleaned, max_chars=max_chars)

    boilerplate_patterns = [
        r"\bcondividi\b",
        r"\bcontatti\b",
        r"\blink utili\b",
        r"\bshare\b",
        r"\bmetadata\b",
        r"\bprivacy\b",
        r"\bcookie\b",
        r"\bcopyright\b",
        r"\bseguici su\b",
        r"\btorna su\b",
    ]

    cyclical_terms = [
        "pil",
        "gdp",
        "crescita",
        "growth",
        "attività",
        "activity",
        "domanda",
        "demand",
        "consumi",
        "consumption",
        "investimenti",
        "investment",
        "produzione industriale",
        "industrial production",
        "fiducia",
        "confidence",
        "sentiment",
        "servizi",
        "services",
        "industria",
        "industry",
    ]

    change_terms = [
        "aumenta", "aumentano", "sale", "salgono",
        "diminuisce", "diminuiscono", "scende", "scendono",
        "cresce", "crescono", "growth", "decline", "falls", "improves",
        "recovery", "slows", "weakened", "strengthened",
    ]

    def score_paragraph(p: str, idx: int) -> float:
        pl = p.lower()
        score = 0.0

        # Prefer content-sized paragraphs.
        if 220 <= len(p) <= 1400:
            score += 2.0
        elif 120 <= len(p) < 220:
            score += 1.0

        # Reward explicit focus-keyword matches from the manifest.
        for kw in focus_keywords:
            kwl = kw.lower()
            if kwl in pl:
                score += 4.0
                score += min(pl.count(kwl), 3) * 1.5

        # Reward general cyclical vocabulary even when parser_hints are imperfect.
        for term in cyclical_terms:
            if term in pl:
                score += 1.2

        # Reward numeric content and movement language.
        if re.search(r"\b\d{1,2}[,\.\d]*\b", pl):
            score += 1.0
        if any(term in pl for term in change_terms):
            score += 1.5

        # Penalize obvious page boilerplate.
        for pat in boilerplate_patterns:
            if re.search(pat, pl):
                score -= 4.0

        # Small preference for earlier good paragraphs after trimming.
        score += max(0.0, 1.2 - idx * 0.12)

        return score

    ranked: List[Tuple[float, int, str]] = [(score_paragraph(p, i), i, p) for i, p in enumerate(paragraphs)]
    ranked.sort(key=lambda x: x[0], reverse=True)

    best_score, best_idx, best_para = ranked[0]

    selected = [best_para]
    total_len = len(best_para)

    # Include a strong neighboring paragraph when it materially improves continuity.
    for neighbor_idx in (best_idx - 1, best_idx + 1):
        if 0 <= neighbor_idx < len(paragraphs):
            candidate = paragraphs[neighbor_idx]
            candidate_score = score_paragraph(candidate, neighbor_idx)
            if candidate_score >= best_score * 0.45 and total_len + 2 + len(candidate) <= max_chars:
                if neighbor_idx < best_idx:
                    selected.insert(0, candidate)
                else:
                    selected.append(candidate)
                total_len += 2 + len(candidate)

    excerpt = "\n\n".join(selected).strip()
    excerpt = re.sub(r"^(Condividi:\s*)+", "", excerpt, flags=re.IGNORECASE).strip()

    return truncate_at_boundary(excerpt, max_chars=max_chars)


# ---------------------------------------------------------------------
# Source-type specific vector collectors
# ---------------------------------------------------------------------

def collect_from_generic_html(spec: SourceSpec, lang: str) -> Dict[str, Any]:
    """
    Collect evidence from a generic institutional HTML page.

    This is the key path for this first chapter prototype. We deliberately avoid
    taking the first chunk of the page because official sites often begin with
    title blocks, breadcrumbs, contact details, or sharing widgets.
    """
    raw, content_type = fetch_url(spec.url)
    html = decode_bytes(raw)
    text = strip_html_tags(html)

    parser_hints = spec.parser_hints or {}
    excerpt = extract_best_passage(
        text=text,
        parser_hints=parser_hints,
        max_chars=1200,
    )

    return {
        "claim": spec.claim or "",
        "raw_excerpt": excerpt,
        "content_type": content_type or "text/html",
        "extra_metadata": {
            "lang": lang,
            "parser": "generic_html",
            "used_parser_hints": bool(parser_hints),
        },
    }


def collect_placeholder_not_implemented(spec: SourceSpec, lang: str, retrieval_mode: str = "vector") -> Dict[str, Any]:
    """
    Conservative placeholder for source types or backends not yet implemented.

    We keep the output schema stable and explicit rather than silently skipping
    the source. That makes troubleshooting easier and keeps missing handlers
    visible in downstream artifacts.
    """
    return {
        "claim": spec.claim or "",
        "raw_excerpt": "",
        "content_type": spec.source_type,
        "extra_metadata": {
            "lang": lang,
            "parser": "not_implemented",
            "retrieval_mode": retrieval_mode,
            "notes": [f"Collector for source_type '{spec.source_type}' not yet implemented in retrieval_mode '{retrieval_mode}'."],
        },
    }


# ---------------------------------------------------------------------
# Vector collection dispatch
# ---------------------------------------------------------------------

def wrap_collected_source(
    spec: SourceSpec,
    collected: Dict[str, Any],
    lang: str,
    retrieval_mode: str,
    collection_status: str = "ok",
) -> Dict[str, Any]:
    extra_metadata = collected.get("extra_metadata", {}) or {}
    extra_metadata["retrieval_mode"] = retrieval_mode

    return {
        "source_id": spec.source_id,
        "source_name": spec.source_name,
        "source_type": spec.source_type,
        "retrieval_mode": retrieval_mode,
        "evidence_backend": "manifest_source",
        "url": spec.url,
        "topic": spec.topic,
        "geography": spec.geography,
        "measure": spec.measure,
        "category": spec.category,
        "reliability": spec.reliability,
        "claim": collected.get("claim", spec.claim or ""),
        "raw_excerpt": collected.get("raw_excerpt", ""),
        "content_type": collected.get("content_type"),
        "extra_metadata": extra_metadata,
        "notes": spec.notes or [],
        "collection_status": collection_status,
    }


def collect_one_vector_source(spec: SourceSpec, lang: str = "en") -> Dict[str, Any]:
    """
    Dispatch vector/source-manifest collection based on source_type and wrap
    failures in structured output.

    This preserves the previous collect_one_source behavior, with explicit
    retrieval_mode metadata added.
    """
    retrieval_mode = "vector"
    try:
        if spec.source_type == "generic_html":
            collected = collect_from_generic_html(spec, lang=lang)
        else:
            collected = collect_placeholder_not_implemented(spec, lang=lang, retrieval_mode=retrieval_mode)

        return wrap_collected_source(
            spec=spec,
            collected=collected,
            lang=lang,
            retrieval_mode=retrieval_mode,
            collection_status="ok",
        )

    except HTTPError as e:
        return build_error_item(spec, lang=lang, retrieval_mode=retrieval_mode, error=e, http_status=e.code)

    except URLError as e:
        return build_error_item(spec, lang=lang, retrieval_mode=retrieval_mode, error=e)

    except Exception as e:
        return build_error_item(spec, lang=lang, retrieval_mode=retrieval_mode, error=e)


def build_error_item(
    spec: SourceSpec,
    lang: str,
    retrieval_mode: str,
    error: Exception,
    http_status: Optional[int] = None,
) -> Dict[str, Any]:
    extra_metadata: Dict[str, Any] = {
        "lang": lang,
        "parser": "error",
        "retrieval_mode": retrieval_mode,
        "error_type": type(error).__name__,
        "error": str(error),
    }
    if http_status is not None:
        extra_metadata["http_status"] = http_status

    return {
        "source_id": spec.source_id,
        "source_name": spec.source_name,
        "source_type": spec.source_type,
        "retrieval_mode": retrieval_mode,
        "evidence_backend": "manifest_source",
        "url": spec.url,
        "topic": spec.topic,
        "geography": spec.geography,
        "measure": spec.measure,
        "category": spec.category,
        "reliability": spec.reliability,
        "claim": spec.claim or "",
        "raw_excerpt": "",
        "content_type": None,
        "extra_metadata": extra_metadata,
        "notes": spec.notes or [],
        "collection_status": "error",
    }


# ---------------------------------------------------------------------
# Graph and hybrid placeholders
# ---------------------------------------------------------------------

def collect_graph_placeholder(
    quarter: str,
    target_geography: str,
    lang: str,
) -> List[Dict[str, Any]]:
    """
    Placeholder for graph-only evidence collection.

    Later this should query Neo4j and emit graph-edge / graph-path evidence.
    Keeping this as a structured placeholder lets you test CLI wiring,
    benchmark folder layout, and downstream compatibility immediately.
    """
    return [
        {
            "source_id": "graph_placeholder_001",
            "source_name": "Knowledge Graph placeholder",
            "source_type": "neo4j_graph",
            "retrieval_mode": "graph",
            "evidence_backend": "neo4j",
            "url": "",
            "topic": "graph_retrieval",
            "geography": target_geography,
            "measure": "graph_edges_nodes_paths",
            "category": "external_context",
            "reliability": "internal_diagnostic",
            "claim": "Graph retrieval branch has not yet been implemented.",
            "raw_excerpt": "",
            "content_type": "application/vnd.neo4j.query-result",
            "extra_metadata": {
                "lang": lang,
                "retrieval_mode": "graph",
                "parser": "graph_placeholder",
                "quarter": quarter,
                "implementation_status": "not_implemented",
                "expected_future_behavior": (
                    "Query Neo4j for chapter-relevant themes, hubs, nodes, edges, paths, "
                    "and evidence snippets."
                ),
            },
            "notes": [
                "Placeholder item. Replace collect_graph_placeholder() with a Neo4j-backed collector."
            ],
            "collection_status": "not_implemented",
        }
    ]


def collect_hybrid_placeholder(
    vector_items: List[Dict[str, Any]],
    quarter: str,
    target_geography: str,
    lang: str,
) -> List[Dict[str, Any]]:
    """
    Placeholder for hybrid evidence collection.

    Current conservative behavior:
    - keep vector evidence from the current manifest-based collector
    - append an explicit graph-placeholder item

    Future behavior:
    - graph retrieval identifies themes/hubs/edges
    - graph entities and relations generate vector queries
    - ChromaDB retrieves supporting chunks
    - graph and vector records are merged and deduplicated
    """
    hybrid_items: List[Dict[str, Any]] = []

    for item in vector_items:
        copied = dict(item)
        copied["retrieval_mode"] = "hybrid"
        copied["evidence_backend"] = "manifest_source_as_hybrid_vector_component"
        copied_extra = dict(copied.get("extra_metadata", {}) or {})
        copied_extra["retrieval_mode"] = "hybrid"
        copied_extra["hybrid_component"] = "vector"
        copied["extra_metadata"] = copied_extra
        hybrid_items.append(copied)

    graph_placeholder = collect_graph_placeholder(
        quarter=quarter,
        target_geography=target_geography,
        lang=lang,
    )[0]
    graph_placeholder["retrieval_mode"] = "hybrid"
    graph_placeholder["evidence_backend"] = "neo4j_as_hybrid_graph_component"
    graph_placeholder["extra_metadata"]["retrieval_mode"] = "hybrid"
    graph_placeholder["extra_metadata"]["hybrid_component"] = "graph"
    hybrid_items.append(graph_placeholder)

    return hybrid_items


# ---------------------------------------------------------------------
# Retrieval-mode dispatcher
# ---------------------------------------------------------------------


def collect_evidence_by_mode(
    specs: List[SourceSpec],
    retrieval_mode: str,
    quarter: str,
    target_geography: str,
    lang: str,
    chapter_id: str,
    graph_themes: List[str],
    graph_keywords: List[str],
    graph_relation_types: List[str],
    graph_limit: int,
    neo4j_uri: str,
    neo4j_user: str,
    neo4j_password: str,
    neo4j_database: str,
) -> List[Dict[str, Any]]:
    """
    Collect evidence according to the selected retrieval mode.

    Modes
    -----
    vector:
        Preserve the current behavior. Evidence is collected from the source
        manifest using the existing source-specific collectors.

    graph:
        Collect evidence only from Neo4j by querying the existing KG. This is
        useful for testing pure Graph RAG.

    hybrid:
        Collect both Neo4j graph evidence and manifest/vector evidence. The
        first implementation is intentionally simple: graph evidence is placed
        first, then vector/source evidence is appended. This gives the planner
        a graph-structured view before the more textual evidence.

    Important
    ---------
    This function does not mutate Neo4j or rebuild the KG. It only orchestrates
    evidence collection for downstream planning, drafting, and verification.
    """

    if retrieval_mode == "vector":
        # Current behavior: collect evidence from the manifest/source layer only.
        return [collect_one_vector_source(spec, lang=lang) for spec in specs]

    if retrieval_mode == "graph":
        # Pure graph mode: use only Neo4j evidence.
        return collect_graph_evidence(
            chapter_id=chapter_id,
            quarter=quarter,
            target_geography=target_geography,
            themes=retrieval_profile["themes"],
            neo4j_uri=neo4j_uri,
            neo4j_user=neo4j_user,
            neo4j_password=neo4j_password,
            neo4j_database=neo4j_database,
            limit=graph_limit,
            lang=lang,
            keywords=retrieval_profile["keywords"],
            relation_types=retrieval_profile["relation_types"],
        )
        return collect_graph_evidence(
              chapter_id=chapter_id,
              quarter=quarter,
              target_geography=target_geography,
              themes=retrieval_profile["themes"],
              neo4j_uri=neo4j_uri,
              neo4j_user=neo4j_user,
              neo4j_password=neo4j_password,
              neo4j_database=neo4j_database,
              limit=graph_limit,
              lang=lang,
              keywords=retrieval_profile["keywords"],
              relation_types=retrieval_profile["relation_types"],
        )

    if retrieval_mode == "hybrid":
        # Hybrid v1:
        # 1. Retrieve graph evidence from Neo4j.
        # 2. Retrieve vector/source evidence from the manifest.
        # 3. Concatenate the two lists.
        #
        # We place graph evidence first because it should guide the narrative
        # structure, while vector/source evidence provides textual grounding.
        #
        # Later improvement:
        # Use graph entities/relations to generate targeted ChromaDB queries,
        # then merge and deduplicate graph-supported chunks.
        graph_items = collect_graph_evidence(
            chapter_id=chapter_id,
            quarter=quarter,
            target_geography=target_geography,
            themes=graph_themes,
            neo4j_uri=neo4j_uri,
            neo4j_user=neo4j_user,
            neo4j_password=neo4j_password,
            neo4j_database=neo4j_database,
            limit=graph_limit,
            lang=lang,
            keywords=graph_keywords,
            relation_types=graph_relation_types,
        )

        vector_items = [collect_one_vector_source(spec, lang=lang) for spec in specs]

        # Mark vector items as hybrid components while preserving their content.
        # This makes downstream audits able to distinguish graph and vector
        # components inside the same hybrid evidence file.
        hybrid_vector_items: List[Dict[str, Any]] = []
        for item in vector_items:
            copied = dict(item)
            copied["retrieval_mode"] = "hybrid"
            copied["evidence_backend"] = copied.get("evidence_backend", "manifest_source")
            copied["hybrid_component"] = "vector"

            extra_metadata = dict(copied.get("extra_metadata", {}) or {})
            extra_metadata["retrieval_mode"] = "hybrid"
            extra_metadata["hybrid_component"] = "vector"
            copied["extra_metadata"] = extra_metadata

            hybrid_vector_items.append(copied)

        # Mark graph items as hybrid components as well.
        hybrid_graph_items: List[Dict[str, Any]] = []
        for item in graph_items:
            copied = dict(item)
            copied["retrieval_mode"] = "hybrid"
            copied["hybrid_component"] = "graph"

            extra_metadata = dict(copied.get("extra_metadata", {}) or {})
            extra_metadata["retrieval_mode"] = "hybrid"
            extra_metadata["hybrid_component"] = "graph"
            copied["extra_metadata"] = extra_metadata

            hybrid_graph_items.append(copied)

        return hybrid_graph_items + hybrid_vector_items

    raise ValueError(f"Unsupported retrieval_mode: {retrieval_mode}")

# ---------------------------------------------------------------------
# Output assembly
# ---------------------------------------------------------------------

def build_output(
    manifest_path: Path,
    output_path: Path,
    quarter: str,
    target_geography: str,
    retrieval_mode: str,
    chapter_id: str,
    items: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Assemble the collector output artifact.

    The structure is intentionally close to the previous collector output:
    chapter metadata plus a flat list of evidence items carrying source ids,
    excerpts, and fetch metadata.
    """
    ok_count = sum(1 for item in items if item.get("collection_status") == "ok")
    error_count = sum(1 for item in items if item.get("collection_status") == "error")
    empty_count = sum(1 for item in items if item.get("collection_status") == "empty")
    not_implemented_count = sum(1 for item in items if item.get("collection_status") == "not_implemented")

    backend_counts: Dict[str, int] = {}
    component_counts: Dict[str, int] = {}

    for item in items:
        backend = item.get("evidence_backend") or "unknown"
        backend_counts[backend] = backend_counts.get(backend, 0) + 1

        component = item.get("hybrid_component") or item.get("retrieval_mode") or "unknown"
        component_counts[component] = component_counts.get(component, 0) + 1

    return {
        "chapter_id": chapter_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "quarter": quarter,
        "target_geography": target_geography,
        "retrieval_mode": retrieval_mode,
        "source_artifacts": {
            "manifest": str(manifest_path),
            "output": str(output_path),
        },
        "summary": {
            "source_count": len(items),
            "ok_count": ok_count,
            "error_count": error_count,
            "empty_count": empty_count,
            "not_implemented_count": not_implemented_count,
            "backend_counts": backend_counts,
            "component_counts": component_counts,
        },
        "items": items,
    }


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Collect current evidence for a chapter.")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
        help=f"Path to source manifest (default: {DEFAULT_MANIFEST})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Path to output evidence JSON (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--quarter",
        required=True,
        help="Quarter label for this collection run, e.g. 2026Q2",
    )
    parser.add_argument(
        "--target-geography",
        required=True,
        help="Primary geography of the chapter, e.g. Italy",
    )
    parser.add_argument(
        "--lang",
        default="en",
        help="Language label stored in output metadata (default: en)",
    )
    parser.add_argument(
        "--retrieval-mode",
        choices=sorted(SUPPORTED_RETRIEVAL_MODES),
        default="vector",
        help="Evidence retrieval mode: vector, graph, or hybrid. Default: vector.",
    )

    parser.add_argument(
        "--chapter-id",
        default="cyclical_movement",
            help=(
            "Stable chapter identifier used by graph retrieval policy, "
            "for example: cyclical_movement or price_developments. "
            "Default: cyclical_movement."),
    )
    parser.add_argument(
        "--graph-theme",
        action="append",
        default=[],
        help=(
               "Optional graph theme hint. Can be repeated. "
               "The current Neo4j collector is primarily keyword/entity-based, "
               "but this argument is kept for compatibility with future theme-aware retrieval."
        ),
    )
    parser.add_argument(
        "--graph-keyword",
        action="append",
        default=[],
        help=(
            "Optional keyword/entity filter for Neo4j graph retrieval. "
            "Can be repeated. If omitted, collect_from_neo4j.py uses chapter-specific defaults."
        ),
    )
    parser.add_argument(
        "--graph-relation-type",
        action="append",
        default=[],
        help=(
            "Optional Neo4j relationship type to include, e.g. AFFECTS or INDICATES. "
            "Can be repeated. If omitted, collect_from_neo4j.py uses chapter-specific defaults."
        ),
    )
    parser.add_argument(
        "--graph-limit",
        type=int,
        default=40,
        help="Maximum number of Neo4j graph evidence items to retrieve",
    )
    parser.add_argument(
        "--neo4j-uri",
        default="bolt://localhost:7687",
        help="Neo4j URI",
    )
    parser.add_argument(
        "--neo4j-user",
        default="neo4j",
        help="Neo4j user",
    )
    parser.add_argument(
        "--neo4j-password",
        default="",
        help="Neo4j password",
    )
    parser.add_argument(
        "--neo4j-database",
        default="neo4j",
        help="Neo4j database",
    )
    parser.add_argument("--retrieval-config", default=None)
    parser.add_argument("--write-retrieval-profile", default=None)

    args = parser.parse_args()

    manifest_rows = read_json(args.manifest)
    if not isinstance(manifest_rows, list):
        raise ValueError(f"Manifest must be a JSON list: {args.manifest}")

    specs = [parse_manifest_item(row) for row in manifest_rows]

    retrieval_config = load_retrieval_config(args.retrieval_config)

    retrieval_profile = build_retrieval_profile(
        chapter_id=args.chapter_id,
        specs=specs,
        retrieval_config=retrieval_config,
        cli_graph_themes=args.graph_theme,
        cli_graph_keywords=args.graph_keyword,
        cli_graph_relation_types=args.graph_relation_type,
        target_geography=args.target_geography,
        quarter=args.quarter,
        lang=args.lang,
    )

    if args.write_retrieval_profile:
        Path(args.write_retrieval_profile).write_text(
            json.dumps(retrieval_profile, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    items = collect_evidence_by_mode(
        specs=specs,
        retrieval_mode=args.retrieval_mode,
        quarter=args.quarter,
        target_geography=args.target_geography,
        lang=args.lang,
        chapter_id=args.chapter_id,
        graph_themes=retrieval_profile["themes"],
        graph_keywords=retrieval_profile["keywords"],
        graph_relation_types=retrieval_profile["relation_types"],
        graph_limit=args.graph_limit,
        neo4j_uri=args.neo4j_uri,
        neo4j_user=args.neo4j_user,
        neo4j_password=args.neo4j_password,
        neo4j_database=args.neo4j_database,
    )
    items = collect_evidence_by_mode(
        specs=specs,
        retrieval_mode=args.retrieval_mode,
        quarter=args.quarter,
        target_geography=args.target_geography,
        lang=args.lang,
        chapter_id=args.chapter_id,
        graph_themes=args.graph_theme,
        graph_keywords=args.graph_keyword,
        graph_relation_types=args.graph_relation_type,
        graph_limit=args.graph_limit,
        neo4j_uri=args.neo4j_uri,
        neo4j_user=args.neo4j_user,
        neo4j_password=args.neo4j_password,
        neo4j_database=args.neo4j_database,
    )

    payload = build_output(
        manifest_path=args.manifest,
        output_path=args.output,
        quarter=args.quarter,
        target_geography=args.target_geography,
        retrieval_mode=args.retrieval_mode,
        chapter_id=args.chapter_id,
        items=items,
    )
    write_json(args.output, payload)

    print(f"Wrote evidence to {args.output}")
    print(f"Retrieval mode: {args.retrieval_mode}")
    print(f"Manifest items processed: {len(specs)}")
    print(f"Evidence items written: {len(items)}")
    print(f"Successful collections: {payload['summary']['ok_count']}")
    print(f"Errored collections: {payload['summary']['error_count']}")
    print(f"Not implemented collections: {payload['summary']['not_implemented_count']}")
    print(f"Backend counts: {payload['summary']['backend_counts']}")


if __name__ == "__main__":
    main()

