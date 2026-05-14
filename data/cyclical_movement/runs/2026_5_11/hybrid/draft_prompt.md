# Controlled Economic Bulletin section drafting

You are an institutional economic editor drafting an Economic Bulletin chapter/section.

## Task

Draft the `cyclical_movement` chapter/section in English.
Target geography: Italy.
Reference period / quarter: 2026Q2.
Retrieval mode: `hybrid`.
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

Hybrid RAG guidance:
- Use graph evidence to organize the chapter's economic storyline and identify the main relationships.
- Use vector/source evidence for textual grounding, detail, and nuance.
- When graph and vector evidence overlap, prefer the vector/source text for wording and the graph edge for structure.
- If graph evidence and vector evidence appear in tension, use cautious wording and do not resolve the tension with outside knowledge.


## Evidence-use rules

Evidence markers:
- At the end of each paragraph, include the evidence IDs used in square brackets, e.g. [E0001, E0007].
- Do not cite evidence IDs that were not supplied for that block.
- If a paragraph is a transition and uses no specific evidence, mark it [transition].

## Planned chapter structure and evidence

# Block: Overall cyclical picture

Block ID: `overview`
Writing goal: Summarize the broad direction of activity, growth, and the business cycle.
Allowed evidence IDs for this block: E0041, E0004, E0029, E0022, E0013, E0008

Block evidence:

### Evidence E0041: ISTAT quarterly national accounts commentary
- retrieval_mode: hybrid
- evidence_backend: manifest_source
- hybrid_component: vector
- claim: Quarterly national accounts commentary for Italy.
- Source ref: source_name=ISTAT quarterly national accounts commentary; url=https://www.istat.it/comunicato-stampa/conti-economici-trimestrali-iv-trimestre-2025/

Evidence text:
<<<
Sulla base delle maggiori informazioni disponibili sul quarto trimestre dell’anno, la stima dei conti economici trimestrali conferma le variazioni congiunturali e tendenziali del Pil rilasciate in occasione della stima preliminare di fine gennaio, così come la crescita acquisita per il 2026 (+0,3%). Dal lato dell’offerta, l’aumento congiunturale del Pil risulta principalmente riconducibile alla dinamica positiva del comparto industriale (+0,8%), mentre agricoltura e servizi registrano incrementi più contenuti (+0,2% e +0,1% rispettivamente). Dal lato della domanda, si registra una maggiore vivacità della spesa per investimenti fissi lordi rispetto ai consumi finali. Il contributo della domanda estera netta è negativo, risultato di un calo delle esportazioni e di un aumento delle importazioni. Con riferimento al mercato del lavoro, sono risultate stabili le ore lavorate e le unità di lavoro, mentre i redditi da lavoro dipendente pro-capite sono cresciuti dello 0,5%.
>>>

### Evidence E0004: KG edge: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator
- retrieval_mode: hybrid
- evidence_backend: neo4j
- hybrid_component: graph
- claim: Bank of Italy INDICATES Euro Area Business Cycle Indicator
- Graph edge: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator (Institution -> Indicator)
- Source ref: source_name=KG edge: Bank of Italy --INDICATES--> Euro Area Business Cycle Indicator; document_id=boleco-1-2025; chunk_id=boleco-1-2025_chunk_0022; file_name=boleco-1-2025.pdf; page_start=15; page_end=15

Evidence text:
<<<
L’indicatore €-coin elaborato dalla Banca d’Italia continua a prefigurare per i mesi autunnali un’espansione modesta dell’attività
>>>

### Evidence E0029: KG edge: Bank of Italy --INDICATES--> GDP
- retrieval_mode: hybrid
- evidence_backend: neo4j
- hybrid_component: graph
- claim: Bank of Italy INDICATES GDP
- Graph edge: Bank of Italy --INDICATES--> GDP (Institution -> Entity)
- Source ref: source_name=KG edge: Bank of Italy --INDICATES--> GDP; document_id=boleco-4-2025; chunk_id=boleco-4-2025_chunk_0049; file_name=boleco-4-2025.pdf; page_start=27; page_end=28

Evidence text:
<<<
il contributo delle esportazioni alla crescita del PIL dell’area sarebbe rimasto positivo anche nel secondo trimestre
>>>

### Evidence E0022: KG edge: Bank of Italy --INDICATES--> GDP
- retrieval_mode: hybrid
- evidence_backend: neo4j
- hybrid_component: graph
- claim: Bank of Italy INDICATES GDP
- Graph edge: Bank of Italy --INDICATES--> GDP (Institution -> Entity)
- Source ref: source_name=KG edge: Bank of Italy --INDICATES--> GDP; document_id=boleco-4-2025; chunk_id=boleco-4-2025_chunk_0049; file_name=boleco-4-2025.pdf; page_start=27; page_end=28

Evidence text:
<<<
L’ECONOMIA ITALIANA 2.1 LA FASE CICLICA Nel primo trimestre del 2025 il PIL dell’Italia ha continuato a espandersi moderatamente...
>>>

### Evidence E0013: KG edge: Bank of Italy --AFFECTS--> GDP
- retrieval_mode: hybrid
- evidence_backend: neo4j
- hybrid_component: graph
- claim: Bank of Italy AFFECTS GDP
- Graph edge: Bank of Italy --AFFECTS--> GDP (Institution -> Entity)
- Source ref: source_name=KG edge: Bank of Italy --AFFECTS--> GDP; document_id=boleco-4-2025; chunk_id=boleco-4-2025_chunk_0049; file_name=boleco-4-2025.pdf; page_start=27; page_end=28

Evidence text:
<<<
si valuta che i dazi sottrarranno alla crescita del PIL complessivamente circa 0,5 punti percentuali nel triennio 2025-27
>>>

### Evidence E0008: KG edge: Euro Area Business Cycle Indicator --INDICATES--> GDP
- retrieval_mode: hybrid
- evidence_backend: neo4j
- hybrid_component: graph
- claim: Euro Area Business Cycle Indicator INDICATES GDP
- Graph edge: Euro Area Business Cycle Indicator --INDICATES--> GDP (Indicator -> Entity)
- Source ref: source_name=KG edge: Euro Area Business Cycle Indicator --INDICATES--> GDP; document_id=boleco-1-2025; chunk_id=boleco-1-2025_chunk_0022; file_name=boleco-1-2025.pdf; page_start=15; page_end=15

Evidence text:
<<<
L’indicatore €-coin continua a prefigurare per i mesi autunnali un’espansione modesta dell’attività
>>>

# Block: Domestic demand, consumption and investment

Block ID: `domestic_demand`
Writing goal: Cover consumption, household spending, saving, investment, and demand conditions.
Allowed evidence IDs for this block: E0007, E0010, E0044

Block evidence:

### Evidence E0007: KG edge: Consumption --AFFECTS--> Savings
- retrieval_mode: hybrid
- evidence_backend: neo4j
- hybrid_component: graph
- claim: Consumption AFFECTS Savings
- Graph edge: Consumption --AFFECTS--> Savings (Indicator -> Indicator)
- Source ref: source_name=KG edge: Consumption --AFFECTS--> Savings; document_id=boleco-1-2025; chunk_id=boleco-1-2025_chunk_0050; file_name=boleco-1-2025.pdf; page_start=27; page_end=27

Evidence text:
<<<
Secondo nostre stime, l'aumento dei consumi e nei mesi autunnali delle famiglie si sarebbe attenuato nello scorcio del 2024.
>>>

### Evidence E0010: KG edge: Bank of Italy --AFFECTS--> Consumer Spending
- retrieval_mode: hybrid
- evidence_backend: neo4j
- hybrid_component: graph
- claim: Bank of Italy AFFECTS Consumer Spending
- Graph edge: Bank of Italy --AFFECTS--> Consumer Spending (Institution -> Indicator)
- Source ref: source_name=KG edge: Bank of Italy --AFFECTS--> Consumer Spending; document_id=boleco-3-2025; chunk_id=boleco-3-2025_chunk_0066; file_name=boleco-3-2025.pdf; page_start=33; page_end=34

Evidence text:
<<<
La dinamica dei consumi ha ancora beneficiato Consumi, reddito e propensione al risparmio
>>>

### Evidence E0044: ISTAT retail sales release
- retrieval_mode: hybrid
- evidence_backend: manifest_source
- hybrid_component: vector
- claim: Recent developments in retail sales as a proxy for household consumption.
- Source ref: source_name=ISTAT retail sales release; url=https://www.istat.it/comunicato-stampa/commercio-al-dettaglio-gennaio-2026/

Evidence text:
<<<
Il 2026 si apre con un aumento congiunturale delle vendite al dettaglio, sia su base mensile sia su base trimestrale, esteso a entrambi i settori merceologici, ma più marcato per il comparto alimentare.

Anche rispetto a gennaio dello scorso anno si osserva una dinamica positiva, sia in valore sia in volume, con incrementi più ampi per le vendite dei beni alimentari rispetto a quelli non alimentari.
>>>

# Block: Production and sectoral activity

Block ID: `production_and_sectors`
Writing goal: Cover industrial production, services, industry, firms, and sectoral signals.
Allowed evidence IDs for this block: E0054, E0056, E0020, E0053, E0055, E0043

Block evidence:

### Evidence E0054: ISTAT business confidence release
- retrieval_mode: hybrid
- evidence_backend: manifest_source
- hybrid_component: vector
- claim: Business confidence provides evidence on firms' short-term assessment of economic conditions.
- Source ref: source_name=ISTAT business confidence release; url=https://www.istat.it/comunicato-stampa/fiducia-dei-consumatori-e-delle-imprese-marzo-2026/

Evidence text:
<<<
Con riferimento alle imprese, l’indice di fiducia aumenta in tutti i comparti indagati ad eccezione del commercio al dettaglio: nella manifattura e nelle costruzioni il clima sale, rispettivamente, da 88,5 a 88,8 e da 103,1 a 103,6, nei servizi di mercato aumenta da 102,1 a 102,7 e nel commercio al dettaglio cala da 104,9 a 100,6.

Quanto alle componenti degli indici di fiducia, nell’industria manifatturiera gli imprenditori giudicano in miglioramento l’andamento del livello degli ordini ma si attendono una diminuzione del livello della produzione; le scorte di prodotti finiti sono giudicate in diminuzione. Nelle costruzioni tutte le componenti sono in miglioramento.
>>>

### Evidence E0056: Eurostat industrial production statistics
- retrieval_mode: hybrid
- evidence_backend: manifest_source
- hybrid_component: vector
- claim: Eurostat industrial production statistics provide euro-area comparison for sectoral activity.
- Source ref: source_name=Eurostat industrial production statistics; url=https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Industrial_production_statistics

Evidence text:
<<<
Categories : Industry, trade, and services
Manufactured goods (Prodcom)
Industrial production
Industry and construction
Industry
Manufacturing
Statistical article
Production statistics
>>>

### Evidence E0020: KG edge: Bank of Italy --INDICATES--> GDP
- retrieval_mode: hybrid
- evidence_backend: neo4j
- hybrid_component: graph
- claim: Bank of Italy INDICATES GDP
- Graph edge: Bank of Italy --INDICATES--> GDP (Institution -> Entity)
- Source ref: source_name=KG edge: Bank of Italy --INDICATES--> GDP; document_id=boleco-4-2025; chunk_id=boleco-4-2025_chunk_0049; file_name=boleco-4-2025.pdf; page_start=27; page_end=28

Evidence text:
<<<
l’andamento dei prestiti è tornato positivo per le imprese dei servizi (1,4 per cento, da -1,6) ed è divenuto meno negativo per le aziende operanti nella manifattura e nelle costruzioni (-0,5 e -0,9 per cento, da -2,7 e -2,6, rispettivamente)
>>>

### Evidence E0053: ISTAT consumer confidence release
- retrieval_mode: hybrid
- evidence_backend: manifest_source
- hybrid_component: vector
- claim: Consumer confidence provides a short-term signal on household sentiment and spending conditions.
- Source ref: source_name=ISTAT consumer confidence release; url=https://www.istat.it/comunicato-stampa/fiducia-dei-consumatori-e-delle-imprese-marzo-2026/

Evidence text:
<<<
A marzo 2026, l’indicatore di fiducia dei consumatori cala da 97,4 a 92,6 mentre l’indicatore composito del clima di fiducia delle imprese subisce una riduzione marginale (da 97,4 a 97,3).

Tra i consumatori, si evidenzia un diffuso peggioramento delle opinioni, soprattutto di quelle sulla situazione economica del Paese: il clima economico cade da 99,1 a 88,1, il clima futuro scende da 93,1 a 85,3, quello personale cala da 96,8 a 94,2 e il clima corrente diminuisce da 100,7 a 98,0.

Con riferimento alle imprese, l’indice di fiducia aumenta in tutti i comparti indagati ad eccezione del commercio al dettaglio: nella manifattura e nelle costruzioni il clima sale, rispettivamente, da 88,5 a 88,8 e da 103,1 a 103,6, nei servizi di mercato aumenta da 102,1 a 102,7 e nel commercio al dettaglio cala da 104,9 a 100,6.
>>>

### Evidence E0055: ISTAT industrial production release
- retrieval_mode: hybrid
- evidence_backend: manifest_source
- hybrid_component: vector
- claim: Industrial production provides evidence on the manufacturing and industrial component of cyclical activity.
- Source ref: source_name=ISTAT industrial production release; url=https://www.istat.it/comunicato-stampa/produzione-industriale-gennaio-2026/

Evidence text:
<<<
A gennaio la produzione industriale destagionalizzata diminuisce rispetto a dicembre. Il calo è diffuso ai principali raggruppamenti di industrie, con esclusione dell’energia. Risulta invece positivo l’andamento congiunturale complessivo nella media degli ultimi tre mesi. Anche in termini tendenziali la produzione, al netto degli effetti di calendario, è in flessione. Ad esclusione dell’energia, unico comparto in aumento, tutti i principali settori di attività diminuiscono su base annua.
>>>

### Evidence E0043: ISTAT industrial production release
- retrieval_mode: hybrid
- evidence_backend: manifest_source
- hybrid_component: vector
- claim: Recent developments in industrial production.
- Source ref: source_name=ISTAT industrial production release; url=https://www.istat.it/comunicato-stampa/produzione-industriale-gennaio-2026/

Evidence text:
<<<
A gennaio la produzione industriale destagionalizzata diminuisce rispetto a dicembre. Il calo è diffuso ai principali raggruppamenti di industrie, con esclusione dell’energia. Risulta invece positivo l’andamento congiunturale complessivo nella media degli ultimi tre mesi. Anche in termini tendenziali la produzione, al netto degli effetti di calendario, è in flessione. Ad esclusione dell’energia, unico comparto in aumento, tutti i principali settori di attività diminuiscono su base annua.
>>>

# Block: External context and trade links

Block ID: `external_context`
Writing goal: Cover exports, imports, foreign demand, global conditions, and euro-area spillovers.
Allowed evidence IDs for this block: E0049

Block evidence:

### Evidence E0049: Eurostat retail trade euro area release
- retrieval_mode: hybrid
- evidence_backend: manifest_source
- hybrid_component: vector
- claim: Euro-area retail trade context.
- Source ref: source_name=Eurostat retail trade euro area release; url=https://ec.europa.eu/eurostat/web/products-euro-indicators/w/4-05032026-ap

Evidence text:
<<<
Subscribe to receive the latest Eurostat Euro indicators releases

Rate this page
Select the number of stars that correspond to your rating
>>>

# Block: Risks and near-term outlook

Block ID: `risks_and_outlook`
Writing goal: Cover forecasts, risks, uncertainty, policy or external shocks affecting activity.
Allowed evidence IDs for this block: E0051

Block evidence:

### Evidence E0051: ECB macroeconomic projections
- retrieval_mode: hybrid
- evidence_backend: manifest_source
- hybrid_component: vector
- claim: ECB macroeconomic projections providing high-reliability forecast context for Italy's cyclical assessment.
- Source ref: source_name=ECB macroeconomic projections; url=https://www.ecb.europa.eu/press/projections/html/index.en.html

Evidence text:
<<<
Macroeconomic projections aim to predict and understand the future state of the economy on a broad scale. They
include information related to economic growth, inflation, wages, unemployment and trade.

Eurosystem and ECB staff produce macroeconomic projections that cover the outlook for the euro area and the wider
global economy. These contribute to the ECB Governing Council’s assessment of economic developments and risks to
price stability.
>>>

## Output instructions

Output only the drafted chapter/section in Markdown.
Use headings and subheadings where useful, but do not create an excessive number of sections.
Do not include a methodology note, prompt commentary, or evidence appendix.
Do not say that you are using evidence IDs except through the required markers.

