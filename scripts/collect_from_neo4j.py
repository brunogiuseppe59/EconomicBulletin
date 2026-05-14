#!/usr/bin/env python3
"""
Collect graph evidence from Neo4j for Economic Bulletin chapter generation.

This module is designed to be imported by collect_evidence.py, but it can also
be run directly for testing.

Expected use inside collect_evidence.py:

    from collect_from_neo4j import collect_graph_evidence

    graph_items = collect_graph_evidence(
        chapter_id=args.chapter_id,
        quarter=args.quarter,
        target_geography=args.target_geography,
        themes=args.graph_theme,
        neo4j_uri=args.neo4j_uri,
        neo4j_user=args.neo4j_user,
        neo4j_password=args.neo4j_password,
        neo4j_database=args.neo4j_database,
        limit=args.graph_limit,
        lang=args.lang,
    )

Direct test:

python scripts/collect_from_neo4j.py \
  --chapter-id cyclical_movement   \
  --target-geography Italy \
  --quarter 2026Q2 \
  --theme cyclical_movement          \
  --theme monetary_policy_and_credit \
  --limit 40 \
  --output /tmp/graph_evidence.json

Configuration can be provided through CLI args or environment variables:

  NEO4J_URI
  NEO4J_USER
  NEO4J_PASSWORD
  NEO4J_DATABASE

The collector is intentionally conservative and auditable. It returns graph
edges as evidence items with the same broad shape used by the existing evidence
collector.
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


try:
    from neo4j import GraphDatabase
except ImportError:  # pragma: no cover - handled at runtime
    GraphDatabase = None  # type: ignore


DEFAULT_NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
DEFAULT_NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
DEFAULT_NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "pwd1279!")
DEFAULT_NEO4J_DATABASE = os.environ.get("NEO4J_DATABASE", "neo4j")


KEYWORDS_BY_CHAPTER = {
    "cyclical_movement": [
        "GDP",
        "PIL",
        "growth",
        "crescita",
        "economic activity",
        "attività economica",
        "business cycle",
        "ciclo economico",
        "cyclical",
        "congiunturale",
        "consumption",
        "consumi",
        "investment",
        "investimenti",
        "industrial production",
        "produzione industriale",
        "demand",
        "domanda",
        "exports",
        "esportazioni",
        "imports",
        "importazioni",
        "confidence",
        "fiducia",
        "sentiment",
        "services",
        "servizi",
        "industry",
        "industria",
        "Ita-coin",
        "€-coin",
        "Euro Area Business Cycle Indicator",
        "Italian Coincidence Indicator",
    ],
}


THEME_BY_CHAPTER = {
    "price_developments": [
        "prices_and_inflation",
        "monetary_policy_and_credit",
    ],
    "cyclical_movement": [
        "growth_and_activity",
        "external_sector_and_trade",
        "european_policy_and_pnrr",
    ],
    "public_finance": [
        "public_finance",
        "european_policy_and_pnrr",
    ],
}


KEYWORDS_BY_CHAPTER = {
    "cyclical_movement": [
        "GDP",
        "PIL",
        "growth",
        "crescita",
        "activity",
        "attività",
        "economic activity",
        "domanda",
        "demand",
        "consumi",
        "consumption",
        "investimenti",
        "investment",
        "industrial production",
        "produzione industriale",
        "confidence",
        "fiducia",
        "services",
        "servizi",
        "industry",
        "industria",
        "exports",
        "imports",
        "Italy",
        "Italia",
        "euro area",
        "area dell'euro",
    ],
    "price_developments": [
        "inflation",
        "inflazione",
        "prices",
        "prezzi",
        "consumer prices",
        "prezzi al consumo",
        "energy",
        "energia",
        "food",
        "alimentari",
        "services",
        "servizi",
        "core inflation",
        "inflazione di fondo",
        "HICP",
        "IPCA",
        "Italy",
        "Italia",
        "euro area",
        "area dell'euro",
    ],
}

ALLOWED_ENTITY_TYPES_BY_CHAPTER = {
    "cyclical_movement": [
        "Indicator",
        "EconomicConcept",
        "Policy",
        "Programme",
        "Country",
        "Region",
        "Institution",
        "Sector",
    ],
    "price_developments": [
        "Indicator",
        "EconomicConcept",
        "Country",
        "Region",
        "Institution",
        "Commodity",
        "Sector",
    ],
}

EXCLUDED_ENTITY_TYPES = [
    "Company",
    "Person",
    "Publication",
]

EXCLUDED_ENTITY_TYPES_BY_CHAPTER = {
    "cyclical_movement": [
        "Company",
        "Person",
        "Publication",
    ],
    "price_developments": [
        "Company",
        "Person",
        "Publication",
    ],
}

EXCLUDED_NAME_PATTERNS = [
    "Advanced Micro Devices",
    "Alphabet Inc",
    "Amazon.com",
    "Apple Inc",
    "BCE1aesettimanaLSEG",
    "LSEG",
    "Fonte:",
]

EXCLUDED_NAME_PATTERNS_BY_CHAPTER = {
    "cyclical_movement": [
        "Advanced Micro Devices",
        "Alphabet Inc",
        "Amazon.com",
        "Apple Inc",
        "BCE1aesettimanaLSEG",
        "LSEG",
        "Fonte:",
        "Harmonised Index of Consumer Prices",
        "HICP",
        "IPCA",
        "Inflation",
        "inflazione",
        "Consumer Prices",
        "prezzi al consumo",
        "Industrial Producer Price",
        "Industrial Production",
        "Government Bond Yield",
        "Bond Yield",
        "IRS",
        "Wage Tracker",
    ],
}


EXCLUDED_NAME_PATTERNS_BY_CHAPTER["cyclical_movement"].extend([
    "Composite Indicator of Sovereign Bond Market Liquidity",
    "Gross Domestic Product Deflator",
    "Harmonised Index of Consumer Prices",
    "Consumer Prices",
    "Industrial Producer Price",
    "Government Bond Yield",
    "Bond Yield",
    "Wage Tracker",
])

EXCLUDED_EDGE_PATTERNS_BY_CHAPTER = {
    "cyclical_movement": [
        ("Bank of Italy", "AFFECTS", "Euro Area"),
        ("Bank of Italy", "AFFECTS", "Italy"),
    ],
}

CORE_ENTITY_KEYWORDS_BY_CHAPTER = {
    "cyclical_movement": [
        "GDP",
        "PIL",
        "Growth",
        "Crescita",
        "Consumption",
        "Consumi",
        "Consumer Spending",
        "Investment",
        "Investimenti",
        "Industrial Production",
        "Produzione industriale",
        "Economic Activity",
        "Attività economica",
        "Business Cycle",
        "Ciclo economico",
        "Economic Sentiment",
        "Coincident Indicator",
        "Ita-coin",
        "€-coin",
        "Euro Area Business Cycle Indicator",
        "Italian Coincidence Indicator",
    ],
    "price_developments": [
        "Inflation",
        "Inflazione",
        "Prices",
        "Prezzi",
        "Consumer Prices",
        "PrezzI al consumo",
        "Energy",
        "Energia",
        "Food",
        "Alimentari",
        "Services",
        "Servizi",
        "HICP",
        "IPCA",
    ],
}


CORE_TARGET_KEYWORDS_BY_CHAPTER = {
    "cyclical_movement": [
        "GDP",
        "PIL",
        "economic activity",
        "activity",
        "crescita",
        "growth",
        "consumption",
        "consumi",
        "investment",
        "investimenti",
        "industrial production",
        "produzione industriale",
        "demand",
        "domanda",
        "exports",
        "imports",
        "Italy",
        "Euro Area",
    ]
}


DEFAULT_GRAPH_RELATION_TYPES = [
    "AFFECTS",
    "INDICATES",
    "CAUSES",
    "FORECASTS",
    "INCREASES",
    "DECREASES",
]

DEFAULT_GRAPH_RELATION_TYPES_BY_CHAPTER = {
    "cyclical_movement": [
        "AFFECTS",
        "INDICATES",
        "CAUSES",
        "FORECASTS",
        "INCREASES",
        "DECREASES",
    ],
    "price_developments": [
        "AFFECTS",
        "INDICATES",
        "CAUSES",
        "FORECASTS",
        "INCREASES",
        "DECREASES",
    ],
}


excluded_entity_types=["Company", "Person", "Publication"]
excluded_name_patterns=["Inc.", "Amazon.com", "Alphabet", "Apple Inc", "Advanced Micro Devices", "LSEG", "Fonte:"]

def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def normalize_themes(chapter_id: str, themes: Optional[Iterable[str]]) -> List[str]:
    supplied = [t.strip() for t in (themes or []) if str(t).strip()]
    if supplied:
        return supplied
    return THEME_BY_CHAPTER.get(chapter_id, [])


def require_neo4j_driver() -> None:
    if GraphDatabase is None:
        raise RuntimeError(
            "The neo4j Python package is not installed. Install it with: pip install neo4j"
        )


def safe_str(value: Any) -> str:
    if value is None:
        return ""
    return str(value)


def first_nonempty(record: Dict[str, Any], keys: Iterable[str], default: str = "") -> str:
    for key in keys:
        value = record.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return default


def build_text_from_edge(record: Dict[str, Any]) -> str:
    source = first_nonempty(record, ["source_name", "source", "source_id"], "Unknown source")
    relation = first_nonempty(record, ["relation_type", "relation"], "RELATED_TO")
    target = first_nonempty(record, ["target_name", "target", "target_id"], "Unknown target")
    evidence = first_nonempty(record, ["evidence", "snippet", "raw_excerpt", "text"])

    edge_text = f"{source} --{relation}--> {target}."
    if evidence:
        edge_text += f" Evidence: {evidence}"
    return edge_text


def record_to_evidence_item(
    record: Dict[str, Any],
    index: int,
    chapter_id: str,
    quarter: str,
    target_geography: str,
    lang: str,
) -> Dict[str, Any]:
    """Convert one Neo4j result row into the collector evidence schema."""
    source_name = first_nonempty(record, ["source_name", "source", "source_id"], "Unknown source")
    target_name = first_nonempty(record, ["target_name", "target", "target_id"], "Unknown target")
    relation_type = first_nonempty(record, ["relation_type", "relation"], "RELATED_TO")
    theme = first_nonempty(record, ["theme", "narrative_theme"], "other")
    evidence_text = first_nonempty(record, ["evidence", "snippet", "raw_excerpt", "text"])
    chunk_id = first_nonempty(record, ["chunk_id", "source_chunk_id", "document_id", "doc_id"])
    diagnostic_bucket = first_nonempty(record, ["diagnostic_bucket", "bucket"])
    suggested_action = first_nonempty(record, ["suggested_action", "default_action", "action"])

    source_type = first_nonempty(record, ["source_type", "source_type_label"], "Unknown")
    target_type = first_nonempty(record, ["target_type", "target_type_label"], "Unknown")

    graph_ref = {
        "source": source_name,
        "source_type": source_type,
        "relation": relation_type,
        "target": target_name,
        "target_type": target_type,
        "theme": theme,
        "diagnostic_bucket": diagnostic_bucket,
        "suggested_action": suggested_action,
        "chunk_id": chunk_id,
    }

    return {
        "source_id": f"kg_{index:04d}",
        "source_name": f"KG edge: {source_name} --{relation_type}--> {target_name}",
        "source_type": "neo4j_graph_edge",
        "retrieval_mode": "graph",
        "evidence_backend": "neo4j",
        "url": "",
        "topic": theme,
        "geography": target_geography,
        "measure": relation_type,
        "category": theme,
        "reliability": "internal_diagnostic",
        "claim": f"{source_name} {relation_type} {target_name}",
        "raw_excerpt": evidence_text or build_text_from_edge(record),
        "content_type": "application/vnd.neo4j.query-result",
        "extra_metadata": {
            "lang": lang,
            "parser": "neo4j_graph",
            "retrieval_mode": "graph",
            "chapter_id": chapter_id,
            "quarter": quarter,
            "theme": theme,
            "graph_ref": graph_ref,
            "neo4j_record": record,
        },
        "notes": [],
        "collection_status": "ok",
    }

def graph_record_to_evidence_item(
    record: dict,
    index: int,
    chapter_id: str,
    quarter: str,
    target_geography: str,
    lang: str,
) -> dict:
    source_name = str(record.get("source_name") or "")
    target_name = str(record.get("target_name") or "")
    relation_type = str(record.get("relation_type") or "")
    source_type = str(record.get("source_type") or "")
    target_type = str(record.get("target_type") or "")
    rel_properties = record.get("rel_properties") or {}
    supporting_chunks = record.get("supporting_chunks") or []

    evidence_from_relation = str(rel_properties.get("evidence") or "").strip()

    chunk_texts = []
    clean_chunks = []
    for chunk in supporting_chunks:
        if not chunk:
            continue
        text = str(chunk.get("text") or "").strip()
        if text:
            chunk_texts.append(text)
        clean_chunks.append(chunk)

    if evidence_from_relation:
        raw_excerpt = evidence_from_relation
    elif chunk_texts:
        raw_excerpt = "\n\n".join(chunk_texts[:2])
    else:
        raw_excerpt = f"{source_name} --{relation_type}--> {target_name}"

    return {
        "source_id": f"kg_{index:04d}",
        "source_name": f"KG edge: {source_name} --{relation_type}--> {target_name}",
        "source_type": "neo4j_entity_relation",
        "retrieval_mode": "graph",
        "evidence_backend": "neo4j",
        "url": "",
        "topic": chapter_id,
        "geography": target_geography,
        "measure": relation_type,
        "category": "graph_evidence",
        "reliability": "internal_kg",
        "claim": f"{source_name} {relation_type} {target_name}",
        "raw_excerpt": raw_excerpt,
        "content_type": "application/vnd.neo4j.query-result",
        "extra_metadata": {
            "lang": lang,
            "parser": "neo4j_entity_relation",
            "retrieval_mode": "graph",
            "chapter_id": chapter_id,
            "quarter": quarter,
            "graph_ref": {
                "source": source_name,
                "source_type": source_type,
                "relation": relation_type,
                "target": target_name,
                "target_type": target_type,
                "relationship_properties": rel_properties,
            },
            "supporting_chunks": clean_chunks,
        },
        "notes": [],
        "collection_status": "ok",
    }

def query_graph_edges(
    neo4j_uri: str,
    neo4j_user: str,
    neo4j_password: str,
    neo4j_database: str,
    themes: List[str],
    target_geography: str,
    limit: int,
) -> List[Dict[str, Any]]:
    """
    Query Neo4j for narrative graph edges.

    This query is deliberately property-flexible because the exact Neo4j schema
    may vary depending on the loader. It assumes a property graph where nodes
    have one or more name-like/type-like properties and relationships may carry
    theme/evidence/diagnostic properties.

    If your Neo4j loader uses different labels or property names, adjust only
    this query and keep the downstream record_to_evidence_item() schema stable.
    """
    require_neo4j_driver()

    cypher = """
    MATCH (s)-[r]->(t)
    WITH
      s,
      r,
      t,
      coalesce(r.theme, r.narrative_theme, r.assigned_theme, '') AS theme,
      coalesce(s.name, s.label, s.id, s.canonical_name, toString(id(s))) AS source_name,
      coalesce(t.name, t.label, t.id, t.canonical_name, toString(id(t))) AS target_name,
      coalesce(s.type, s.entity_type, s.category, head(labels(s)), '') AS source_type,
      coalesce(t.type, t.entity_type, t.category, head(labels(t)), '') AS target_type,
      type(r) AS relation_type,
      coalesce(r.evidence, r.snippet, r.text, r.raw_excerpt, '') AS evidence,
      coalesce(r.chunk_id, r.source_chunk_id, r.document_id, r.doc_id, '') AS chunk_id,
      coalesce(r.diagnostic_bucket, r.bucket, '') AS diagnostic_bucket,
      coalesce(r.suggested_action, r.default_action, r.action, '') AS suggested_action,
      coalesce(r.weight, r.score, r.confidence, 1.0) AS score
    WHERE
      (
        size($themes) = 0
        OR theme IN $themes
        OR any(theme_name IN $themes WHERE toLower(source_name) CONTAINS toLower(theme_name))
        OR any(theme_name IN $themes WHERE toLower(target_name) CONTAINS toLower(theme_name))
      )
      AND (
        $target_geography = ''
        OR toLower(source_name) CONTAINS toLower($target_geography)
        OR toLower(target_name) CONTAINS toLower($target_geography)
        OR toLower(evidence) CONTAINS toLower($target_geography)
        OR source_type IN ['Country', 'Region', 'Geography']
        OR target_type IN ['Country', 'Region', 'Geography']
      )
    RETURN
      source_name,
      source_type,
      relation_type,
      target_name,
      target_type,
      theme,
      evidence,
      chunk_id,
      diagnostic_bucket,
      suggested_action,
      score
    ORDER BY
      CASE WHEN theme IN $themes THEN 0 ELSE 1 END,
      score DESC,
      source_name ASC,
      relation_type ASC,
      target_name ASC
    LIMIT $limit
    """

    auth = (neo4j_user, neo4j_password) if neo4j_password else None
    driver = GraphDatabase.driver(neo4j_uri, auth=auth)
    try:
        with driver.session(database=neo4j_database) as session:
            result = session.run(
                cypher,
                themes=themes,
                target_geography=target_geography or "",
                limit=limit,
            )
            return [dict(record) for record in result]
    finally:
        driver.close()

def query_entity_graph_with_supporting_chunks(
    neo4j_uri: str,
    neo4j_user: str,
    neo4j_password: str,
    neo4j_database: str,
    keywords: list[str],
    relation_types: list[str],
    excluded_entity_types: list[str],
    excluded_name_patterns: list[str],
    core_entity_keywords: list[str],
    limit: int,
) -> list[dict]:
    require_neo4j_driver()

    cypher = """
    MATCH (s:Entity)-[r]->(t:Entity)

    WITH
      s,
      r,
      t,
      coalesce(s.canonical_name, s.display_name, s.id, '') AS source_name,
      coalesce(t.canonical_name, t.display_name, t.id, '') AS target_name,
      coalesce(s.display_name, s.canonical_name, s.id, '') AS source_display_name,
      coalesce(t.display_name, t.canonical_name, t.id, '') AS target_display_name,
      coalesce(s.entity_type, '') AS source_type,
      coalesce(t.entity_type, '') AS target_type,
      type(r) AS relation_type,
      properties(r) AS rel_properties

    WITH
      s,
      r,
      t,
      source_name,
      target_name,
      source_display_name,
      target_display_name,
      source_type,
      target_type,
      relation_type,
      rel_properties,
      (
        size($relation_types) = 0
        OR relation_type IN $relation_types
      ) AS relation_ok,
     NOT (source_type IN $excluded_entity_types) AS source_type_ok,
     NOT (target_type IN $excluded_entity_types) AS target_type_ok,
     NOT any(pattern IN $excluded_name_patterns
       WHERE toLower(source_name) CONTAINS toLower(pattern)
          OR toLower(target_name) CONTAINS toLower(pattern)
          OR toLower(source_display_name) CONTAINS toLower(pattern)
          OR toLower(target_display_name) CONTAINS toLower(pattern)
    ) AS name_ok,
    (
      size($keywords) = 0
      OR any(keyword IN $keywords
        WHERE toLower(source_name) CONTAINS toLower(keyword)
           OR toLower(target_name) CONTAINS toLower(keyword)
           OR toLower(source_display_name) CONTAINS toLower(keyword)
           OR toLower(target_display_name) CONTAINS toLower(keyword)
      )
    ) AS keyword_ok

  WHERE
    relation_ok
    AND source_type_ok
    AND target_type_ok
    AND name_ok
    AND keyword_ok
    AND NOT (
      source_name = 'Bank of Italy'
      AND relation_type = 'AFFECTS'
      AND target_name IN ['Euro Area', 'Italy']
   ) 
   AND any(core_keyword IN $core_entity_keywords
     WHERE toLower(source_name) CONTAINS toLower(core_keyword)
       OR toLower(target_name) CONTAINS toLower(core_keyword)
       OR toLower(source_display_name) CONTAINS toLower(core_keyword)
       OR toLower(target_display_name) CONTAINS toLower(core_keyword)
   )

  OPTIONAL MATCH (c:Chunk)-[:MENTIONS]->(s)
  WHERE (c)-[:MENTIONS]->(t)

  WITH
    source_name,
    source_display_name,
    source_type,
    relation_type,
    target_name,
    target_display_name,
    target_type,
    rel_properties,
    collect({
      chunk_id: c.chunk_id,
      doc_id: c.doc_id,
      file_name: c.file_name,
      chunk_index: c.chunk_index,
      page_start: c.page_start,
      page_end: c.page_end,
      text: c.text
    })[0..3] AS supporting_chunks,
    reduce(score = 0, keyword IN $keywords |
      score
      + CASE WHEN toLower(source_name) CONTAINS toLower(keyword) THEN 2 ELSE 0 END
      + CASE WHEN toLower(target_name) CONTAINS toLower(keyword) THEN 2 ELSE 0 END
      + CASE WHEN toLower(source_display_name) CONTAINS toLower(keyword) THEN 1 ELSE 0 END
      + CASE WHEN toLower(target_display_name) CONTAINS toLower(keyword) THEN 1 ELSE 0 END
    )
    + CASE WHEN source_type IN ['Indicator', 'EconomicConcept'] THEN 2 ELSE 0 END
    + CASE WHEN target_type IN ['Indicator', 'EconomicConcept'] THEN 2 ELSE 0 END
    + CASE WHEN relation_type IN ['AFFECTS', 'INDICATES', 'FORECASTS', 'CAUSES'] THEN 2 ELSE 0 END
    AS graph_score

  RETURN
    source_name,
    source_display_name,
    source_type,
    relation_type,
    target_name,
    target_display_name,
    target_type,
    rel_properties,
    supporting_chunks,
    graph_score

  ORDER BY
    graph_score DESC,
    source_name ASC,
    relation_type ASC,
    target_name ASC

  LIMIT $limit
"""

    auth = (neo4j_user, neo4j_password) if neo4j_password else None
    driver = GraphDatabase.driver(neo4j_uri, auth=auth)

    try:
        with driver.session(database=neo4j_database) as session:
            result = session.run(
                cypher,
                keywords=keywords,
                relation_types=relation_types,
                excluded_entity_types=excluded_entity_types,
                excluded_name_patterns=excluded_name_patterns,
                core_entity_keywords=core_entity_keywords,
                limit=limit,
            )
            return [dict(record) for record in result]
    finally:
        driver.close()

def collect_graph_evidence(
    chapter_id: str,
    quarter: str,
    target_geography: str,
    themes: Optional[Iterable[str]],
    neo4j_uri: str = DEFAULT_NEO4J_URI,
    neo4j_user: str = DEFAULT_NEO4J_USER,
    neo4j_password: str = DEFAULT_NEO4J_PASSWORD,
    neo4j_database: str = DEFAULT_NEO4J_DATABASE,
    limit: int = 40,
    lang: str = "en",
    keywords: Optional[Iterable[str]] = None,
    relation_types: Optional[Iterable[str]] = None,
) -> List[Dict[str, Any]]:
    selected_keywords = [k.strip() for k in (keywords or []) if str(k).strip()]
    if not selected_keywords:
        selected_keywords = KEYWORDS_BY_CHAPTER.get(chapter_id, [])

    selected_relation_types = [r.strip() for r in (relation_types or []) if str(r).strip()]
    if not selected_relation_types:
        selected_relation_types = DEFAULT_GRAPH_RELATION_TYPES_BY_CHAPTER.get(
            chapter_id,
            DEFAULT_GRAPH_RELATION_TYPES,
        )
    excluded_entity_types = EXCLUDED_ENTITY_TYPES_BY_CHAPTER.get(
        chapter_id,
        ["Company", "Person", "Publication"],
    )

    excluded_name_patterns = EXCLUDED_NAME_PATTERNS_BY_CHAPTER.get(
        chapter_id,
        [],
    )

    core_entity_keywords = CORE_ENTITY_KEYWORDS_BY_CHAPTER.get(
        chapter_id,
        [],
    )

    records = query_entity_graph_with_supporting_chunks(
        neo4j_uri=neo4j_uri,
        neo4j_user=neo4j_user,
        neo4j_password=neo4j_password,
        neo4j_database=neo4j_database,
        keywords=selected_keywords,
        relation_types=selected_relation_types,
        excluded_entity_types=excluded_entity_types,
        excluded_name_patterns=excluded_name_patterns,
        core_entity_keywords=core_entity_keywords,
        limit=limit,
    )

    items = [
        graph_record_to_evidence_item(
            record=record,
            index=i,
            chapter_id=chapter_id,
            quarter=quarter,
            target_geography=target_geography,
            lang=lang,
        )
        for i, record in enumerate(records, start=1)
    ]

    if items:
        return items

    return [
        {
            "source_id": "kg_empty_0001",
            "source_name": "Knowledge Graph retrieval returned no edges",
            "source_type": "neo4j_entity_relation",
            "retrieval_mode": "graph",
            "evidence_backend": "neo4j",
            "url": "",
            "topic": chapter_id,
            "geography": target_geography,
            "measure": "entity_relation_graph",
            "category": "graph_evidence",
            "reliability": "internal_kg",
            "claim": "No graph evidence was retrieved for the requested filters.",
            "raw_excerpt": "",
            "content_type": "application/vnd.neo4j.query-result",
            "extra_metadata": {
                "lang": lang,
                "parser": "neo4j_entity_relation",
                "retrieval_mode": "graph",
                "chapter_id": chapter_id,
                "quarter": quarter,
                "keywords": selected_keywords,
                "relation_types": selected_relation_types,
                "limit": limit,
                "result_count": 0,
            },
            "notes": [
                "No Entity-to-Entity graph edges matched the requested keyword/relation filters."
            ],
            "collection_status": "empty",
        }
    ]

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Collect graph evidence from Neo4j.")
    parser.add_argument("--chapter-id", required=True, help="Chapter identifier, e.g. price_developments")
    parser.add_argument("--quarter", required=True, help="Quarter label, e.g. 2026Q2")
    parser.add_argument("--target-geography", required=True, help="Primary geography, e.g. Italy")
    parser.add_argument("--theme", action="append", default=[], help="Theme to retrieve; can be repeated")
    parser.add_argument("--limit", type=int, default=40, help="Maximum graph edges to retrieve")
    parser.add_argument("--lang", default="en", help="Language label for metadata")
    parser.add_argument("--neo4j-uri", default=DEFAULT_NEO4J_URI, help="Neo4j URI")
    parser.add_argument("--neo4j-user", default=DEFAULT_NEO4J_USER, help="Neo4j user")
    parser.add_argument("--neo4j-password", default=DEFAULT_NEO4J_PASSWORD, help="Neo4j password")
    parser.add_argument("--neo4j-database", default=DEFAULT_NEO4J_DATABASE, help="Neo4j database")
    parser.add_argument("--output", required=True, type=Path, help="Output JSON file")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    items = collect_graph_evidence(
        chapter_id=args.chapter_id,
        quarter=args.quarter,
        target_geography=args.target_geography,
        themes=args.theme,
        neo4j_uri=args.neo4j_uri,
        neo4j_user=args.neo4j_user,
        neo4j_password=args.neo4j_password,
        neo4j_database=args.neo4j_database,
        limit=args.limit,
        lang=args.lang,
    )
    payload = {
        "chapter_id": args.chapter_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "quarter": args.quarter,
        "target_geography": args.target_geography,
        "retrieval_mode": "graph",
        "themes": normalize_themes(args.chapter_id, args.theme),
        "summary": {
            "item_count": len(items),
            "ok_count": sum(1 for item in items if item.get("collection_status") == "ok"),
            "empty_count": sum(1 for item in items if item.get("collection_status") == "empty"),
        },
        "items": items,
    }
    write_json(args.output, payload)
    print(f"Wrote graph evidence to {args.output}")
    print(f"Items: {payload['summary']['item_count']}")
    print(f"OK: {payload['summary']['ok_count']}")
    print(f"Empty: {payload['summary']['empty_count']}")


if __name__ == "__main__":
    main()

