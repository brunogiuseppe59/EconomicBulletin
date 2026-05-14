#!/usr/bin/env python3
"""
Build retrieval_config.json for the Economic Bulletin chapter:

    price_developments

The generated config is consumed by scripts/collect_evidence.py.

This file is intentionally chapter-specific, while collect_evidence.py
should remain chapter-agnostic.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


SCHEMA_VERSION = "retrieval_config.v1"
CHAPTER_ID = "price_developments"
CHAPTER_NAME = "Price developments"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def unique(values: List[str]) -> List[str]:
    seen = set()
    out = []

    for value in values:
        text = str(value).strip()
        if not text:
            continue

        key = text.casefold()
        if key in seen:
            continue

        seen.add(key)
        out.append(text)

    return out


def block(
    *,
    label: str,
    themes: List[str],
    categories: List[str],
    keywords: List[str],
    entities: List[str],
) -> Dict[str, Any]:
    return {
        "label": label,
        "themes": unique(themes),
        "categories": unique(categories),
        "keywords": unique(keywords),
        "entities": unique(entities),
    }


def build_config() -> Dict[str, Any]:
    paragraph_blocks = {
        "p1": block(
            label="Headline inflation",
            themes=[
                "inflation",
                "consumer_prices",
                "headline_inflation",
                "price_developments",
            ],
            categories=[
                "headline_inflation",
            ],
            keywords=[
                "inflation",
                "inflazione",
                "consumer prices",
                "prezzi al consumo",
                "HICP",
                "IPCA",
                "NIC",
                "annual inflation",
                "monthly inflation",
                "indice dei prezzi al consumo",
            ],
            entities=[
                "ISTAT",
                "Eurostat",
                "Bank of Italy",
                "Banca d'Italia",
            ],
        ),

        "p2": block(
            label="Core inflation, goods and services",
            themes=[
                "core_inflation",
                "underlying_inflation",
                "services_inflation",
                "goods_prices",
            ],
            categories=[
                "core_inflation",
            ],
            keywords=[
                "core inflation",
                "inflazione di fondo",
                "underlying inflation",
                "services inflation",
                "inflazione dei servizi",
                "services",
                "servizi",
                "goods",
                "beni",
                "non-energy industrial goods",
                "beni industriali non energetici",
            ],
            entities=[
                "ISTAT",
                "Eurostat",
                "ECB",
                "BCE",
                "Bank of Italy",
                "Banca d'Italia",
            ],
        ),

        "p3": block(
            label="Energy, food and volatile components",
            themes=[
                "energy_prices",
                "food_prices",
                "volatile_components",
            ],
            categories=[
                "energy_food_prices",
                "energy_prices",
                "food_prices",
            ],
            keywords=[
                "energy prices",
                "prezzi energetici",
                "beni energetici",
                "regulated energy",
                "energia regolamentata",
                "unregulated energy",
                "energia non regolamentata",
                "food prices",
                "prezzi alimentari",
                "beni alimentari",
                "processed food",
                "unprocessed food",
                "volatile components",
                "componenti volatili",
            ],
            entities=[
                "ISTAT",
                "Eurostat",
                "ECB",
                "BCE",
            ],
        ),

        "p4": block(
            label="Wages, costs, margins and inflation expectations",
            themes=[
                "wages_and_costs",
                "producer_prices",
                "inflation_expectations",
                "margins",
                "cost_pressures",
            ],
            categories=[
                "wages_costs",
                "producer_prices",
                "inflation_expectations",
            ],
            keywords=[
                "wages",
                "salari",
                "contratti",
                "contractual wages",
                "labour costs",
                "costo del lavoro",
                "unit labour costs",
                "producer prices",
                "prezzi alla produzione",
                "import prices",
                "prezzi all'importazione",
                "cost pressures",
                "pressioni sui costi",
                "margins",
                "profit margins",
                "inflation expectations",
                "aspettative di inflazione",
                "expectations",
                "aspettative",
            ],
            entities=[
                "Bank of Italy",
                "Banca d'Italia",
                "ECB",
                "BCE",
                "European Commission",
                "ISTAT",
            ],
        ),

        "p5": block(
            label="Inflation outlook, forecasts and risks",
            themes=[
                "forecast_context",
                "inflation_forecasts",
                "risks_and_outlook",
                "monetary_policy_context",
            ],
            categories=[
                "forecast_context",
                "risks_and_outlook",
            ],
            keywords=[
                "forecast",
                "forecasts",
                "previsioni",
                "inflation forecast",
                "previsioni di inflazione",
                "outlook",
                "scenario",
                "risks",
                "rischi",
                "inflation outlook",
                "prospettive di inflazione",
                "monetary policy",
                "politica monetaria",
                "disinflation",
                "disinflazione",
            ],
            entities=[
                "Bank of Italy",
                "Banca d'Italia",
                "ECB",
                "BCE",
                "European Commission",
                "OECD",
                "IMF",
            ],
        ),
    }

    all_themes: List[str] = []
    all_keywords: List[str] = []
    all_categories: List[str] = []
    all_entities: List[str] = []

    for item in paragraph_blocks.values():
        all_themes.extend(item["themes"])
        all_keywords.extend(item["keywords"])
        all_categories.extend(item["categories"])
        all_entities.extend(item["entities"])

    config = {
        "schema_version": SCHEMA_VERSION,
        "chapter_id": CHAPTER_ID,
        "chapter_name": CHAPTER_NAME,
        "created_at": utc_now_iso(),

        "retrieval": {
            "themes": unique(all_themes),
            "keywords": unique(all_keywords),
            "relation_types": [],
            "entities": unique(all_entities),
            "geographies": [
                "Italy",
                "Italia",
                "euro area",
                "area dell'euro",
            ],
            "time_filters": [],
        },

        "paragraph_blocks": paragraph_blocks,

        "normalization": {
            "preferred_categories": unique(all_categories),
            "required_fields": [
                "source_id",
                "source_name",
                "source_type",
                "text",
            ],
        },

        "notes": [
            "Generated by chapters/price_developments/build_retrieval_config.py.",
            "Do not hand-edit retrieval_config.json directly; update this script and regenerate.",
            "collect_evidence.py should consume this config generically and should not contain chapter-specific keyword lists.",
        ],
    }

    return config


def validate_config(config: Dict[str, Any]) -> None:
    required_top_level = [
        "schema_version",
        "chapter_id",
        "retrieval",
        "paragraph_blocks",
        "normalization",
    ]

    for key in required_top_level:
        if key not in config:
            raise ValueError(f"Missing top-level key: {key}")

    if config["schema_version"] != SCHEMA_VERSION:
        raise ValueError(f"Unexpected schema_version: {config['schema_version']}")

    if config["chapter_id"] != CHAPTER_ID:
        raise ValueError(f"Unexpected chapter_id: {config['chapter_id']}")

    retrieval = config["retrieval"]

    if not retrieval.get("keywords"):
        raise ValueError("retrieval.keywords is empty")

    if not retrieval.get("themes"):
        raise ValueError("retrieval.themes is empty")

    paragraph_blocks = config["paragraph_blocks"]

    expected_blocks = ["p1", "p2", "p3", "p4", "p5"]
    missing = [p for p in expected_blocks if p not in paragraph_blocks]

    if missing:
        raise ValueError(f"Missing paragraph blocks: {missing}")

    for paragraph_id, block_data in paragraph_blocks.items():
        for key in ["label", "themes", "categories", "keywords", "entities"]:
            if key not in block_data:
                raise ValueError(f"{paragraph_id} missing key: {key}")

        if not block_data["keywords"]:
            raise ValueError(f"{paragraph_id} has no keywords")

        if not block_data["categories"]:
            raise ValueError(f"{paragraph_id} has no categories")

    preferred_categories = config["normalization"].get("preferred_categories", [])
    if not preferred_categories:
        raise ValueError("normalization.preferred_categories is empty")


def write_config(config: Dict[str, Any], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build retrieval_config.json for price_developments."
    )

    parser.add_argument(
        "--output",
        default="chapters/price_developments/config/retrieval_config.json",
        help="Output JSON path.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    config = build_config()
    validate_config(config)

    output = Path(args.output)
    write_config(config, output)

    print(f"Wrote {CHAPTER_ID} retrieval config to {output}")
    print(f"themes: {len(config['retrieval']['themes'])}")
    print(f"keywords: {len(config['retrieval']['keywords'])}")
    print(f"categories: {len(config['normalization']['preferred_categories'])}")
    print(f"paragraph_blocks: {len(config['paragraph_blocks'])}")


if __name__ == "__main__":
    main()
