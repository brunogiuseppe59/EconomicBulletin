# Semantic support verification — hybrid

Chapter: `cyclical_movement`

Overall semantic status: **WARNING**

## Summary

| Metric | Value |
|---|---:|
| `paragraph_count` | 20 |
| `non_heading_paragraph_count` | 12 |
| `strict_supported_paragraphs` | 9 |
| `strict_partially_supported_paragraphs` | 2 |
| `strict_unsupported_paragraphs` | 0 |
| `strict_not_checkable_paragraphs` | 1 |
| `semantic_support_score` | 83.33 |
| `strict_rag_faithfulness_score` | 83.33 |
| `unsupported_claim_count` | 2 |
| `not_checkable_claim_count` | 3 |
| `medium_severity_paragraphs` | 2 |
| `high_severity_paragraphs` | 0 |

## Strict verdict counts

| Verdict | Count |
|---|---:|
| supported | 9 |
| partially_supported | 2 |
| unsupported | 0 |
| not_checkable | 1 |

## Paragraph-level checks

| # | Verdict | Score | Severity | Evidence IDs | Preview |
|---:|---|---:|---|---|---|
| 1 | supported | 100.00 | none |  | # Cyclical Movement |
| 2 | supported | 100.00 | none |  | ## Overall Cyclical Picture |
| 3 | supported | 100.00 | none | `E0041`, `E0022`, `E0004`, `E0008` | The Italian economy continues to exhibit a trajectory of moderate expansion. Based on the most recent quarterly national accounts, the acquired growth for 2026 is estimated at +0.3% . This follows a period of moderate expansion that was al… |
| 4 | supported | 100.00 | none | `E0041`, `E0041` | From the supply side, recent cyclical increases in GDP have been primarily driven by the industrial sector, which recorded a growth of +0.8% . In contrast, other sectors have shown more contained growth, with agriculture and services incre… |
| 5 | supported | 100.00 | none | `E0041`, `E0041`, `E0041` | On the demand side, the composition of growth reveals a divergence between investment and consumption, with fixed gross investment showing greater vivacity compared to final consumption . The external sector has acted as a drag on overall … |
| 6 | supported | 100.00 | none |  | ## Domestic Demand, Consumption, and Investment |
| 7 | supported | 100.00 | none | `E0010`, `E0007` | The dynamics of domestic demand present a mixed picture of resilience and attenuation. While consumption dynamics have benefited from income levels and the propensity to save , estimates suggest that the increase in household consumption h… |
| 8 | supported | 100.00 | none | `E0044`, `E0044`, `E0044` | More recent data from the start of 2026 indicate a cyclical recovery in retail activity. In January 2026, retail sales increased on both a monthly and quarterly basis . This positive trend was observed across both merchandise sectors, alth… |
| 9 | partially_supported | 40.00 | medium | `E0041` | Despite this recent uptick in retail sales, the broader demand environment is characterized by the aforementioned shift toward investment, with fixed gross investment currently exhibiting more strength than final consumption . [transition] |
| 10 | supported | 100.00 | none |  | ## Production and Sectoral Activity |
| 11 | not_checkable | 0.00 | medium |  | Sectoral activity is characterized by diverging signals between current production levels, credit trends, and forward-looking confidence indicators. |
| 12 | supported | 100.00 | none | `E0041`, `E0055`, `E0043`, `E0055`, `E0043`, `E0055`, `E0043` | ### Industrial Production and Manufacturing The industrial sector has provided the primary supply-side contribution to GDP growth . However, short-term data show volatility. In January 2026, seasonally adjusted industrial production decrea… |
| 13 | partially_supported | 70.00 | low | `E0054`, `E0054`, `E0054` | Business confidence within the manufacturing sector reflects this complexity. As of March 2026, the confidence index for manufacturing rose slightly from 88.5 to 88.8 . While entrepreneurs judge the level of orders to be improving, they si… |
| 14 | supported | 100.00 | none | `E0054`, `E0054` | ### Construction and Services The construction and service sectors show more consistent signs of improvement. In March 2026, the confidence index for construction rose from 103.1 to 103.6, with all components of the index showing improveme… |
| 15 | supported | 100.00 | none | `E0020`, `E0020` | These sentiment gains are mirrored in credit trends. The trend for loans has returned to positive territory for service firms, rising to 1.4% from -1.6% . While loan trends for manufacturing and construction remain negative, they have beco… |
| 16 | supported | 100.00 | none | `E0044`, `E0053`, `E0053`, `E0053` | ### Consumer Sentiment There is a notable tension between recent retail sales data and consumer sentiment. While January 2026 saw an increase in retail sales , the consumer confidence indicator fell from 97.4 to 92.6 in March 2026 . This d… |
| 17 | supported | 100.00 | none |  | ## External Context and Risks |
| 18 | supported | 100.00 | none | `E0041` | The external environment presents significant headwinds for the Italian economy. Net foreign demand has contributed negatively to GDP, driven by a combination of falling exports and rising imports . |
| 19 | supported | 100.00 | none | `E0013` | A primary risk to the near-term outlook is the potential impact of trade policy. It is estimated that tariffs will subtract approximately 0.5 percentage points from overall GDP growth over the three-year period from 2025 to 2027 . |
| 20 | supported | 100.00 | none | `E0051`, `E0051` | To monitor these developments and the broader risks to price stability and economic growth, the Eurosystem and ECB staff produce macroeconomic projections . These projections cover the outlook for the euro area and the global economy, prov… |

## Detailed findings

### Paragraph 3

Preview: The Italian economy continues to exhibit a trajectory of moderate expansion. Based on the most recent quarterly national accounts, the acquired growth for 2026 is estimated at +0.3% . This follows a period of moderate expansion that was al…

- Evidence IDs: E0041, E0022, E0004, E0008
- Verdict: **supported**
- Score: `100.00`
- Severity: `none`

Supported claims:
- The Italian economy continues to exhibit a trajectory of moderate expansion.
- Based on the most recent quarterly national accounts, the acquired growth for 2026 is estimated at +0.3%.
- This follows a period of moderate expansion that was already evident in the first quarter of 2025.
- This general direction is further supported by the €-coin indicator developed by the Bank of Italy, which continues to prefigure a modest expansion of activity for the autumn months.

Reasoning:

All claims in the paragraph are directly supported by the provided evidence. E0022 confirms the moderate expansion of the Italian GDP in the first quarter of 2025. E0041 confirms that quarterly national accounts estimate the acquired growth for 2026 at +0.3%. E0004 and E0008 confirm that the €-coin indicator developed by the Bank of Italy prefigures a modest expansion of activity for the autumn months.

### Paragraph 4

Preview: From the supply side, recent cyclical increases in GDP have been primarily driven by the industrial sector, which recorded a growth of +0.8% . In contrast, other sectors have shown more contained growth, with agriculture and services incre…

- Evidence IDs: E0041, E0041
- Verdict: **supported**
- Score: `100.00`
- Severity: `none`

Supported claims:
- From the supply side, recent cyclical increases in GDP have been primarily driven by the industrial sector
- the industrial sector recorded a growth of +0.8%
- other sectors have shown more contained growth
- agriculture increased by +0.2%
- services increased by +0.1%

Reasoning:

All claims in the paragraph are directly supported by the provided evidence E0041. The evidence explicitly states that from the supply side ('Dal lato dell’offerta'), the cyclical increase in GDP ('l’aumento congiunturale del Pil') is mainly attributable to the industrial sector ('principalmente riconducibile alla dinamica positiva del comparto industriale') with a growth of +0.8%, and that agriculture and services recorded more contained increases ('incrementi più contenuti') of +0.2% and +0.1% respectively.

### Paragraph 5

Preview: On the demand side, the composition of growth reveals a divergence between investment and consumption, with fixed gross investment showing greater vivacity compared to final consumption . The external sector has acted as a drag on overall …

- Evidence IDs: E0041, E0041, E0041
- Verdict: **supported**
- Score: `100.00`
- Severity: `none`

Supported claims:
- On the demand side, the composition of growth reveals a divergence between investment and consumption, with fixed gross investment showing greater vivacity compared to final consumption
- The external sector has acted as a drag on overall growth, as the contribution of net foreign demand has been negative, resulting from a decline in exports and an increase in imports
- Regarding the labor market, hours worked and labor units have remained stable, while per capita employee income grew by 0.5%

Reasoning:

All substantive claims in the paragraph are directly supported by the provided evidence E0041. Specifically, the evidence confirms the greater vivacity of gross fixed investment compared to final consumption, the negative contribution of net foreign demand due to falling exports and rising imports, and the stability of hours worked and labor units alongside a 0.5% increase in per capita employee income.

### Paragraph 7

Preview: The dynamics of domestic demand present a mixed picture of resilience and attenuation. While consumption dynamics have benefited from income levels and the propensity to save , estimates suggest that the increase in household consumption h…

- Evidence IDs: E0010, E0007
- Verdict: **supported**
- Score: `100.00`
- Severity: `none`

Supported claims:
- consumption dynamics have benefited from income levels and the propensity to save
- estimates suggest that the increase in household consumption had attenuated toward the end of 2024

Reasoning:

The claim that consumption dynamics benefited from income levels and the propensity to save is directly supported by E0010 ('La dinamica dei consumi ha ancora beneficiato Consumi, reddito e propensione al risparmio'). The claim that estimates suggest the increase in household consumption attenuated toward the end of 2024 is directly supported by E0007 ('Secondo nostre stime, l'aumento dei consumi... delle famiglie si sarebbe attenuato nello scorcio del 2024').

### Paragraph 8

Preview: More recent data from the start of 2026 indicate a cyclical recovery in retail activity. In January 2026, retail sales increased on both a monthly and quarterly basis . This positive trend was observed across both merchandise sectors, alth…

- Evidence IDs: E0044, E0044, E0044
- Verdict: **supported**
- Score: `100.00`
- Severity: `none`

Supported claims:
- More recent data from the start of 2026 indicate a cyclical recovery in retail activity.
- In January 2026, retail sales increased on both a monthly and quarterly basis.
- This positive trend was observed across both merchandise sectors, although the increase was more pronounced in the food sector.
- Furthermore, retail sales in January 2026 showed a positive trend compared to January of the previous year, both in terms of value and volume, with food sales again showing larger increments than non-food sales.

Reasoning:

All claims in the paragraph are directly supported by the provided evidence E0044. The evidence explicitly mentions the cyclical increase in retail sales at the start of 2026 on monthly and quarterly bases, the distribution across merchandise sectors (more pronounced in food), and the positive trend compared to January of the previous year in both value and volume, with food sales showing larger increments.

### Paragraph 9

Preview: Despite this recent uptick in retail sales, the broader demand environment is characterized by the aforementioned shift toward investment, with fixed gross investment currently exhibiting more strength than final consumption . [transition]

- Evidence IDs: E0041
- Verdict: **partially_supported**
- Score: `40.00`
- Severity: `medium`

Supported claims:
- fixed gross investment currently exhibiting more strength than final consumption

Unsupported claims:
- recent uptick in retail sales

Not-checkable claims:
- the broader demand environment is characterized by the aforementioned shift toward investment

Evidence gaps:
- Evidence E0041 does not mention retail sales or a 'shift' in the demand environment; it only describes the current relative strength of gross fixed investment compared to final consumption.

Reasoning:

The evidence E0041 directly supports the claim that gross fixed investment is stronger than final consumption ('maggiore vivacità della spesa per investimenti fissi lordi rispetto ai consumi finali'). However, the evidence contains no mention of retail sales, nor does it describe a 'shift' (a change over time), only the current state of demand.

### Paragraph 11

Preview: Sectoral activity is characterized by diverging signals between current production levels, credit trends, and forward-looking confidence indicators.

- Evidence IDs: None
- Verdict: **not_checkable**
- Score: `0.00`
- Severity: `medium`

Not-checkable claims:
- Sectoral activity is characterized by diverging signals between current production levels, credit trends, and forward-looking confidence indicators.

Evidence gaps:
- Paragraph has no cited evidence markers.

Reasoning:

No evidence markers are present, so strict RAG faithfulness cannot be checked.

### Paragraph 13

Preview: Business confidence within the manufacturing sector reflects this complexity. As of March 2026, the confidence index for manufacturing rose slightly from 88.5 to 88.8 . While entrepreneurs judge the level of orders to be improving, they si…

- Evidence IDs: E0054, E0054, E0054
- Verdict: **partially_supported**
- Score: `70.00`
- Severity: `low`

Supported claims:
- the confidence index for manufacturing rose slightly from 88.5 to 88.8
- entrepreneurs judge the level of orders to be improving
- they simultaneously expect a decrease in the level of production
- finished product inventories are judged to be decreasing

Unsupported claims:
- As of March 2026

Evidence gaps:
- The provided evidence does not mention the date 'March 2026'.

Reasoning:

The numerical values for the manufacturing confidence index (88.5 to 88.8) and the qualitative assessments regarding orders, production, and inventories are directly supported by the Italian text in E0054. However, the specific date 'March 2026' is not present in the cited evidence.

### Paragraph 15

Preview: These sentiment gains are mirrored in credit trends. The trend for loans has returned to positive territory for service firms, rising to 1.4% from -1.6% . While loan trends for manufacturing and construction remain negative, they have beco…

- Evidence IDs: E0020, E0020
- Verdict: **supported**
- Score: `100.00`
- Severity: `none`

Supported claims:
- The trend for loans has returned to positive territory for service firms, rising to 1.4% from -1.6%
- While loan trends for manufacturing and construction remain negative, they have become less so, moving to -0.5% (from -2.7%) and -0.9% (from -2.6%), respectively

Not-checkable claims:
- These sentiment gains are mirrored in credit trends

Reasoning:

All substantive data points regarding loan trends for service firms (1.4% from -1.6%), manufacturing (-0.5% from -2.7%), and construction (-0.9% from -2.6%) are explicitly supported by the evidence in E0020. The first sentence is transitional and refers to 'sentiment gains' which are not present in the provided evidence, but according to the rules, purely transitional text is not penalized.

### Paragraph 18

Preview: The external environment presents significant headwinds for the Italian economy. Net foreign demand has contributed negatively to GDP, driven by a combination of falling exports and rising imports .

- Evidence IDs: E0041
- Verdict: **supported**
- Score: `100.00`
- Severity: `none`

Supported claims:
- The external environment presents significant headwinds for the Italian economy.
- Net foreign demand has contributed negatively to GDP, driven by a combination of falling exports and rising imports.

Reasoning:

The cited evidence E0041 explicitly states that the contribution of net foreign demand is negative ('Il contributo della domanda estera netta è negativo') and that this is the result of a decrease in exports and an increase in imports ('risultato di un calo delle esportazioni e di un aumento delle importazioni'). This directly supports the factual claims in the paragraph and the summary characterization of the external environment as presenting headwinds.

### Paragraph 19

Preview: A primary risk to the near-term outlook is the potential impact of trade policy. It is estimated that tariffs will subtract approximately 0.5 percentage points from overall GDP growth over the three-year period from 2025 to 2027 .

- Evidence IDs: E0013
- Verdict: **supported**
- Score: `100.00`
- Severity: `none`

Supported claims:
- A primary risk to the near-term outlook is the potential impact of trade policy.
- It is estimated that tariffs will subtract approximately 0.5 percentage points from overall GDP growth over the three-year period from 2025 to 2027.

Reasoning:

The second claim is directly supported by the text in E0013 ('si valuta che i dazi sottrarranno alla crescita del PIL complessivamente circa 0,5 punti percentuali nel triennio 2025-27'), which matches the numbers (0.5 percentage points), the timeframe (2025-2027), and the causal effect (tariffs subtracting from GDP growth). The first claim is supported by the combination of this negative GDP impact and the statement in supporting_chunk_1 that uncertainty regarding trade policies ('incertezza sulle politiche commerciali') remains at levels 'well above the historical average' ('ben superiori alla media storica'), justifying the characterization of trade policy as a risk to the outlook.

### Paragraph 20

Preview: To monitor these developments and the broader risks to price stability and economic growth, the Eurosystem and ECB staff produce macroeconomic projections . These projections cover the outlook for the euro area and the global economy, prov…

- Evidence IDs: E0051, E0051
- Verdict: **supported**
- Score: `100.00`
- Severity: `none`

Supported claims:
- the Eurosystem and ECB staff produce macroeconomic projections
- These projections cover the outlook for the euro area and the global economy
- the projections provide context for assessing risks to growth, inflation, wages, and unemployment
- the projections are used to monitor developments and risks to price stability and economic growth

Reasoning:

All substantive claims in the paragraph are directly supported by evidence E0051. The evidence explicitly states that Eurosystem and ECB staff produce macroeconomic projections covering the euro area and the wider global economy. It further specifies that these projections include information on economic growth, inflation, wages, and unemployment, and that they contribute to the assessment of economic developments and risks to price stability.

