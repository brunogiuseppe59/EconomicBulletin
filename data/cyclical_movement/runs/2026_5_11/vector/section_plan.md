# Section plan — cyclical_movement

- Retrieval mode: `vector`
- Quarter: `2026Q2`
- Target geography: `Italy`

## Summary

- **available_evidence_items**: `17`
- **selected_evidence_items**: `14`
- **backend_counts**: `{'manifest_source': 14}`
- **component_counts**: `{'vector': 14}`
- **block_counts**: `{'overview': 5, 'production_and_sectors': 6, 'risks_and_outlook': 1, 'domestic_demand': 1, 'external_context': 1}`

## Planned blocks

### Overall cyclical picture

Summarize the broad direction of activity, growth, and the business cycle.

- Evidence count: `5`
- Graph evidence: `0`
- Vector evidence: `5`
- Evidence IDs: `E0001, E0010, E0017, E0002, E0007`

Key sources:

- `E0001`: ISTAT quarterly national accounts commentary
- `E0010`: Italy growth forecast
- `E0017`: Bank of Italy Economic Bulletin sectoral narrative
- `E0002`: Eurostat GDP euro area release
- `E0007`: European Commission business and consumer surveys

### Domestic demand, consumption and investment

Cover consumption, household spending, saving, investment, and demand conditions.

- Evidence count: `1`
- Graph evidence: `0`
- Vector evidence: `1`
- Evidence IDs: `E0004`

Key sources:

- `E0004`: ISTAT retail sales release

### Production and sectoral activity

Cover industrial production, services, industry, firms, and sectoral signals.

- Evidence count: `6`
- Graph evidence: `0`
- Vector evidence: `6`
- Evidence IDs: `E0014, E0016, E0013, E0015, E0003, E0006`

Key sources:

- `E0014`: ISTAT business confidence release
- `E0016`: Eurostat industrial production statistics
- `E0013`: ISTAT consumer confidence release
- `E0015`: ISTAT industrial production release
- `E0003`: ISTAT industrial production release
- `E0006`: ISTAT consumer confidence release

### External context and trade links

Cover exports, imports, foreign demand, global conditions, and euro-area spillovers.

- Evidence count: `1`
- Graph evidence: `0`
- Vector evidence: `1`
- Evidence IDs: `E0009`

Key sources:

- `E0009`: Eurostat retail trade euro area release

### Risks and near-term outlook

Cover forecasts, risks, uncertainty, policy or external shocks affecting activity.

- Evidence count: `1`
- Graph evidence: `0`
- Vector evidence: `1`
- Evidence IDs: `E0011`

Key sources:

- `E0011`: ECB macroeconomic projections

## Selected evidence preview

- `E0001` [overview, score=24.5, backend=manifest_source, component=None] ISTAT quarterly national accounts commentary
- `E0014` [production_and_sectors, score=21.0, backend=manifest_source, component=None] ISTAT business confidence release
- `E0016` [production_and_sectors, score=20.0, backend=manifest_source, component=None] Eurostat industrial production statistics
- `E0013` [production_and_sectors, score=15.5, backend=manifest_source, component=None] ISTAT consumer confidence release
- `E0010` [overview, score=15.5, backend=manifest_source, component=None] Italy growth forecast
- `E0015` [production_and_sectors, score=15.0, backend=manifest_source, component=None] ISTAT industrial production release
- `E0011` [risks_and_outlook, score=15.0, backend=manifest_source, component=None] ECB macroeconomic projections
- `E0003` [production_and_sectors, score=15.0, backend=manifest_source, component=None] ISTAT industrial production release
- `E0006` [production_and_sectors, score=12.0, backend=manifest_source, component=None] ISTAT consumer confidence release
- `E0017` [overview, score=11.0, backend=manifest_source, component=None] Bank of Italy Economic Bulletin sectoral narrative
- `E0002` [overview, score=11.0, backend=manifest_source, component=None] Eurostat GDP euro area release
- `E0004` [domestic_demand, score=9.0, backend=manifest_source, component=None] ISTAT retail sales release
- `E0009` [external_context, score=8.0, backend=manifest_source, component=None] Eurostat retail trade euro area release
- `E0007` [overview, score=2.0, backend=manifest_source, component=None] European Commission business and consumer surveys

## Writing constraints

- Use only evidence IDs selected in this plan.
- Do not add unsupported facts, numbers, dates, institutions, forecasts, or causal claims.
- Preserve uncertainty and qualifications from the evidence.
- For hybrid mode, use graph evidence for structure and vector/source evidence for textual grounding.
- If evidence is conflicting or weak, state the uncertainty rather than resolving it with outside knowledge.

