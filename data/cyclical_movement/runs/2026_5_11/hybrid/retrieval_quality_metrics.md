# Retrieval quality metrics — hybrid

Chapter: `cyclical_movement`

## Summary

| Metric | Value |
|---|---:|
| `faithfulness_available` | True |
| `strict_rag_faithfulness_score` | 83.33 |
| `planned_context_recall` | 0.8235 |
| `available_context_recall` | 0.2456 |
| `bm25_cited_link_precision_at_5` | 0.375 |
| `bm25_alignment_at_1` | 0.1818 |
| `bm25_alignment_at_3` | 0.2727 |
| `bm25_alignment_at_5` | 0.3636 |
| `mean_best_cited_bm25_rank` | 26.82 |
| `block_coverage_score` | 80.0 |
| `keyword_coverage_score` | 90.91 |
| `answer_relevance_score` | 83.27 |
| `overall_retrieval_quality_score` | 68.35 |

## Block coverage

- Planned blocks: `domestic_demand, external_context, overview, production_and_sectors, risks_and_outlook`
- Used blocks: `domestic_demand, overview, production_and_sectors, risks_and_outlook`
- Missing blocks: `external_context`

## Keyword hits

- `GDP`
- `growth`
- `consumption`
- `investment`
- `industrial-production`
- `exports`
- `imports`
- `confidence`
- `demand`
- `services`

## BM25 paragraph diagnostics

| Paragraph | Best cited rank | Best cited score | Evidence IDs | Preview |
|---:|---:|---:|---|---|
| 3 | 6 | 16.541 | `E0041`, `E0022`, `E0004`, `E0008` | The Italian economy continues to exhibit a trajectory of moderate expansion. Based on the most recent quarterly national accounts, the acquired growth for 2026 is estimated at +0.3% . This follows a period of moderate e… |
| 4 | 54 | 0.4867 | `E0041`, `E0041` | From the supply side, recent cyclical increases in GDP have been primarily driven by the industrial sector, which recorded a growth of +0.8% . In contrast, other sectors have shown more contained growth, with agricultur… |
| 5 | 55 | 0.4867 | `E0041`, `E0041`, `E0041` | On the demand side, the composition of growth reveals a divergence between investment and consumption, with fixed gross investment showing greater vivacity compared to final consumption . The external sector has acted a… |
| 7 | 5 | 8.7852 | `E0010`, `E0007` | The dynamics of domestic demand present a mixed picture of resilience and attenuation. While consumption dynamics have benefited from income levels and the propensity to save , estimates suggest that the increase in hou… |
| 8 | 1 | 51.9168 | `E0044`, `E0044`, `E0044` | More recent data from the start of 2026 indicate a cyclical recovery in retail activity. In January 2026, retail sales increased on both a monthly and quarterly basis . This positive trend was observed across both merch… |
| 9 | 51 | 0.2434 | `E0041` | Despite this recent uptick in retail sales, the broader demand environment is characterized by the aforementioned shift toward investment, with fixed gross investment currently exhibiting more strength than final consum… |
| 13 | 2 | 25.0799 | `E0054`, `E0054`, `E0054` | Business confidence within the manufacturing sector reflects this complexity. As of March 2026, the confidence index for manufacturing rose slightly from 88.5 to 88.8 . While entrepreneurs judge the level of orders to b… |
| 15 | 47 | 0.3292 | `E0020`, `E0020` | These sentiment gains are mirrored in credit trends. The trend for loans has returned to positive territory for service firms, rising to 1.4% from -1.6% . While loan trends for manufacturing and construction remain nega… |
| 18 | 51 | 0.0 | `E0041` | The external environment presents significant headwinds for the Italian economy. Net foreign demand has contributed negatively to GDP, driven by a combination of falling exports and rising imports . |
| 19 | 22 | 2.6473 | `E0013` | A primary risk to the near-term outlook is the potential impact of trade policy. It is estimated that tariffs will subtract approximately 0.5 percentage points from overall GDP growth over the three-year period from 202… |
| 20 | 1 | 171.392 | `E0051`, `E0051` | To monitor these developments and the broader risks to price stability and economic growth, the Eurosystem and ECB staff produce macroeconomic projections . These projections cover the outlook for the euro area and the … |
