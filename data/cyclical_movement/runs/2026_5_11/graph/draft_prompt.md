# Controlled Economic Bulletin section drafting

You are an institutional economic editor drafting an Economic Bulletin chapter/section.

## Task

Draft the `cyclical_movement` chapter/section in English.
Target geography: Italy.
Reference period / quarter: 2026Q2.
Retrieval mode: `graph`.
Target length: 1800-2400 words.

## Non-negotiable factual constraints

- Use only the supplied evidence.
- Do not add facts, numbers, dates, institutions, forecasts, policy claims, or causal claims not supported by the evidence.
- Preserve uncertainty, qualifications, and cautious language.
- Do not strengthen causal language unless the evidence supports causality.
- If evidence is weak, generic, or noisy, write cautiously or omit it.
- Do not use outside knowledge.
- Do not mention the retrieval system, vector database, graph database, Neo4j, or RAG in the final chapter text.

## Style requirements

- Clear, institutional, business-oriented English.
- Smooth paragraph flow and informative transitions.
- Avoid bullet-point style unless needed for clarity.
- Avoid journalistic or promotional language.
- Write as a coherent Economic Bulletin chapter, not as an evidence summary.

## Retrieval-mode guidance

Graph RAG guidance:
- The evidence consists of Knowledge Graph relationships and supporting snippets.
- Use graph edges to structure the narrative around indicators, concepts, institutions, and relationships.
- Do not overstate a graph edge as causal unless the relation or evidence supports causality.
- If a graph edge is broad, use cautious wording.
- Do not invent source details beyond the graph evidence and snippets.


## Evidence-use rules

Evidence markers:
- At the end of each paragraph, include the evidence IDs used in square brackets, e.g. [E0001, E0007].
- Do not cite evidence IDs that were not supplied for that block.
- If a paragraph is a transition and uses no specific evidence, mark it [transition].

## Planned chapter structure and evidence

# Block: Overall cyclical picture

Block ID: `overview`
Writing goal: Summarize the broad direction of activity, growth, and the business cycle.
Allowed evidence IDs for this block: E0004, E0029, E0022, E0013, E0008, E0001

Block evidence:

### Evidence E0004: KG edge: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator
- retrieval_mode: graph
- evidence_backend: neo4j
- claim: Bank of Italy INDICATES Euro Area Business Cycle Indicator
- Graph edge: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator (Institution -> Indicator)
- Source ref: source_name=KG edge: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator; document_id=boleco-1-2025; chunk_id=boleco-1-2025_chunk_0022; file_name=boleco-1-2025.pdf; page_start=15; page_end=15

Evidence text:
<<<
L’indicatore €-coin elaborato dalla Banca d’Italia continua a prefigurare per i mesi autunnali un’espansione modesta dell’attività
>>>

### Evidence E0029: KG edge: Bank of Italy --INDICATES--> GDP
- retrieval_mode: graph
- evidence_backend: neo4j
- claim: Bank of Italy INDICATES GDP
- Graph edge: Bank of Italy --INDICATES--> GDP (Institution -> Entity)
- Source ref: source_name=KG edge: Bank of Italy --INDICATES--> GDP; document_id=boleco-4-2025; chunk_id=boleco-4-2025_chunk_0049; file_name=boleco-4-2025.pdf; page_start=27; page_end=28

Evidence text:
<<<
il contributo delle esportazioni alla crescita del PIL dell’area sarebbe rimasto positivo anche nel secondo trimestre
>>>

### Evidence E0022: KG edge: Bank of Italy --INDICATES--> GDP
- retrieval_mode: graph
- evidence_backend: neo4j
- claim: Bank of Italy INDICATES GDP
- Graph edge: Bank of Italy --INDICATES--> GDP (Institution -> Entity)
- Source ref: source_name=KG edge: Bank of Italy --INDICATES--> GDP; document_id=boleco-4-2025; chunk_id=boleco-4-2025_chunk_0049; file_name=boleco-4-2025.pdf; page_start=27; page_end=28

Evidence text:
<<<
L’ECONOMIA ITALIANA 2.1 LA FASE CICLICA Nel primo trimestre del 2025 il PIL dell’Italia ha continuato a espandersi moderatamente...
>>>

### Evidence E0013: KG edge: Bank of Italy --AFFECTS--> GDP
- retrieval_mode: graph
- evidence_backend: neo4j
- claim: Bank of Italy AFFECTS GDP
- Graph edge: Bank of Italy --AFFECTS--> GDP (Institution -> Entity)
- Source ref: source_name=KG edge: Bank of Italy --AFFECTS--> GDP; document_id=boleco-4-2025; chunk_id=boleco-4-2025_chunk_0049; file_name=boleco-4-2025.pdf; page_start=27; page_end=28

Evidence text:
<<<
si valuta che i dazi sottrarranno alla crescita del PIL complessivamente circa 0,5 punti percentuali nel triennio 2025-27
>>>

### Evidence E0008: KG edge: Euro Area Business Cycle Indicator --INDICATES--> GDP
- retrieval_mode: graph
- evidence_backend: neo4j
- claim: Euro Area Business Cycle Indicator INDICATES GDP
- Graph edge: Euro Area Business Cycle Indicator --INDICATES--> GDP (Indicator -> Entity)
- Source ref: source_name=KG edge: Euro Area Business Cycle Indicator --INDICATES--> GDP; document_id=boleco-1-2025; chunk_id=boleco-1-2025_chunk_0022; file_name=boleco-1-2025.pdf; page_start=15; page_end=15

Evidence text:
<<<
L’indicatore €-coin continua a prefigurare per i mesi autunnali un’espansione modesta dell’attività
>>>

### Evidence E0001: KG edge: Bank of Italy --INDICATES--> Growth
- retrieval_mode: graph
- evidence_backend: neo4j
- claim: Bank of Italy INDICATES Growth
- Graph edge: Bank of Italy --INDICATES--> Growth (Institution -> Indicator)
- Source ref: source_name=KG edge: Bank of Italy --INDICATES--> Growth; document_id=boleco-1-2026; chunk_id=boleco-1-2026_chunk_0079; file_name=boleco-1-2026.pdf; page_start=40; page_end=40

Evidence text:
<<<
Fonte: elaborazioni sui risultati dell’Indagine sulle aspettative di inflazione e crescita, Banca d’Italia
>>>

# Block: Domestic demand, consumption and investment

Block ID: `domestic_demand`
Writing goal: Cover consumption, household spending, saving, investment, and demand conditions.
Allowed evidence IDs for this block: E0007, E0010

Block evidence:

### Evidence E0007: KG edge: Consumption --AFFECTS--> Savings
- retrieval_mode: graph
- evidence_backend: neo4j
- claim: Consumption AFFECTS Savings
- Graph edge: Consumption --AFFECTS--> Savings (Indicator -> Indicator)
- Source ref: source_name=KG edge: Consumption --AFFECTS--> Savings; document_id=boleco-1-2025; chunk_id=boleco-1-2025_chunk_0050; file_name=boleco-1-2025.pdf; page_start=27; page_end=27

Evidence text:
<<<
Secondo nostre stime, l'aumento dei consumi e nei mesi autunnali delle famiglie si sarebbe attenuato nello scorcio del 2024.
>>>

### Evidence E0010: KG edge: Bank of Italy --AFFECTS--> Consumer Spending
- retrieval_mode: graph
- evidence_backend: neo4j
- claim: Bank of Italy AFFECTS Consumer Spending
- Graph edge: Bank of Italy --AFFECTS--> Consumer Spending (Institution -> Indicator)
- Source ref: source_name=KG edge: Bank of Italy --AFFECTS--> Consumer Spending; document_id=boleco-3-2025; chunk_id=boleco-3-2025_chunk_0066; file_name=boleco-3-2025.pdf; page_start=33; page_end=34

Evidence text:
<<<
La dinamica dei consumi ha ancora beneficiato Consumi, reddito e propensione al risparmio
>>>

# Block: Production and sectoral activity

Block ID: `production_and_sectors`
Writing goal: Cover industrial production, services, industry, firms, and sectoral signals.
Allowed evidence IDs for this block: E0020

Block evidence:

### Evidence E0020: KG edge: Bank of Italy --INDICATES--> GDP
- retrieval_mode: graph
- evidence_backend: neo4j
- claim: Bank of Italy INDICATES GDP
- Graph edge: Bank of Italy --INDICATES--> GDP (Institution -> Entity)
- Source ref: source_name=KG edge: Bank of Italy --INDICATES--> GDP; document_id=boleco-4-2025; chunk_id=boleco-4-2025_chunk_0049; file_name=boleco-4-2025.pdf; page_start=27; page_end=28

Evidence text:
<<<
l’andamento dei prestiti è tornato positivo per le imprese dei servizi (1,4 per cento, da -1,6) ed è divenuto meno negativo per le aziende operanti nella manifattura e nelle costruzioni (-0,5 e -0,9 per cento, da -2,7 e -2,6, rispettivamente)
>>>

## Output instructions

Output only the drafted chapter/section in Markdown.
Use headings and subheadings where useful, but do not create an excessive number of sections.
Do not include a methodology note, prompt commentary, or evidence appendix.
Do not say that you are using evidence IDs except through the required markers.

