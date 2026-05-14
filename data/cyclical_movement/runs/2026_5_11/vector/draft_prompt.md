# Controlled Economic Bulletin section drafting

You are an institutional economic editor drafting an Economic Bulletin chapter/section.

## Task

Draft the `cyclical_movement` chapter/section in English.
Target geography: Italy.
Reference period / quarter: 2026Q2.
Retrieval mode: `vector`.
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

Vector RAG guidance:
- The evidence consists of source/manifest passages.
- Use these passages as the factual grounding for the chapter.
- Prioritize concrete source statements over general phrasing.
- Do not infer graph-like relationships unless explicitly supported by the evidence.


## Evidence-use rules

Evidence markers:
- At the end of each paragraph, include the evidence IDs used in square brackets, e.g. [E0001, E0007].
- Do not cite evidence IDs that were not supplied for that block.
- If a paragraph is a transition and uses no specific evidence, mark it [transition].

## Planned chapter structure and evidence

# Block: Overall cyclical picture

Block ID: `overview`
Writing goal: Summarize the broad direction of activity, growth, and the business cycle.
Allowed evidence IDs for this block: E0001, E0010, E0017, E0002, E0007

Block evidence:

### Evidence E0001: ISTAT quarterly national accounts commentary
- retrieval_mode: vector
- evidence_backend: manifest_source
- claim: Quarterly national accounts commentary for Italy.
- Source ref: source_name=ISTAT quarterly national accounts commentary; url=https://www.istat.it/comunicato-stampa/conti-economici-trimestrali-iv-trimestre-2025/

Evidence text:
<<<
Sulla base delle maggiori informazioni disponibili sul quarto trimestre dell’anno, la stima dei conti economici trimestrali conferma le variazioni congiunturali e tendenziali del Pil rilasciate in occasione della stima preliminare di fine gennaio, così come la crescita acquisita per il 2026 (+0,3%). Dal lato dell’offerta, l’aumento congiunturale del Pil risulta principalmente riconducibile alla dinamica positiva del comparto industriale (+0,8%), mentre agricoltura e servizi registrano incrementi più contenuti (+0,2% e +0,1% rispettivamente). Dal lato della domanda, si registra una maggiore vivacità della spesa per investimenti fissi lordi rispetto ai consumi finali. Il contributo della domanda estera netta è negativo, risultato di un calo delle esportazioni e di un aumento delle importazioni. Con riferimento al mercato del lavoro, sono risultate stabili le ore lavorate e le unità di lavoro, mentre i redditi da lavoro dipendente pro-capite sono cresciuti dello 0,5%.
>>>

### Evidence E0010: Italy growth forecast
- retrieval_mode: vector
- evidence_backend: manifest_source
- claim: Institutional forecast for Italy's general growth outlook.
- Source ref: source_name=Italy growth forecast; url=https://economy-finance.ec.europa.eu/economic-surveillance-eu-member-states/country-pages/italy/economic-forecast-italy_en

Evidence text:
<<<
In 2026, private consumption is expected to pick up on the back of rising real disposable incomes. Investment, still propped up by the RRF, is set to continue growing, mainly thanks to construction activity. Net external trade is still forecast to slightly weigh on GDP growth, as exports recover less than imports, which are pulled by strong domestic demand. In 2027, household consumption is set to become the main growth driver, as investment slows down following the end of the RRF. An expected moderation in imports is projected to neutralise the net exports’ contribution to GDP growth. Overall, GDP is forecast to rise by 0.8% in both 2026 and 2027.

Labour productivity is set to continue declining this year, as employment is projected to rise by 1% after seeing cumulative growth of 3.5% in 2023-24. With labour demand forecast to slow, productivity is expected to start recovering in 2026-27, benefitting from recent investments. The unemployment rate is forecast to decrease steadily to 5.9% in 2027. Wages are still expected to grow robustly this year and moderate thereafter, as the renewal of collective contracts reflects more recent price developments.
>>>

### Evidence E0017: Bank of Italy Economic Bulletin sectoral narrative
- retrieval_mode: vector
- evidence_backend: manifest_source
- claim: The Bank of Italy Economic Bulletin provides narrative evidence on sectoral developments in Italy.
- Source ref: source_name=Bank of Italy Economic Bulletin sectoral narrative; url=https://www.bancaditalia.it/pubblicazioni/bollettino-economico/

Evidence text:
<<<
Qui è possibile accedere ai servizi offerti dalla Banca d'Italia ai cittadini. In ciascuna sezione sono disponibili le informazioni di riferimento ed eventuali moduli.

Vai alla piattaforma dei Servizi on line (si apre in una nuova finestra)
>>>

### Evidence E0002: Eurostat GDP euro area release
- retrieval_mode: vector
- evidence_backend: manifest_source
- claim: Quarterly GDP commentary for the euro area.
- Source ref: source_name=Eurostat GDP euro area release; url=https://ec.europa.eu/eurostat/web/products-euro-indicators/w/2-06032026-ap

Evidence text:
<<<
Subscribe to receive the latest Eurostat Euro indicators releases

Rate this page
Select the number of stars that correspond to your rating
>>>

### Evidence E0007: European Commission business and consumer surveys
- retrieval_mode: vector
- evidence_backend: manifest_source
- claim: Euro-area sentiment and confidence context.
- Source ref: source_name=European Commission business and consumer surveys; url=https://economy-finance.ec.europa.eu/economic-forecast-and-surveys/business-and-consumer-surveys/latest-business-and-consumer-surveys_en

Evidence text:
<<<
Economy and Finance
This site is managed by:
Directorate-General for Economic and Financial Affairs
Subscribe to ECFIN E-news
Subscribe to ECFIN New Publication
Bluesky
Facebook
LinkedIn
X
>>>

# Block: Domestic demand, consumption and investment

Block ID: `domestic_demand`
Writing goal: Cover consumption, household spending, saving, investment, and demand conditions.
Allowed evidence IDs for this block: E0004

Block evidence:

### Evidence E0004: ISTAT retail sales release
- retrieval_mode: vector
- evidence_backend: manifest_source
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
Allowed evidence IDs for this block: E0014, E0016, E0013, E0015, E0003, E0006

Block evidence:

### Evidence E0014: ISTAT business confidence release
- retrieval_mode: vector
- evidence_backend: manifest_source
- claim: Business confidence provides evidence on firms' short-term assessment of economic conditions.
- Source ref: source_name=ISTAT business confidence release; url=https://www.istat.it/comunicato-stampa/fiducia-dei-consumatori-e-delle-imprese-marzo-2026/

Evidence text:
<<<
Con riferimento alle imprese, l’indice di fiducia aumenta in tutti i comparti indagati ad eccezione del commercio al dettaglio: nella manifattura e nelle costruzioni il clima sale, rispettivamente, da 88,5 a 88,8 e da 103,1 a 103,6, nei servizi di mercato aumenta da 102,1 a 102,7 e nel commercio al dettaglio cala da 104,9 a 100,6.

Quanto alle componenti degli indici di fiducia, nell’industria manifatturiera gli imprenditori giudicano in miglioramento l’andamento del livello degli ordini ma si attendono una diminuzione del livello della produzione; le scorte di prodotti finiti sono giudicate in diminuzione. Nelle costruzioni tutte le componenti sono in miglioramento.
>>>

### Evidence E0016: Eurostat industrial production statistics
- retrieval_mode: vector
- evidence_backend: manifest_source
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

### Evidence E0013: ISTAT consumer confidence release
- retrieval_mode: vector
- evidence_backend: manifest_source
- claim: Consumer confidence provides a short-term signal on household sentiment and spending conditions.
- Source ref: source_name=ISTAT consumer confidence release; url=https://www.istat.it/comunicato-stampa/fiducia-dei-consumatori-e-delle-imprese-marzo-2026/

Evidence text:
<<<
A marzo 2026, l’indicatore di fiducia dei consumatori cala da 97,4 a 92,6 mentre l’indicatore composito del clima di fiducia delle imprese subisce una riduzione marginale (da 97,4 a 97,3).

Tra i consumatori, si evidenzia un diffuso peggioramento delle opinioni, soprattutto di quelle sulla situazione economica del Paese: il clima economico cade da 99,1 a 88,1, il clima futuro scende da 93,1 a 85,3, quello personale cala da 96,8 a 94,2 e il clima corrente diminuisce da 100,7 a 98,0.

Con riferimento alle imprese, l’indice di fiducia aumenta in tutti i comparti indagati ad eccezione del commercio al dettaglio: nella manifattura e nelle costruzioni il clima sale, rispettivamente, da 88,5 a 88,8 e da 103,1 a 103,6, nei servizi di mercato aumenta da 102,1 a 102,7 e nel commercio al dettaglio cala da 104,9 a 100,6.
>>>

### Evidence E0015: ISTAT industrial production release
- retrieval_mode: vector
- evidence_backend: manifest_source
- claim: Industrial production provides evidence on the manufacturing and industrial component of cyclical activity.
- Source ref: source_name=ISTAT industrial production release; url=https://www.istat.it/comunicato-stampa/produzione-industriale-gennaio-2026/

Evidence text:
<<<
A gennaio la produzione industriale destagionalizzata diminuisce rispetto a dicembre. Il calo è diffuso ai principali raggruppamenti di industrie, con esclusione dell’energia. Risulta invece positivo l’andamento congiunturale complessivo nella media degli ultimi tre mesi. Anche in termini tendenziali la produzione, al netto degli effetti di calendario, è in flessione. Ad esclusione dell’energia, unico comparto in aumento, tutti i principali settori di attività diminuiscono su base annua.
>>>

### Evidence E0003: ISTAT industrial production release
- retrieval_mode: vector
- evidence_backend: manifest_source
- claim: Recent developments in industrial production.
- Source ref: source_name=ISTAT industrial production release; url=https://www.istat.it/comunicato-stampa/produzione-industriale-gennaio-2026/

Evidence text:
<<<
A gennaio la produzione industriale destagionalizzata diminuisce rispetto a dicembre. Il calo è diffuso ai principali raggruppamenti di industrie, con esclusione dell’energia. Risulta invece positivo l’andamento congiunturale complessivo nella media degli ultimi tre mesi. Anche in termini tendenziali la produzione, al netto degli effetti di calendario, è in flessione. Ad esclusione dell’energia, unico comparto in aumento, tutti i principali settori di attività diminuiscono su base annua.
>>>

### Evidence E0006: ISTAT consumer confidence release
- retrieval_mode: vector
- evidence_backend: manifest_source
- claim: Consumer confidence and household sentiment.
- Source ref: source_name=ISTAT consumer confidence release; url=https://www.istat.it/comunicato-stampa/fiducia-dei-consumatori-e-delle-imprese-marzo-2026/

Evidence text:
<<<
A marzo 2026, l’indicatore di fiducia delle imprese subisce una riduzione marginale sintetizzando opinioni complessivamente positive nel comparto dell’industria e dei servizi di mercato e un diffuso peggioramento delle valutazioni degli imprenditori che operano nel commercio al dettaglio.

L’indice di fiducia dei consumatori subisce un marcato calo dovuto ad un peggioramento di tutte le componenti dell’indice, ad eccezione della variabile sull’opportunità di risparmiare nella fase attuale.

Si segnala che le componenti che registrano il peggioramento più accentuato sono i giudizi e soprattutto le attese sulla situazione economica generale.
>>>

# Block: External context and trade links

Block ID: `external_context`
Writing goal: Cover exports, imports, foreign demand, global conditions, and euro-area spillovers.
Allowed evidence IDs for this block: E0009

Block evidence:

### Evidence E0009: Eurostat retail trade euro area release
- retrieval_mode: vector
- evidence_backend: manifest_source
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
Allowed evidence IDs for this block: E0011

Block evidence:

### Evidence E0011: ECB macroeconomic projections
- retrieval_mode: vector
- evidence_backend: manifest_source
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

