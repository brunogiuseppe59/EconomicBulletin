#!/usr/bin/env python3
"""
Build the source manifest for the 'Cyclical movement' chapter.

Design choices:
- keep the schema aligned with the working price-section prototype;
- keep the file chapter-local to make troubleshooting easier;
- use central URL constants so manifest maintenance stays simple;
- include high-reliability institutional forecast sources so paragraph 1 can
  combine current cyclical position with a cautious general growth outlook;
- keep both an Italy-specific forecast source and an ECB forecast-context source.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List


# ---------------------------------------------------------------------
# Chapter-local default paths
# ---------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT = BASE_DIR / "config" / "source_manifest.json"


# ---------------------------------------------------------------------
# Supported values
# ---------------------------------------------------------------------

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
    "confidence",
    "external_context",
    "forecast_context",
    "consumption",
    "industrial_production",
    "production_and_sectors",
}


# ---------------------------------------------------------------------
# Central URL constants
#
# Replace the placeholder URLs below with the exact release pages you
# decide to track. Keeping them centralized makes future updates easier.
# ---------------------------------------------------------------------

URL_ISTAT_GDP_COMMENTARY = "<ISTAT_QUARTERLY_NATIONAL_ACCOUNTS_URL>"
URL_EUROSTAT_GDP_EA = "<EUROSTAT_EURO_AREA_GDP_URL>"
URL_ISTAT_INDUSTRIAL_PRODUCTION = "<ISTAT_INDUSTRIAL_PRODUCTION_URL>"
URL_ISTAT_RETAIL_TRADE = "<ISTAT_RETAIL_TRADE_URL>"
URL_ISTAT_RETAIL_SALES = "<ISTAT_RETAIL_SALES_URL>"
URL_ISTAT_BUSINESS_CONFIDENCE = "<ISTAT_BUSINESS_CONFIDENCE_URL>"
URL_ISTAT_FOREIGN_TRADE = "<ISTAT_FOREIGN_TRADE_URL>"
URL_ISTAT_CONSUMER_CONFIDENCE = "<ISTAT_CONSUMER_CONFIDENCE_URL>"
URL_BANKITALIA_ECONOMIC_BULLETIN = "<BANKITALIA_ECONOMIC_BULLETIN_URL>"
URL_EC_SENTIMENT = "<EUROPEAN_COMMISSION_SENTIMENT_URL>"
URL_EUROSTAT_IP_EA = "<EUROSTAT_EURO_AREA_INDUSTRIAL_PRODUCTION_URL>"
URL_EUROSTAT_RETAIL_EA = "<EUROSTAT_EURO_AREA_RETAIL_TRADE_URL>"
URL_EUROSTAT_INDUSTRIAL_PRODUCTION = "<EUROSTAT_INDUSTRIAL_PRODUCTION_URL>"
URL_EUROSTAT_INTERNATIONAL_TRADE = "<EUROSTAT_INTERNATIONAL_TRADE_URL>"

URL_ISTAT_GDP_COMMENTARY = "https://www.istat.it/comunicato-stampa/conti-economici-trimestrali-iv-trimestre-2025/"
URL_EUROSTAT_GDP_EA = "https://ec.europa.eu/eurostat/web/products-euro-indicators/w/2-06032026-ap"
URL_EUROSTAT_INDUSTRIAL_PRODUCTION = "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Industrial_production_statistics"
URL_EUROSTAT_INTERNATIONAL_TRADE = "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=International_trade_in_goods"
URL_ISTAT_INDUSTRIAL_PRODUCTION = "https://www.istat.it/comunicato-stampa/produzione-industriale-gennaio-2026/"
URL_ISTAT_RETAIL_TRADE = "https://www.istat.it/it/archivio/vendite+al+dettaglio"
URL_ISTAT_RETAIL_SALES = "https://www.istat.it/comunicato-stampa/commercio-al-dettaglio-gennaio-2026/"
URL_ISTAT_BUSINESS_CONFIDENCE = "https://www.istat.it/comunicato-stampa/fiducia-dei-consumatori-e-delle-imprese-marzo-2026/"
URL_ISTAT_CONSUMER_CONFIDENCE = "https://www.istat.it/comunicato-stampa/fiducia-dei-consumatori-e-delle-imprese-marzo-2026/"
URL_ISTAT_FOREIGN_TRADE = "https://www.istat.it/it/archivio/commercio+estero"
URL_BANKITALIA_ECONOMIC_BULLETIN = "https://www.bancaditalia.it/pubblicazioni/bollettino-economico/"
URL_EC_SENTIMENT = "https://economy-finance.ec.europa.eu/economic-forecast-and-surveys/business-and-consumer-surveys/latest-business-and-consumer-surveys_en"
URL_EUROSTAT_IP_EA = "https://ec.europa.eu/eurostat/web/products-euro-indicators/w/4-13032026-ap"
URL_EUROSTAT_RETAIL_EA = "https://ec.europa.eu/eurostat/web/products-euro-indicators/w/4-05032026-ap"
URL_ITALY_GROWTH_FORECAST = "https://economy-finance.ec.europa.eu/economic-surveillance-eu-member-states/country-pages/italy/economic-forecast-italy_en"
URL_ECB_MACRO_PROJECTIONS = "https://www.ecb.europa.eu/press/projections/html/index.en.html"
# Extra p1 source:
# Use a high-reliability institutional forecast source for Italy.
# Good candidates include:
# Italy-specific growth forecast source for p1.
# Current choice: European Commission country forecast page for Italy.
# Alternatives that could be swapped in later:
# - Bank of Italy projections
# - OECD Economic Outlook
URL_ITALY_GROWTH_FORECAST = "https://economy-finance.ec.europa.eu/economic-surveillance-eu-member-states/country-pages/italy/economic-forecast-italy_en"

# ---------------------------------------------------------------------
# Manifest items
# ---------------------------------------------------------------------

def build_manifest() -> List[Dict[str, Any]]:
    """
    Build the cyclical-movement source manifest.

    Paragraph mapping:
    - p1 headline cyclical position:
      cyc_01, cyc_02, cyc_10, cyc_11

    - p2 domestic demand, consumption and investment:
      cyc_03, cyc_04, cyc_05, cyc_06, cyc_12, cyc_13

    - p3 production and sectoral activity:
      cyc_05, cyc_06, cyc_15, cyc_16, cyc_17

    - p4 external context and trade links:
      cyc_07, cyc_08, cyc_18, cyc_19, cyc_20

    - p5 risks and near-term outlook:
      cyc_09, cyc_21, cyc_22, cyc_23

    Paragraph mapping:
    - p1: cyc_01, cyc_02, cyc_10, cyc_11
    - p2: cyc_03, cyc_04, cyc_05, cyc_06
    - p3: cyc_05, cyc_06, cyc_07, cyc_08, cyc_09
    """
    manifest: List[Dict[str, Any]] = [
        {
            "source_id": "cyc_01",
            "source_name": "ISTAT quarterly national accounts commentary",
            "source_type": "generic_html",
            "url": URL_ISTAT_GDP_COMMENTARY,
            "topic": "cyclical_position",
            "geography": "Italy",
            "measure": "GDP_growth_commentary",
            "category": "headline_activity",
            "reliability": "high",
            "claim": "Quarterly national accounts commentary for Italy.",
            "parser_hints": {
                "focus_keywords": [
                    "PIL",
                    "crescita",
                    "attività economica",
                    "domanda nazionale",
                    "consumi",
                    "investimenti",
                    "esportazioni",
                ],
                "prefer_after_markers": [
                    "Nel trimestre",
                    "La crescita del PIL",
                    "Il commento",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Primary p1 source for Italy's current cyclical position.",
            ],
        },
        {
            "source_id": "cyc_02",
            "source_name": "Eurostat GDP euro area release",
            "source_type": "generic_html",
            "url": URL_EUROSTAT_GDP_EA,
            "topic": "external_context",
            "geography": "Euro area",
            "measure": "GDP_growth_commentary",
            "category": "external_context",
            "reliability": "high",
            "claim": "Quarterly GDP commentary for the euro area.",
            "parser_hints": {
                "focus_keywords": [
                    "GDP",
                    "euro area",
                    "growth rate",
                    "household consumption",
                    "investment",
                    "exports",
                ],
                "prefer_after_markers": [
                    "GDP growth",
                    "Main aggregates",
                    "The euro area",
                ],
                "drop_before_markers": [
                    "Share",
                    "Contact",
                    "Metadata",
                ],
            },
            "notes": [
                "Context source for p1 and p3.",
            ],
        },
        {
            "source_id": "cyc_03",
            "source_name": "ISTAT industrial production release",
            "source_type": "generic_html",
            "url": URL_ISTAT_INDUSTRIAL_PRODUCTION,
            "topic": "industry",
            "geography": "Italy",
            "measure": "industrial_production",
            "category": "industry",
            "reliability": "high",
            "claim": "Recent developments in industrial production.",
            "parser_hints": {
                "focus_keywords": [
                    "produzione industriale",
                    "industria",
                    "beni strumentali",
                    "beni intermedi",
                    "beni di consumo",
                    "energia",
                ],
                "prefer_after_markers": [
                    "Nel mese di",
                    "Dati corretti",
                    "Il commento",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Primary p2 source for industrial-side cyclical signals.",
            ],
        },
        {
            "source_id": "cyc_04",
            "source_name": "ISTAT retail sales release",
            "source_type": "generic_html",
            "url": URL_ISTAT_RETAIL_SALES,
            "topic": "consumption",
            "geography": "Italy",
            "measure": "retail_sales",
            "category": "demand",
            "reliability": "high",
            "claim": "Recent developments in retail sales as a proxy for household consumption.",
            "parser_hints": {
                "focus_keywords": [
                    "vendite al dettaglio",
                    "consumi",
                    "beni alimentari",
                    "beni non alimentari",
                    "volume",
                    "valore",
                ],
                "prefer_after_markers": [
                    "Nel mese di",
                    "Dati destagionalizzati",
                    "Il commento",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Primary p2 source for domestic demand / consumption.",
            ],
        },
        {
            "source_id": "cyc_05",
            "source_name": "ISTAT business confidence release",
            "source_type": "generic_html",
            "url": URL_ISTAT_BUSINESS_CONFIDENCE,
            "topic": "business_confidence",
            "geography": "Italy",
            "measure": "business_confidence",
            "category": "confidence",
            "reliability": "high",
            "claim": "Business confidence by sector.",
            "parser_hints": {
                "focus_keywords": [
                    "fiducia delle imprese",
                    "manifattura",
                    "servizi",
                    "costruzioni",
                    "commercio al dettaglio",
                    "clima di fiducia",
                ],
                "prefer_after_markers": [
                    "Nel mese di",
                    "Il commento",
                    "A marzo",
                    "Ad aprile",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Useful for p2 and p3.",
            ],
        },
        {
            "source_id": "cyc_06",
            "source_name": "ISTAT consumer confidence release",
            "source_type": "generic_html",
            "url": URL_ISTAT_CONSUMER_CONFIDENCE,
            "topic": "consumer_confidence",
            "geography": "Italy",
            "measure": "consumer_confidence",
            "category": "confidence",
            "reliability": "high",
            "claim": "Consumer confidence and household sentiment.",
            "parser_hints": {
                "focus_keywords": [
                    "fiducia dei consumatori",
                    "famiglie",
                    "clima economico",
                    "clima personale",
                    "attese",
                    "consumi",
                ],
                "prefer_after_markers": [
                    "Nel mese di",
                    "Il commento",
                    "A marzo",
                    "Ad aprile",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Useful for p2 and p3.",
            ],
        },
        {
            "source_id": "cyc_07",
            "source_name": "European Commission business and consumer surveys",
            "source_type": "generic_html",
            "url": URL_EC_SENTIMENT,
            "topic": "external_context",
            "geography": "Euro area",
            "measure": "economic_sentiment",
            "category": "external_context",
            "reliability": "high",
            "claim": "Euro-area sentiment and confidence context.",
            "parser_hints": {
                "focus_keywords": [
                    "economic sentiment",
                    "consumer confidence",
                    "industry",
                    "services",
                    "retail trade",
                    "construction",
                ],
                "prefer_after_markers": [
                    "The Economic Sentiment Indicator",
                    "In the euro area",
                    "In March",
                    "In April",
                ],
                "drop_before_markers": [
                    "Share this page",
                    "Contact",
                    "Related links",
                ],
            },
            "notes": [
                "Primary p3 external-context / sentiment source.",
            ],
        },
        {
            "source_id": "cyc_08",
            "source_name": "Eurostat industrial production euro area release",
            "source_type": "generic_html",
            "url": URL_EUROSTAT_IP_EA,
            "topic": "external_context",
            "geography": "Euro area",
            "measure": "industrial_production",
            "category": "external_context",
            "reliability": "high",
            "claim": "Euro-area industrial production context.",
            "parser_hints": {
                "focus_keywords": [
                    "industrial production",
                    "euro area",
                    "intermediate goods",
                    "capital goods",
                    "consumer goods",
                    "energy",
                ],
                "prefer_after_markers": [
                    "Industrial production",
                    "In the euro area",
                    "Main results",
                ],
                "drop_before_markers": [
                    "Share",
                    "Contact",
                    "Metadata",
                ],
            },
            "notes": [
                "Optional external cross-check for p3.",
            ],
        },
        {
            "source_id": "cyc_09",
            "source_name": "Eurostat retail trade euro area release",
            "source_type": "generic_html",
            "url": URL_EUROSTAT_RETAIL_EA,
            "topic": "external_context",
            "geography": "Euro area",
            "measure": "retail_trade",
            "category": "external_context",
            "reliability": "high",
            "claim": "Euro-area retail trade context.",
            "parser_hints": {
                "focus_keywords": [
                    "retail trade",
                    "euro area",
                    "food",
                    "non-food",
                    "automotive fuel",
                    "volume",
                ],
                "prefer_after_markers": [
                    "Retail trade volume",
                    "In the euro area",
                    "Main results",
                ],
                "drop_before_markers": [
                    "Share",
                    "Contact",
                    "Metadata",
                ],
            },
            "notes": [
                "Optional external cross-check for p3.",
            ],
        },
        {
            "source_id": "cyc_10",
            "source_name": "Italy growth forecast",
            "source_type": "generic_html",
            "url": URL_ITALY_GROWTH_FORECAST,
            "topic": "growth_forecast",
            "geography": "Italy",
            "measure": "GDP_growth_forecast",
            "category": "forecast_context",
            "reliability": "high",
            "claim": "Institutional forecast for Italy's general growth outlook.",
            "parser_hints": {
                "focus_keywords": [
                    "Italia",
                    "PIL",
                    "crescita",
                    "proiezioni",
                    "previsioni",
                    "2026",
                    "2027",
                ],
                "prefer_after_markers": [
                    "Proiezioni",
                    "Previsioni",
                    "Italia",
                    "Scenario macroeconomico",
                ],
                "drop_before_markers": [
                    "Contatti",
                    "Link utili",
                    "Avvertenze",
                ],
            },
            "notes": [
                "Added specifically so p1 can include a cautious statement about Italy's general growth forecast.",
            ],
        },
        {
            "source_id": "cyc_11",
            "source_name": "ECB macroeconomic projections",
            "source_type": "generic_html",
            "url": URL_ECB_MACRO_PROJECTIONS,
            "topic": "forecast_context",
            "geography": "Euro area",
            "measure": "macroeconomic_projection",
            "category": "forecast_context",
            "reliability": "high",
            "claim": "ECB macroeconomic projections providing high-reliability forecast context for Italy's cyclical assessment.",
            "parser_hints": {
                "focus_keywords": [
                    "macroeconomic projections",
                    "euro area",
                    "growth",
                    "real GDP",
                    "projection",
                    "outlook",
                    "activity"
                ],
                "prefer_after_markers": [
                    "Macroeconomic projections",
                    "Real GDP growth",
                    "Economic activity"
                ],
                "drop_before_markers": [
                    "Related topics",
                    "Contact",
                    "Disclaimer"
                ]
            },
            "notes": [
            "Added as an additional high-reliability institutional forecast-context source.",
            "Useful for p1 and p3 as euro-area macro forecast context."
            ],
        },
        {
            "source_id": "cyc_12",
            "source_name": "ISTAT retail trade release",
            "source_type": "generic_html",
            "url": URL_ISTAT_RETAIL_TRADE,
            "paragraph_id": "p2",
            "topic": "domestic_demand",
            "geography": "Italy",
            "measure": "retail_trade_consumption_proxy",
            "category": "consumption",
            "reliability": "high",
            "claim": "Retail trade indicators provide evidence on household consumption conditions in Italy.",
            "parser_hints": {
                "focus_keywords": [
                    "vendite al dettaglio",
                    "consumi",
                    "famiglie",
                    "volume",
                    "valore",
                    "variazione congiunturale",
                    "variazione tendenziale",
                ],
                "prefer_after_markers": [
                    "A",
                    "Nel mese",
                    "Le vendite",
                    "Rispetto al mese precedente",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Consumption source for p2 domestic demand paragraph.",
            ],
        },
        {
            "source_id": "cyc_13",
            "source_name": "ISTAT consumer confidence release",
            "source_type": "generic_html",
            "url": URL_ISTAT_CONSUMER_CONFIDENCE,
            "category": "consumption",
            "topic": "domestic_demand",
            "geography": "Italy",
            "measure": "consumer_confidence",
            "category": "confidence",
            "reliability": "high",
            "claim": "Consumer confidence provides a short-term signal on household sentiment and spending conditions.",
            "parser_hints": {
                "focus_keywords": [
                    "fiducia dei consumatori",
                    "clima economico",
                    "clima personale",
                    "aspettative",
                    "situazione economica",
                    "famiglie",
                ],
                "prefer_after_markers": [
                    "A",
                    "L'indice",
                    "Il clima",
                    "La fiducia",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Useful for linking demand conditions with confidence and expectations.",
            ],
        },
        {
            "source_id": "cyc_14",
            "source_name": "ISTAT business confidence release",
            "source_type": "generic_html",
            "url": URL_ISTAT_BUSINESS_CONFIDENCE,
            "topic": "domestic_demand",
            "geography": "Italy",
            "measure": "business_confidence",
            "category": "confidence",
            "reliability": "high",
            "claim": "Business confidence provides evidence on firms' short-term assessment of economic conditions.",
            "parser_hints": {
                "focus_keywords": [
                    "fiducia delle imprese",
                    "manifattura",
                    "servizi",
                    "costruzioni",
                    "commercio",
                    "attese",
                    "ordini",
                    "produzione",
                ],
                "prefer_after_markers": [
                    "A",
                    "L'indice",
                    "La fiducia",
                    "Per le imprese",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Useful for investment and production expectations.",
            ],
        },   
        {
            "source_id": "cyc_15",
            "source_name": "ISTAT industrial production release",
            "source_type": "generic_html",
            "url": URL_ISTAT_INDUSTRIAL_PRODUCTION,
            "topic": "production_and_sectors",
            "geography": "Italy",
            "measure": "industrial_production",
            "category": "industrial_production",
            "reliability": "high",
            "claim": "Industrial production provides evidence on the manufacturing and industrial component of cyclical activity.",
            "parser_hints": {
                "focus_keywords": [
                    "produzione industriale",
                    "industria",
                    "manifattura",
                    "beni strumentali",
                    "beni intermedi",
                    "energia",
                    "variazione congiunturale",
                    "variazione tendenziale",
                ],
                "prefer_after_markers": [
                    "Nel mese",
                    "L'indice",
                    "La produzione industriale",
                    "Rispetto al mese precedente",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Core source for the production and sectoral activity block.",
            ],
        },
        {
            "source_id": "cyc_16",
            "source_name": "Eurostat industrial production statistics",
            "source_type": "generic_html",
            "url": URL_EUROSTAT_INDUSTRIAL_PRODUCTION,
            "topic": "production_and_sectors",
            "geography": "Euro area",
            "measure": "industrial_production_euro_area",
            "category": "industrial_production",
            "reliability": "high",
            "claim": "Eurostat industrial production statistics provide euro-area comparison for sectoral activity.",
            "parser_hints": {
                "focus_keywords": [
                    "industrial production",
                    "industry",
                    "manufacturing",
                    "euro area",
                    "monthly",
                    "annual",
                    "production index",
                ],
                "prefer_after_markers": [
                    "Industrial production",
                    "Overview",
                    "Recent developments",
                ],
                "drop_before_markers": [
                    "Contents",
                    "This page",
                    "Navigation",
                    "Rate this page",
                    "Subscribe",
                ],
            },
            "notes": [
                "Use as euro-area comparison, not as Italy-specific evidence.",
            ],
        },
        {
            "source_id": "cyc_17",
            "source_name": "Bank of Italy Economic Bulletin sectoral narrative",
            "source_type": "generic_html",
            "url": URL_BANKITALIA_ECONOMIC_BULLETIN,
            "topic": "production_and_sectors",
            "geography": "Italy",
            "measure": "sectoral_activity_commentary",
            "category": "production_and_sectors",
            "reliability": "high",
            "claim": "The Bank of Italy Economic Bulletin provides narrative evidence on sectoral developments in Italy.",
            "parser_hints": {
                "focus_keywords": [
                    "attività economica",
                    "produzione",
                    "industria",
                    "servizi",
                    "costruzioni",
                    "imprese",
                    "investimenti",
                    "ciclo",
                ],
                "prefer_after_markers": [
                    "L'attività economica",
                    "In Italia",
                    "Le imprese",
                    "La produzione",
                ],
                "drop_before_markers": [
                    "Bollettino economico",
                    "Indice",
                    "Copyright",
                ],
            },
            "notes": [
                "Primary narrative source for Italy's sectoral cycle.",
            ],
        }, 
        ]

    return manifest


# ---------------------------------------------------------------------
# Validation and writing
# ---------------------------------------------------------------------

def validate_manifest(manifest: List[Dict[str, Any]]) -> None:
    required = {"source_id", "source_name", "source_type", "url", "topic", "geography", "measure"}

    seen_ids = set()
    for item in manifest:
        missing = required - set(item.keys())
        if missing:
            raise ValueError(f"Manifest item missing required fields {sorted(missing)}: {item}")

        source_id = item["source_id"]
        if source_id in seen_ids:
            raise ValueError(f"Duplicate source_id found: {source_id}")
        seen_ids.add(source_id)

        source_type = item["source_type"]
        if source_type not in SUPPORTED_SOURCE_TYPES:
            raise ValueError(f"Unsupported source_type '{source_type}' in item {source_id}")

        category = item.get("category")
        if category and category not in SUPPORTED_CATEGORIES:
            raise ValueError(f"Unsupported category '{category}' in item {source_id}")


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the source manifest for the cyclical movement chapter.")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Output manifest path (default: {DEFAULT_OUTPUT})",
    )
    args = parser.parse_args()

    manifest = build_manifest()
    validate_manifest(manifest)
    write_json(args.output, manifest)

    print(f"Wrote cyclical movement source manifest to {args.output}")
    print(f"Manifest items: {len(manifest)}")


if __name__ == "__main__":
    main()
