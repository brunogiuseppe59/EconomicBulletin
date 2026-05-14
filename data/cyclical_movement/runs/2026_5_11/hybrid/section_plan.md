# Section plan — cyclical_movement

- Retrieval mode: `hybrid`
- Quarter: `2026Q2`
- Target geography: `Italy`

## Summary

- **available_evidence_items**: `56`
- **selected_evidence_items**: `17`
- **backend_counts**: `{'manifest_source': 9, 'neo4j': 8}`
- **component_counts**: `{'vector': 9, 'graph': 8}`
- **block_counts**: `{'overview': 6, 'production_and_sectors': 6, 'domestic_demand': 3, 'risks_and_outlook': 1, 'external_context': 1}`

## Planned blocks

### Overall cyclical picture

Summarize the broad direction of activity, growth, and the business cycle.

- Evidence count: `6`
- Graph evidence: `5`
- Vector evidence: `1`
- Evidence IDs: `E0041, E0004, E0029, E0022, E0013, E0008`

Key graph edges:

- `E0004`: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator
- `E0029`: Bank of Italy --INDICATES--> GDP
- `E0022`: Bank of Italy --INDICATES--> GDP
- `E0013`: Bank of Italy --AFFECTS--> GDP
- `E0008`: Euro Area Business Cycle Indicator --INDICATES--> GDP

Key sources:

- `E0041`: ISTAT quarterly national accounts commentary
- `E0004`: KG edge: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator
- `E0029`: KG edge: Bank of Italy --INDICATES--> GDP
- `E0022`: KG edge: Bank of Italy --INDICATES--> GDP
- `E0013`: KG edge: Bank of Italy --AFFECTS--> GDP
- `E0008`: KG edge: Euro Area Business Cycle Indicator --INDICATES--> GDP

### Domestic demand, consumption and investment

Cover consumption, household spending, saving, investment, and demand conditions.

- Evidence count: `3`
- Graph evidence: `2`
- Vector evidence: `1`
- Evidence IDs: `E0007, E0010, E0044`

Key graph edges:

- `E0007`: Consumption --AFFECTS--> Savings
- `E0010`: Bank of Italy --AFFECTS--> Consumer Spending

Key sources:

- `E0007`: KG edge: Consumption --AFFECTS--> Savings
- `E0010`: KG edge: Bank of Italy --AFFECTS--> Consumer Spending
- `E0044`: ISTAT retail sales release

### Production and sectoral activity

Cover industrial production, services, industry, firms, and sectoral signals.

- Evidence count: `6`
- Graph evidence: `1`
- Vector evidence: `5`
- Evidence IDs: `E0054, E0056, E0020, E0053, E0055, E0043`

Key graph edges:

- `E0020`: Bank of Italy --INDICATES--> GDP

Key sources:

- `E0054`: ISTAT business confidence release
- `E0056`: Eurostat industrial production statistics
- `E0020`: KG edge: Bank of Italy --INDICATES--> GDP
- `E0053`: ISTAT consumer confidence release
- `E0055`: ISTAT industrial production release
- `E0043`: ISTAT industrial production release

### External context and trade links

Cover exports, imports, foreign demand, global conditions, and euro-area spillovers.

- Evidence count: `1`
- Graph evidence: `0`
- Vector evidence: `1`
- Evidence IDs: `E0049`

Key sources:

- `E0049`: Eurostat retail trade euro area release

### Risks and near-term outlook

Cover forecasts, risks, uncertainty, policy or external shocks affecting activity.

- Evidence count: `1`
- Graph evidence: `0`
- Vector evidence: `1`
- Evidence IDs: `E0051`

Key sources:

- `E0051`: ECB macroeconomic projections

## Selected evidence preview

- `E0041` [overview, score=25.3, backend=manifest_source, component=vector] ISTAT quarterly national accounts commentary
- `E0054` [production_and_sectors, score=21.8, backend=manifest_source, component=vector] ISTAT business confidence release
- `E0004` [overview, score=21.0, backend=neo4j, component=graph] KG edge: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator
- `E0056` [production_and_sectors, score=20.8, backend=manifest_source, component=vector] Eurostat industrial production statistics
- `E0029` [overview, score=18.0, backend=neo4j, component=graph] KG edge: Bank of Italy --INDICATES--> GDP
- `E0022` [overview, score=18.0, backend=neo4j, component=graph] KG edge: Bank of Italy --INDICATES--> GDP
- `E0020` [production_and_sectors, score=18.0, backend=neo4j, component=graph] KG edge: Bank of Italy --INDICATES--> GDP
- `E0013` [overview, score=18.0, backend=neo4j, component=graph] KG edge: Bank of Italy --AFFECTS--> GDP
- `E0008` [overview, score=18.0, backend=neo4j, component=graph] KG edge: Euro Area Business Cycle Indicator --INDICATES--> GDP
- `E0007` [domestic_demand, score=18.0, backend=neo4j, component=graph] KG edge: Consumption --AFFECTS--> Savings
- `E0053` [production_and_sectors, score=16.3, backend=manifest_source, component=vector] ISTAT consumer confidence release
- `E0055` [production_and_sectors, score=15.8, backend=manifest_source, component=vector] ISTAT industrial production release
- `E0051` [risks_and_outlook, score=15.8, backend=manifest_source, component=vector] ECB macroeconomic projections
- `E0043` [production_and_sectors, score=15.8, backend=manifest_source, component=vector] ISTAT industrial production release
- `E0010` [domestic_demand, score=15.0, backend=neo4j, component=graph] KG edge: Bank of Italy --AFFECTS--> Consumer Spending
- `E0044` [domestic_demand, score=9.8, backend=manifest_source, component=vector] ISTAT retail sales release
- `E0049` [external_context, score=8.8, backend=manifest_source, component=vector] Eurostat retail trade euro area release

## Writing constraints

- Use only evidence IDs selected in this plan.
- Do not add unsupported facts, numbers, dates, institutions, forecasts, or causal claims.
- Preserve uncertainty and qualifications from the evidence.
- For hybrid mode, use graph evidence for structure and vector/source evidence for textual grounding.
- If evidence is conflicting or weak, state the uncertainty rather than resolving it with outside knowledge.

