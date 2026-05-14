#!/usr/bin/env python3
"""
Build the source manifest for the 'Price developments' chapter.

Design choices:
- keep the same broad manifest architecture used for cyclical_movement;
- keep the file chapter-local to make troubleshooting easier;
- use explicit source_id values with a price-specific prefix;
- group sources by paragraph/category so downstream planning has richer signals;
- rely mainly on high-reliability institutional sources:
  ISTAT, Bank of Italy, Eurostat, ECB, European Commission, OECD and IMF;
- include parser_hints so generic HTML extraction can focus on relevant text
  and reduce boilerplate.

Suggested paragraph mapping:
- p1 headline inflation:
  price_01, price_02, price_03, price_04

- p2 core inflation, goods and services:
  price_05, price_06, price_07, price_08

- p3 energy, food and regulated/administered price components:
  price_09, price_10, price_11, price_12

- p4 wages, costs, margins and inflation expectations:
  price_13, price_14, price_15, price_16

- p5 outlook, forecasts and risks:
  price_17, price_18, price_19, price_20, price_21, price_22

The manifest is generated into:
  chapters/price_developments/config/source_manifest.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List


# ---------------------------------------------------------------------
# Chapter-local metadata and default paths
# ---------------------------------------------------------------------

CHAPTER_ID = "price_developments"

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT = BASE_DIR / "config" / "source_manifest.json"


# ---------------------------------------------------------------------
# Source URLs
#
# These are mostly landing/archive pages rather than single release pages.
# That is intentional: the collector can use parser_hints to extract the
# relevant current or recent page content. If you later identify stable
# release-specific URLs, you can replace these constants.
# ---------------------------------------------------------------------

URL_ISTAT_CONSUMER_PRICES_ARCHIVE = "https://www.istat.it/it/archivio/prezzi-al-consumo"
URL_ISTAT_CONSUMER_PRICES_SEARCH = "https://www.istat.it/comunicato-stampa/prezzi-al-consumo-dicembre-2025/"
URL_ISTAT_PRODUCER_PRICES_ARCHIVE = "https://www.istat.it/it/archivio/prezzi+alla+produzione"
URL_ISTAT_WAGES_ARCHIVE = "https://www.istat.it/it/archivio/retribuzioni"
URL_ISTAT_CONTRACTUAL_WAGES_ARCHIVE = "https://www.istat.it/it/archivio/retribuzioni+contrattuali"

URL_BANKITALIA_ECONOMIC_BULLETIN = "https://www.bancaditalia.it/pubblicazioni/bollettino-economico/"
URL_BANKITALIA_PROJECTIONS = "https://www.bancaditalia.it/pubblicazioni/proiezioni-macroeconomiche/index.html?com.dotmarketing.htmlpage.language=1"
URL_BANKITALIA_STATISTICS = "https://www.bancaditalia.it/statistiche/"

URL_EUROSTAT_HICP_OVERVIEW = "https://ec.europa.eu/eurostat/web/hicp"
URL_EUROSTAT_INFLATION_EURO_AREA = "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Inflation_in_the_euro_area"
URL_EUROSTAT_ENERGY_PRICES = "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Electricity_price_statistics"
URL_EUROSTAT_FOOD_PRICES = "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Food_price_monitoring_tool"

URL_ECB_HICP_DASHBOARD = "https://www.ecb.europa.eu/stats/macroeconomic_and_sectoral/hicp/html/index.en.html"
URL_ECB_ECONOMIC_BULLETIN = "https://www.ecb.europa.eu/pub/economic-bulletin/html/index.en.html"
URL_ECB_PROJECTIONS = "https://www.ecb.europa.eu/press/projections/html/index.en.html"
URL_ECB_INFLATION_EXPLAINER = "https://www.ecb.europa.eu/ecb/educational/explainers/tell-me-more/html/what_is_inflation.en.html"

URL_ECFIN_FORECAST = "https://economy-finance.ec.europa.eu/economic-forecast-and-surveys/economic-forecasts_en"
URL_ECFIN_BUSINESS_CONSUMER_SURVEYS = "https://economy-finance.ec.europa.eu/economic-forecast-and-surveys/business-and-consumer-surveys_en"

URL_OECD_ECONOMIC_OUTLOOK = "https://www.oecd.org/en/publications/oecd-economic-outlook_16097408.html"
URL_IMF_WEO = "https://www.imf.org/en/Publications/WEO"


# ---------------------------------------------------------------------
# Manifest builder
# ---------------------------------------------------------------------

def build_manifest() -> List[Dict[str, Any]]:
    """
    Build the price-developments source manifest.

    The schema intentionally mirrors the existing cyclical_movement manifest:
    source_id, source_name, source_type, url, topic, geography, measure,
    category, reliability, claim, parser_hints, notes.

    The category field is the main bridge to planning.
    """

    manifest: List[Dict[str, Any]] = [
        # =============================================================
        # p1 — Headline inflation
        # =============================================================
        {
            "source_id": "price_01",
            "source_name": "ISTAT consumer prices archive",
            "source_type": "generic_html",
            "url": URL_ISTAT_CONSUMER_PRICES_ARCHIVE,
            "paragraph_id": "p1",
            "topic": "price_developments",
            "geography": "Italy",
            "measure": "consumer_price_inflation",
            "category": "headline_inflation",
            "reliability": "high",
            "claim": "ISTAT consumer price releases provide official evidence on headline inflation in Italy.",
            "parser_hints": {
                "focus_keywords": [
                    "prezzi al consumo",
                    "inflazione",
                    "NIC",
                    "IPCA",
                    "indice nazionale",
                    "indice armonizzato",
                    "variazione congiunturale",
                    "variazione tendenziale",
                    "stima preliminare",
                    "dati definitivi",
                ],
                "prefer_after_markers": [
                    "Nel mese",
                    "Secondo le stime",
                    "L'inflazione",
                    "I prezzi al consumo",
                    "L'indice nazionale dei prezzi al consumo",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                    "Condividi",
                    "Tag:",
                ],
            },
            "notes": [
                "Primary p1 source for Italy headline inflation.",
                "Use for current NIC/IPCA inflation readings and broad inflation direction.",
            ],
        },
        {
            "source_id": "price_02",
            "source_name": "ISTAT consumer prices release example",
            "source_type": "generic_html",
            "url": URL_ISTAT_CONSUMER_PRICES_SEARCH,
            "paragraph_id": "p1",
            "topic": "price_developments",
            "geography": "Italy",
            "measure": "consumer_price_release_commentary",
            "category": "headline_inflation",
            "reliability": "high",
            "claim": "ISTAT consumer price releases provide official commentary on recent inflation dynamics in Italy.",
            "parser_hints": {
                "focus_keywords": [
                    "prezzi al consumo",
                    "inflazione",
                    "NIC",
                    "IPCA",
                    "beni energetici",
                    "beni alimentari",
                    "servizi",
                    "carrello della spesa",
                ],
                "prefer_after_markers": [
                    "Nel mese",
                    "L'indice",
                    "L'inflazione",
                    "La dinamica",
                    "Il rallentamento",
                    "L'accelerazione",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Condividi",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Useful as a concrete current-release source if archive extraction is too broad.",
            ],
        },
        {
            "source_id": "price_03",
            "source_name": "Eurostat HICP overview",
            "source_type": "generic_html",
            "url": URL_EUROSTAT_HICP_OVERVIEW,
            "paragraph_id": "p1",
            "topic": "price_developments",
            "geography": "Euro area",
            "measure": "hicp_inflation",
            "category": "headline_inflation",
            "reliability": "high",
            "claim": "Eurostat HICP data provide harmonised inflation evidence comparable across EU countries.",
            "parser_hints": {
                "focus_keywords": [
                    "HICP",
                    "harmonised index of consumer prices",
                    "inflation",
                    "euro area",
                    "consumer prices",
                    "comparable across countries",
                    "Member States",
                ],
                "prefer_after_markers": [
                    "Overview",
                    "Harmonised Indices of Consumer Prices",
                    "Which information can I find here",
                ],
                "drop_before_markers": [
                    "Navigation",
                    "Database",
                    "Visualisations",
                    "Publications",
                    "Rate this page",
                    "Subscribe",
                ],
            },
            "notes": [
                "Use for euro-area comparison and definition of harmonised inflation.",
            ],
        },
        {
            "source_id": "price_04",
            "source_name": "ECB HICP inflation dashboard",
            "source_type": "generic_html",
            "url": URL_ECB_HICP_DASHBOARD,
            "paragraph_id": "p1",
            "topic": "price_developments",
            "geography": "Euro area",
            "measure": "euro_area_hicp_inflation",
            "category": "headline_inflation",
            "reliability": "high",
            "claim": "ECB HICP resources provide euro-area inflation context and component data.",
            "parser_hints": {
                "focus_keywords": [
                    "HICP",
                    "inflation",
                    "euro area",
                    "EU",
                    "Member States",
                    "consumption categories",
                    "consumer prices",
                ],
                "prefer_after_markers": [
                    "HICP",
                    "Inflation",
                    "We publish",
                    "consumer prices",
                ],
                "drop_before_markers": [
                    "Navigation",
                    "Related topics",
                    "Copyright",
                    "Social media",
                ],
            },
            "notes": [
                "Use for euro-area inflation framing, not as Italy-specific evidence.",
            ],
        },

        # =============================================================
        # p2 — Core inflation, goods and services
        # =============================================================
        {
            "source_id": "price_05",
            "source_name": "ISTAT consumer prices — core components",
            "source_type": "generic_html",
            "url": URL_ISTAT_CONSUMER_PRICES_ARCHIVE,
            "paragraph_id": "p2",
            "topic": "underlying_price_pressures",
            "geography": "Italy",
            "measure": "core_inflation_components",
            "category": "core_inflation",
            "reliability": "high",
            "claim": "ISTAT consumer price releases provide evidence on underlying inflation components, including goods and services.",
            "parser_hints": {
                "focus_keywords": [
                    "inflazione di fondo",
                    "al netto degli energetici",
                    "al netto degli alimentari freschi",
                    "beni",
                    "servizi",
                    "servizi relativi ai trasporti",
                    "servizi ricreativi",
                    "beni industriali non energetici",
                ],
                "prefer_after_markers": [
                    "L'inflazione di fondo",
                    "Al netto",
                    "I prezzi dei beni",
                    "I prezzi dei servizi",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Primary source for Italy-specific core inflation and components.",
            ],
        },
        {
            "source_id": "price_06",
            "source_name": "Eurostat inflation in the euro area",
            "source_type": "generic_html",
            "url": URL_EUROSTAT_INFLATION_EURO_AREA,
            "paragraph_id": "p2",
            "topic": "underlying_price_pressures",
            "geography": "Euro area",
            "measure": "euro_area_inflation_components",
            "category": "core_inflation",
            "reliability": "high",
            "claim": "Eurostat provides euro-area inflation component evidence for comparison.",
            "parser_hints": {
                "focus_keywords": [
                    "annual inflation",
                    "main components",
                    "services",
                    "non-energy industrial goods",
                    "food",
                    "energy",
                    "euro area",
                    "HICP",
                ],
                "prefer_after_markers": [
                    "Euro area annual inflation",
                    "Main components",
                    "Recent developments",
                ],
                "drop_before_markers": [
                    "Contents",
                    "Rate this page",
                    "Subscribe",
                    "Navigation",
                ],
            },
            "notes": [
                "Use for euro-area comparison of components.",
            ],
        },
        {
            "source_id": "price_07",
            "source_name": "ECB Economic Bulletin price pressure discussion",
            "source_type": "generic_html",
            "url": URL_ECB_ECONOMIC_BULLETIN,
            "paragraph_id": "p2",
            "topic": "underlying_price_pressures",
            "geography": "Euro area",
            "measure": "underlying_inflation_commentary",
            "category": "core_inflation",
            "reliability": "high",
            "claim": "The ECB Economic Bulletin provides institutional discussion of underlying inflation and price pressures.",
            "parser_hints": {
                "focus_keywords": [
                    "underlying inflation",
                    "domestic inflation",
                    "services inflation",
                    "goods inflation",
                    "price pressures",
                    "wage growth",
                    "profit margins",
                    "euro area",
                ],
                "prefer_after_markers": [
                    "Prices and costs",
                    "Inflation",
                    "Underlying inflation",
                    "Domestic inflation",
                ],
                "drop_before_markers": [
                    "Contents",
                    "Boxes",
                    "Statistics",
                    "Copyright",
                ],
            },
            "notes": [
                "Use for euro-area price pressure context.",
            ],
        },
        {
            "source_id": "price_08",
            "source_name": "Bank of Italy Economic Bulletin inflation discussion",
            "source_type": "generic_html",
            "url": URL_BANKITALIA_ECONOMIC_BULLETIN,
            "paragraph_id": "p2",
            "topic": "underlying_price_pressures",
            "geography": "Italy",
            "measure": "italy_inflation_commentary",
            "category": "core_inflation",
            "reliability": "high",
            "claim": "The Bank of Italy Economic Bulletin provides narrative evidence on Italy's price developments.",
            "parser_hints": {
                "focus_keywords": [
                    "inflazione",
                    "prezzi al consumo",
                    "inflazione di fondo",
                    "beni energetici",
                    "beni alimentari",
                    "servizi",
                    "pressioni interne",
                    "costi",
                ],
                "prefer_after_markers": [
                    "L'inflazione",
                    "I prezzi",
                    "In Italia",
                    "Le pressioni",
                ],
                "drop_before_markers": [
                    "Bollettino economico",
                    "Indice",
                    "Copyright",
                ],
            },
            "notes": [
                "Primary narrative source for Italy price developments.",
            ],
        },

        # =============================================================
        # p3 — Energy, food and volatile components
        # =============================================================
        {
            "source_id": "price_09",
            "source_name": "ISTAT consumer prices — energy and food components",
            "source_type": "generic_html",
            "url": URL_ISTAT_CONSUMER_PRICES_ARCHIVE,
            "paragraph_id": "p3",
            "topic": "volatile_price_components",
            "geography": "Italy",
            "measure": "energy_food_inflation",
            "category": "energy_food_prices",
            "reliability": "high",
            "claim": "ISTAT consumer price releases provide evidence on energy, food and other volatile inflation components.",
            "parser_hints": {
                "focus_keywords": [
                    "beni energetici",
                    "energia",
                    "beni alimentari",
                    "alimentari freschi",
                    "alimentari lavorati",
                    "carrello della spesa",
                    "beni regolamentati",
                    "beni non regolamentati",
                ],
                "prefer_after_markers": [
                    "I prezzi dei beni energetici",
                    "I prezzi dei beni alimentari",
                    "Il carrello della spesa",
                    "Tra le componenti",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Core source for energy and food inflation in Italy.",
            ],
        },
        {
            "source_id": "price_10",
            "source_name": "Eurostat energy price statistics",
            "source_type": "generic_html",
            "url": URL_EUROSTAT_ENERGY_PRICES,
            "paragraph_id": "p3",
            "topic": "volatile_price_components",
            "geography": "Euro area",
            "measure": "energy_price_context",
            "category": "energy_prices",
            "reliability": "high",
            "claim": "Eurostat energy price statistics provide European context for energy price dynamics.",
            "parser_hints": {
                "focus_keywords": [
                    "electricity prices",
                    "energy prices",
                    "households",
                    "euro area",
                    "natural gas",
                    "consumer prices",
                    "taxes",
                    "network costs",
                ],
                "prefer_after_markers": [
                    "Electricity prices",
                    "Household consumers",
                    "Energy prices",
                    "Recent developments",
                ],
                "drop_before_markers": [
                    "Contents",
                    "Rate this page",
                    "Subscribe",
                    "Navigation",
                ],
            },
            "notes": [
                "Use for external energy-price background; avoid overstating Italy-specific claims.",
            ],
        },
        {
            "source_id": "price_11",
            "source_name": "Eurostat food price monitoring",
            "source_type": "generic_html",
            "url": URL_EUROSTAT_FOOD_PRICES,
            "paragraph_id": "p3",
            "topic": "volatile_price_components",
            "geography": "Euro area",
            "measure": "food_price_context",
            "category": "food_prices",
            "reliability": "high",
            "claim": "Eurostat food price resources provide European context on food-price pressures.",
            "parser_hints": {
                "focus_keywords": [
                    "food prices",
                    "food price",
                    "agricultural prices",
                    "consumer prices",
                    "euro area",
                    "inflation",
                ],
                "prefer_after_markers": [
                    "Food price",
                    "Monitoring",
                    "Consumer prices",
                    "Recent developments",
                ],
                "drop_before_markers": [
                    "Contents",
                    "Rate this page",
                    "Subscribe",
                    "Navigation",
                ],
            },
            "notes": [
                "Use for food price background and comparison.",
            ],
        },
        {
            "source_id": "price_12",
            "source_name": "ECB inflation explainer",
            "source_type": "generic_html",
            "url": URL_ECB_INFLATION_EXPLAINER,
            "paragraph_id": "p3",
            "topic": "inflation_components_context",
            "geography": "Euro area",
            "measure": "inflation_conceptual_context",
            "category": "energy_food_prices",
            "reliability": "high",
            "claim": "ECB explainers provide conceptual context for inflation drivers and measurement.",
            "parser_hints": {
                "focus_keywords": [
                    "inflation",
                    "prices",
                    "energy",
                    "food",
                    "consumer prices",
                    "cost of living",
                    "price stability",
                ],
                "prefer_after_markers": [
                    "What is inflation",
                    "How is inflation measured",
                    "Prices",
                ],
                "drop_before_markers": [
                    "Navigation",
                    "Related topics",
                    "Copyright",
                ],
            },
            "notes": [
                "Use sparingly for conceptual framing, not for current-period claims.",
            ],
        },

        # =============================================================
        # p4 — Wages, costs, margins and expectations
        # =============================================================
        {
            "source_id": "price_13",
            "source_name": "ISTAT contractual wages archive",
            "source_type": "generic_html",
            "url": URL_ISTAT_CONTRACTUAL_WAGES_ARCHIVE,
            "paragraph_id": "p4",
            "topic": "wages_costs_margins",
            "geography": "Italy",
            "measure": "contractual_wages",
            "category": "wages_costs",
            "reliability": "high",
            "claim": "ISTAT wage releases provide evidence on labour cost pressures relevant to inflation.",
            "parser_hints": {
                "focus_keywords": [
                    "retribuzioni contrattuali",
                    "contratti",
                    "salari",
                    "costo del lavoro",
                    "variazione tendenziale",
                    "variazione congiunturale",
                ],
                "prefer_after_markers": [
                    "Nel mese",
                    "L'indice",
                    "Le retribuzioni",
                    "La crescita",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Use for wage-cost context in inflation discussion.",
            ],
        },
        {
            "source_id": "price_14",
            "source_name": "ISTAT producer prices archive",
            "source_type": "generic_html",
            "url": URL_ISTAT_PRODUCER_PRICES_ARCHIVE,
            "paragraph_id": "p4",
            "topic": "wages_costs_margins",
            "geography": "Italy",
            "measure": "producer_prices",
            "category": "producer_prices",
            "reliability": "high",
            "claim": "Producer prices provide evidence on upstream cost pressures.",
            "parser_hints": {
                "focus_keywords": [
                    "prezzi alla produzione",
                    "industria",
                    "mercato interno",
                    "beni intermedi",
                    "energia",
                    "beni di consumo",
                    "variazione tendenziale",
                    "variazione congiunturale",
                ],
                "prefer_after_markers": [
                    "Nel mese",
                    "I prezzi alla produzione",
                    "Sul mercato interno",
                    "L'indice",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Link utili",
                ],
            },
            "notes": [
                "Use for upstream cost and margin context.",
            ],
        },
        {
            "source_id": "price_15",
            "source_name": "ECB Economic Bulletin wages and costs",
            "source_type": "generic_html",
            "url": URL_ECB_ECONOMIC_BULLETIN,
            "paragraph_id": "p4",
            "topic": "wages_costs_margins",
            "geography": "Euro area",
            "measure": "wages_costs_margins_commentary",
            "category": "wages_costs",
            "reliability": "high",
            "claim": "ECB Economic Bulletin analysis provides euro-area evidence on wages, costs and margins.",
            "parser_hints": {
                "focus_keywords": [
                    "wage growth",
                    "labour costs",
                    "unit labour costs",
                    "profit margins",
                    "domestic inflation",
                    "services inflation",
                    "price pressures",
                ],
                "prefer_after_markers": [
                    "Prices and costs",
                    "Wages",
                    "Labour costs",
                    "Domestic inflation",
                ],
                "drop_before_markers": [
                    "Contents",
                    "Boxes",
                    "Statistics",
                    "Copyright",
                ],
            },
            "notes": [
                "Use for euro-area cost pressure framing.",
            ],
        },
        {
            "source_id": "price_16",
            "source_name": "European Commission business and consumer surveys",
            "source_type": "generic_html",
            "url": URL_ECFIN_BUSINESS_CONSUMER_SURVEYS,
            "paragraph_id": "p4",
            "topic": "inflation_expectations",
            "geography": "Italy and euro area",
            "measure": "price_expectations_surveys",
            "category": "inflation_expectations",
            "reliability": "high",
            "claim": "European Commission surveys provide evidence on price expectations among firms and consumers.",
            "parser_hints": {
                "focus_keywords": [
                    "price expectations",
                    "selling price expectations",
                    "consumer expectations",
                    "business surveys",
                    "inflation expectations",
                    "Italy",
                    "euro area",
                ],
                "prefer_after_markers": [
                    "Business and consumer surveys",
                    "Price expectations",
                    "Selling price expectations",
                ],
                "drop_before_markers": [
                    "Subscribe",
                    "Facebook",
                    "LinkedIn",
                    "This site is managed",
                    "Related links",
                ],
            },
            "notes": [
                "Use for expectations and survey-based price pressure evidence.",
            ],
        },

        # =============================================================
        # p5 — Outlook, forecasts and risks
        # =============================================================
        {
            "source_id": "price_17",
            "source_name": "Bank of Italy macroeconomic projections",
            "source_type": "generic_html",
            "url": URL_BANKITALIA_PROJECTIONS,
            "paragraph_id": "p5",
            "topic": "inflation_outlook",
            "geography": "Italy",
            "measure": "italy_inflation_projection",
            "category": "forecast_context",
            "reliability": "high",
            "claim": "Bank of Italy macroeconomic projections provide Italy-specific inflation outlook context.",
            "parser_hints": {
                "focus_keywords": [
                    "inflazione",
                    "IPCA",
                    "prezzi",
                    "proiezioni",
                    "scenario",
                    "rischi",
                    "energia",
                    "salari",
                    "costi",
                ],
                "prefer_after_markers": [
                    "Le proiezioni",
                    "Secondo le proiezioni",
                    "L'inflazione",
                    "I prezzi",
                    "Lo scenario",
                ],
                "drop_before_markers": [
                    "Comunicato stampa",
                    "Contatti",
                    "Copyright",
                ],
            },
            "notes": [
                "Primary Italy-specific source for inflation outlook.",
            ],
        },
        {
            "source_id": "price_18",
            "source_name": "ECB macroeconomic projections",
            "source_type": "generic_html",
            "url": URL_ECB_PROJECTIONS,
            "paragraph_id": "p5",
            "topic": "inflation_outlook",
            "geography": "Euro area",
            "measure": "euro_area_inflation_projection",
            "category": "forecast_context",
            "reliability": "high",
            "claim": "ECB projections provide euro-area inflation outlook and risk context.",
            "parser_hints": {
                "focus_keywords": [
                    "inflation",
                    "HICP inflation",
                    "core inflation",
                    "energy inflation",
                    "food inflation",
                    "wages",
                    "risks",
                    "projections",
                    "euro area",
                ],
                "prefer_after_markers": [
                    "Inflation outlook",
                    "HICP inflation",
                    "Projections",
                    "Risks",
                ],
                "drop_before_markers": [
                    "Contents",
                    "Copyright",
                    "Related topics",
                ],
            },
            "notes": [
                "Use for euro-area forecast context.",
            ],
        },
        {
            "source_id": "price_19",
            "source_name": "European Commission economic forecast",
            "source_type": "generic_html",
            "url": URL_ECFIN_FORECAST,
            "paragraph_id": "p5",
            "topic": "inflation_outlook",
            "geography": "Italy and euro area",
            "measure": "inflation_forecast_and_risks",
            "category": "forecast_context",
            "reliability": "high",
            "claim": "European Commission forecasts provide institutional inflation outlook and risk context.",
            "parser_hints": {
                "focus_keywords": [
                    "Italy",
                    "inflation",
                    "HICP",
                    "forecast",
                    "prices",
                    "energy",
                    "wages",
                    "risks",
                    "euro area",
                ],
                "prefer_after_markers": [
                    "Italy",
                    "Economic forecast",
                    "Inflation",
                    "HICP",
                    "Risks",
                ],
                "drop_before_markers": [
                    "Subscribe",
                    "Facebook",
                    "LinkedIn",
                    "This site is managed",
                    "Related links",
                ],
            },
            "notes": [
                "Useful for near-term inflation outlook and institutional risk framing.",
            ],
        },
        {
            "source_id": "price_20",
            "source_name": "OECD Economic Outlook inflation context",
            "source_type": "generic_html",
            "url": URL_OECD_ECONOMIC_OUTLOOK,
            "paragraph_id": "p5",
            "topic": "inflation_outlook",
            "geography": "International",
            "measure": "international_inflation_outlook",
            "category": "risks_and_outlook",
            "reliability": "high",
            "claim": "OECD outlook provides international inflation and macroeconomic risk context.",
            "parser_hints": {
                "focus_keywords": [
                    "inflation",
                    "prices",
                    "wages",
                    "monetary policy",
                    "risks",
                    "energy prices",
                    "food prices",
                    "global growth",
                    "euro area",
                    "Italy",
                ],
                "prefer_after_markers": [
                    "Economic Outlook",
                    "Inflation",
                    "Risks",
                    "Outlook",
                ],
                "drop_before_markers": [
                    "Subscribe",
                    "Publications",
                    "Related content",
                    "Social media",
                ],
            },
            "notes": [
                "Use only for global and external risk context.",
            ],
        },
        {
            "source_id": "price_21",
            "source_name": "IMF World Economic Outlook inflation risks",
            "source_type": "generic_html",
            "url": URL_IMF_WEO,
            "paragraph_id": "p5",
            "topic": "inflation_outlook",
            "geography": "International",
            "measure": "global_inflation_risks",
            "category": "risks_and_outlook",
            "reliability": "high",
            "claim": "IMF WEO provides global inflation and macroeconomic risk context.",
            "parser_hints": {
                "focus_keywords": [
                    "inflation",
                    "disinflation",
                    "risks",
                    "monetary policy",
                    "energy prices",
                    "commodity prices",
                    "global growth",
                    "advanced economies",
                    "euro area",
                ],
                "prefer_after_markers": [
                    "World Economic Outlook",
                    "Inflation",
                    "Risks",
                    "Outlook",
                ],
                "drop_before_markers": [
                    "Subscribe",
                    "Related Links",
                    "Social Media",
                    "Email notification",
                ],
            },
            "notes": [
                "Use for global risk framing only.",
            ],
        },
        {
            "source_id": "price_22",
            "source_name": "Bank of Italy Economic Bulletin inflation outlook narrative",
            "source_type": "generic_html",
            "url": URL_BANKITALIA_ECONOMIC_BULLETIN,
            "paragraph_id": "p5",
            "topic": "inflation_outlook",
            "geography": "Italy",
            "measure": "italy_inflation_outlook_commentary",
            "category": "risks_and_outlook",
            "reliability": "high",
            "claim": "The Bank of Italy Economic Bulletin provides narrative context on inflation outlook and risks for Italy.",
            "parser_hints": {
                "focus_keywords": [
                    "inflazione",
                    "prezzi",
                    "prospettive",
                    "rischi",
                    "energia",
                    "salari",
                    "costi",
                    "aspettative",
                    "politica monetaria",
                ],
                "prefer_after_markers": [
                    "L'inflazione",
                    "Le prospettive",
                    "I rischi",
                    "In Italia",
                ],
                "drop_before_markers": [
                    "Bollettino economico",
                    "Indice",
                    "Copyright",
                ],
            },
            "notes": [
                "Use for final outlook/risk paragraph if supported by current bulletin evidence.",
            ],
        },
    ]

    return manifest


# ---------------------------------------------------------------------
# Validation and writing
# ---------------------------------------------------------------------

def validate_manifest(manifest: List[Dict[str, Any]]) -> None:
    """
    Lightweight validation to catch common mistakes before writing JSON.
    """

    required_keys = {
        "source_id",
        "source_name",
        "source_type",
        "url",
        "topic",
        "geography",
        "measure",
        "category",
        "reliability",
        "claim",
        "parser_hints",
        "notes",
    }

    seen_ids = set()

    for i, item in enumerate(manifest, start=1):
        missing = required_keys - set(item.keys())
        if missing:
            raise ValueError(
                f"Manifest item {i} is missing required keys: {sorted(missing)}"
            )

        source_id = item["source_id"]

        if source_id in seen_ids:
            raise ValueError(f"Duplicate source_id found: {source_id}")

        seen_ids.add(source_id)

        parser_hints = item.get("parser_hints")
        if not isinstance(parser_hints, dict):
            raise ValueError(f"{source_id}: parser_hints must be a dictionary")

        for hint_key in ("focus_keywords", "prefer_after_markers", "drop_before_markers"):
            if hint_key not in parser_hints:
                raise ValueError(f"{source_id}: parser_hints missing {hint_key}")

            if not isinstance(parser_hints[hint_key], list):
                raise ValueError(f"{source_id}: parser_hints.{hint_key} must be a list")


def write_manifest(manifest: List[Dict[str, Any]], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build source manifest for the price_developments chapter."
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Output path. Default: {DEFAULT_OUTPUT}",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    manifest = build_manifest()
    validate_manifest(manifest)
    write_manifest(manifest, args.output)

    print(f"Wrote {len(manifest)} manifest items to {args.output}")


if __name__ == "__main__":
    main()
