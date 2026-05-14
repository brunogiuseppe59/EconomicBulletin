# Section plan — cyclical_movement

- Retrieval mode: `graph`
- Quarter: `2026Q2`
- Target geography: `Italy`

## Summary

- **available_evidence_items**: `39`
- **selected_evidence_items**: `9`
- **backend_counts**: `{'neo4j': 9}`
- **component_counts**: `{'graph': 9}`
- **block_counts**: `{'overview': 6, 'production_and_sectors': 1, 'domestic_demand': 2}`

## Planned blocks

### Overall cyclical picture

Summarize the broad direction of activity, growth, and the business cycle.

- Evidence count: `6`
- Graph evidence: `6`
- Vector evidence: `0`
- Evidence IDs: `E0004, E0029, E0022, E0013, E0008, E0001`

Key graph edges:

- `E0004`: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator
- `E0029`: Bank of Italy --INDICATES--> GDP
- `E0022`: Bank of Italy --INDICATES--> GDP
- `E0013`: Bank of Italy --AFFECTS--> GDP
- `E0008`: Euro Area Business Cycle Indicator --INDICATES--> GDP
- `E0001`: Bank of Italy --INDICATES--> Growth

Key sources:

- `E0004`: KG edge: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator
- `E0029`: KG edge: Bank of Italy --INDICATES--> GDP
- `E0022`: KG edge: Bank of Italy --INDICATES--> GDP
- `E0013`: KG edge: Bank of Italy --AFFECTS--> GDP
- `E0008`: KG edge: Euro Area Business Cycle Indicator --INDICATES--> GDP
- `E0001`: KG edge: Bank of Italy --INDICATES--> Growth

### Domestic demand, consumption and investment

Cover consumption, household spending, saving, investment, and demand conditions.

- Evidence count: `2`
- Graph evidence: `2`
- Vector evidence: `0`
- Evidence IDs: `E0007, E0010`

Key graph edges:

- `E0007`: Consumption --AFFECTS--> Savings
- `E0010`: Bank of Italy --AFFECTS--> Consumer Spending

Key sources:

- `E0007`: KG edge: Consumption --AFFECTS--> Savings
- `E0010`: KG edge: Bank of Italy --AFFECTS--> Consumer Spending

### Production and sectoral activity

Cover industrial production, services, industry, firms, and sectoral signals.

- Evidence count: `1`
- Graph evidence: `1`
- Vector evidence: `0`
- Evidence IDs: `E0020`

Key graph edges:

- `E0020`: Bank of Italy --INDICATES--> GDP

Key sources:

- `E0020`: KG edge: Bank of Italy --INDICATES--> GDP

### External context and trade links

Cover exports, imports, foreign demand, global conditions, and euro-area spillovers.

- Evidence count: `0`
- Graph evidence: `0`
- Vector evidence: `0`
- Evidence IDs: ``

### Risks and near-term outlook

Cover forecasts, risks, uncertainty, policy or external shocks affecting activity.

- Evidence count: `0`
- Graph evidence: `0`
- Vector evidence: `0`
- Evidence IDs: ``

## Selected evidence preview

- `E0004` [overview, score=20.0, backend=neo4j, component=None] KG edge: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator
- `E0029` [overview, score=17.0, backend=neo4j, component=None] KG edge: Bank of Italy --INDICATES--> GDP
- `E0022` [overview, score=17.0, backend=neo4j, component=None] KG edge: Bank of Italy --INDICATES--> GDP
- `E0020` [production_and_sectors, score=17.0, backend=neo4j, component=None] KG edge: Bank of Italy --INDICATES--> GDP
- `E0013` [overview, score=17.0, backend=neo4j, component=None] KG edge: Bank of Italy --AFFECTS--> GDP
- `E0008` [overview, score=17.0, backend=neo4j, component=None] KG edge: Euro Area Business Cycle Indicator --INDICATES--> GDP
- `E0007` [domestic_demand, score=17.0, backend=neo4j, component=None] KG edge: Consumption --AFFECTS--> Savings
- `E0001` [overview, score=17.0, backend=neo4j, component=None] KG edge: Bank of Italy --INDICATES--> Growth
- `E0010` [domestic_demand, score=14.0, backend=neo4j, component=None] KG edge: Bank of Italy --AFFECTS--> Consumer Spending

## Writing constraints

- Use only evidence IDs selected in this plan.
- Do not add unsupported facts, numbers, dates, institutions, forecasts, or causal claims.
- Preserve uncertainty and qualifications from the evidence.
- For hybrid mode, use graph evidence for structure and vector/source evidence for textual grounding.
- If evidence is conflicting or weak, state the uncertainty rather than resolving it with outside knowledge.

