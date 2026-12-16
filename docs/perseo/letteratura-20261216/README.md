# Perseo ETF · Quando conviene sostituire un titolo in portafoglio?

[Inventario dei file S01–S16](inventario_fonti.csv) · 13 testi in PDF e 3 schede bibliografiche. I PDF restano nell’archivio privato **Perseo_ETF_16_fonti.zip** (SHA-256 `f436f4c91b7433a19bcb16cdfeaa4f851262b49af5968a64acd51fd6c31c6eb7`). Il catalogo riporta versione per impronta, provenienza e istruzioni di ripristino. Il DOI identifica il lavoro di riferimento. Le versioni di archivio possono differire da quella pubblicata.

> **Seguito · 16 dicembre 2026.** [Predizione, ranking e regressione degli ETF](PREDIZIONE_RANKING_REGRESSIONE.md) · [16 schede SciSpace](fonti_predizione.csv). Quattordici aggiunte ai 18 lavori iniziali e due riletture. Per le priorità dopo FI01–04 ed ET75B usare la nuova sequenza di otto prove. Il testo sottostante documenta le proposte precedenti.

> **Aggiornamento del 16 dicembre 2026.** [Rilettura delle 18 fonti](RILETTURA.md) e [risultati FI01–04](https://github.com/AM1975MA/Test/blob/e8bb24022f844849d2f17a8ef95fd6d4812c46cb/research/perseo_20261124/et/fi01/README.md). Il doppio ordinamento di *Frog in the Pan* riguarda l’intero universo. Le prove sul confronto giornaliero fra ETF sono adattamenti separati. La nota originale segue per tracciabilità.

**Rassegna del 16 dicembre 2026** · [Indice dei 18 lavori in CSV](articoli.csv) · [Stato](../STATO.md) · [Registro](../REGISTRO.md)

**Prima scelta di ricerca.** Misurare quanto è stabile il vantaggio stimato dello sfidante sul titolare. Due proposte con lo stesso guadagno previsto possono avere affidabilità diversa. Il criterio ha valore se aiuta a distinguere i cambi che avrebbero ripagato il costo da quelli che sarebbe stato meglio evitare.

Per il numero di posizioni, partire da una domanda distinta. Se due ETF replicano quasi la stessa esposizione, che beneficio aggiunge il secondo? La risposta richiede di separare il numero di strumenti, la quota assegnata al favorito e il numero di esposizioni diverse.

## Il problema osservato nei tre panieri

In [ET55–58C](https://github.com/AM1975MA/Test/blob/2cc870a5053cb263540d6222ed9c8dfe14c327fd/research/perseo_20261124/et/et55/README.md), ampliando il catalogo europeo da 159 a 191 strumenti, la correlazione media di rango di Ridge sui titoli comuni è passata da 0,04325 a 0,06575 in 47 date. Su 58 piani, 28 avevano una previsione utilizzabile per la coppia e 15 consentivano la calibrazione. Nessun cambio ha superato entrambi i criteri. Solo cinque dei quindici avrebbero dato un vantaggio nel confronto fra coppie equiponderate al costo convenzionale.

Le [stime archiviate di ET60](https://github.com/AM1975MA/Test/blob/2cc870a5053cb263540d6222ed9c8dfe14c327fd/research/perseo_20261124/et/et59/out/predictive.csv) permettono di guardare anche USA e Trade Republic. I valori sotto provengono dalle righe con base e regola F191. La sigla indica la configurazione con 191 strumenti nel catalogo europeo. Gli altri due panieri mantengono il proprio catalogo.

| Paniere | Proposte con esito | Mesi distinti | Probabilità media prevista | Esiti favorevoli | Errore di Brier |
|---|---:|---:|---:|---:|---:|
| USA | 21 | 21 | 54,6% | 8 su 21 · 38,1% | 0,2691 |
| Europa | 15 | 15 | 41,3% | 5 su 15 · 33,3% | 0,2411 |
| Trade Republic | 19 | 17 | 60,9% | 10 su 19 · 52,6% | 0,2509 |

Il Brier misura l’errore quadratico medio delle probabilità. Valori più bassi indicano previsioni migliori. Assegnare sempre il 50% dà 0,25. Le frequenze osservate sono in tutti e tre i casi inferiori alla probabilità media, ma il campione è piccolo. Il confronto include anche le proposte respinte e riguarda il margine di coppia. Non misura la percentuale di ordini profittevoli. Esposizioni comuni e mesi ripetuti impediscono di sommare le righe come prove indipendenti.

Nella [scomposizione ET62](https://github.com/AM1975MA/Test/blob/2cc870a5053cb263540d6222ed9c8dfe14c327fd/research/perseo_20261124/et/et59/out/comparisons.csv) il passaggio dalla sola stima di coppia alla nuova storia di calibrazione cambia tre piani negli USA, zero in EU e uno su TR. L’attribuzione dipende dall’ordine dei passaggi, come indicato nel [protocollo](https://github.com/AM1975MA/Test/blob/2cc870a5053cb263540d6222ed9c8dfe14c327fd/docs/perseo/esperimenti/2026-12-16_ET59-62_v1.md). La [scomposizione successiva ET62B](https://github.com/AM1975MA/Test/blob/199ef3a77012908e66df4c1efa8ea24a4003e061/research/perseo_20261124/et/et59/out/shapley_proposals.csv) attribuisce tutti e quattro i cambi di accettazione del confronto F alla componente USA della storia di calibrazione, compreso quello su TR. L’attribuzione è interna a questa simulazione. La variante di calendario D ha contributi diversi. Conviene quindi separare la precisione della stima iniziale dalla stabilità della correzione appresa su pochi casi.

## Tre prove da considerare, in ordine

| Domanda | Confronto che isolerebbe l’effetto | Evidenza da cercare |
|---|---|---|
| 1. Il margine previsto è affidabile? | A coppie e costi fissi, confrontare F7 e la stessa previsione con una misura di stabilità delle stime. Usare anche una frequenza storica locale e il 50% come riferimenti. | Minore errore di probabilità, minore errore sul margine e valore netto dei soli cambi discordanti. |
| 2. Il secondo ETF aggiunge un’esposizione diversa? | A favorito e peso del secondo invariati, confrontare la selezione attuale con il miglior candidato di un altro gruppo di esposizioni. | Minore perdita nelle flessioni congiunte, senza affidare il risultato a un solo strumento o mese. |
| 3. Quanti ETF sono giustificati? | Sulle stesse rose confrontare le numerosità già definite in ET28, prima a pesi uguali e poi con una sola regola di pesi decrescenti. Confrontare anche a rischio simile. | Quali scelte restano plausibili, quanto pesa il primo ETF e quale costo impone cambiare numero. |

**Come distinguere l’idea 1 dalle prove precedenti.** [HF04](https://github.com/AM1975MA/Test/blob/2cc870a5053cb263540d6222ed9c8dfe14c327fd/research/perseo_20261124/hf_margine/README.md) ha normalizzato il vantaggio di un sovrappeso con volatilità e incertezza esterna. [ET22](https://github.com/AM1975MA/Test/blob/2cc870a5053cb263540d6222ed9c8dfe14c327fd/research/perseo_20261124/et/et22/README.md) ha cercato errori di direzione. Qui l’oggetto sarebbe la stabilità della stima del differenziale netto fra due coppie, mantenendo lo stesso titolo comune. Per ciascuna data si possono ristimare i due valori ricampionando gli stessi blocchi di soli mesi con esito già disponibile e osservare la dispersione delle differenze. Usare gli stessi blocchi permette di conservare la dipendenza fra le due stime. Va controllato se questa misura aggiunge informazione oltre alla volatilità storica del differenziale e alla distanza della probabilità dal 50%.

Il primo controllo va eseguito su **tutte le proposte valutabili prima del filtro finale**, per evitare di studiare soltanto le poche già accettate. Se la nuova misura riduce la copertura, separare il confronto sulle stesse proposte dall’effetto dei mesi persi. Se non cambia alcuna operazione, documentare l’eventuale beneficio statistico senza attribuirgli valore economico.

**Come interpretare 2 e 3.** [ET28–31](https://github.com/AM1975MA/Test/blob/2cc870a5053cb263540d6222ed9c8dfe14c327fd/research/perseo_20261124/et/et28/README.md) ha già confrontato diverse numerosità e provato esclusioni per gruppo. Una posizione ha comportato cali più profondi nei tre panieri. Dieci linee di piano corrispondevano, secondo l’indicatore basato sulla correlazione usato allora, a 3,10 esposizioni equivalenti negli USA, 2,08 in EU e 2,04 su TR. Formare i gruppi prima di scegliere i candidati è un confronto distinto dalla rimozione in fase di stima degli ISIN ripetuti in ET61.

**Limiti della proposta.** Nessun nuovo backtest, ricalcolo delle strategie o protocollo sperimentale in questa rassegna. Le cifre interne sono trascritte e arrotondate dagli archivi indicati. Lo storico letto rimane esplorativo. Prima di calcolare esiti nuovi occorre registrare i confronti, le date, il criterio principale e i controlli simultanei. Tenere USA, EU e TR separati, includere gli attriti nativi, lo stress a 30 punti base e l’esecuzione ritardata di una seduta. Per una conferma servono date nuove. UNICA e le altre configurazioni restano invariate.

## Guida alla lettura

Le prime cinque schede coprono precisione, numerosità, sovrapposizione e prova diretta sugli ETF. Le successive verificano ipotesi alternative e limiti. L’ordine esprime l’utilità per la prossima decisione di Perseo. Le proposte di prova sono adattamenti al progetto.

### 1. Precisione del vantaggio previsto

**Rohit Allena (2026)** · Review of Financial Studies · online 2025

[Confident Risk Premiums and Investments Using Machine Learning Uncertainties](https://doi.org/10.1093/rfs/hhaf087) · [SciSpace](https://scispace.com/papers/confident-risk-premiums-and-investments-using-machine-y9amui09mg8j?utm_source=chatgpt&utm_medium=tool)

Sulle azioni, le strategie che restringono gli acquisti e le vendite allo scoperto ai titoli con premi stimati più precisamente migliorano rendimento e Sharpe fuori campione rispetto alla selezione ordinaria.

**Applicazione a Perseo** — Stimare quanto varia il vantaggio previsto fra coppia proposta e coppia in carica quando si ristima il modello sugli stessi blocchi di mesi. Verificare se questa misura distingue le sostituzioni in profitto dopo i costi.

**Limite** — Lo studio stima l’incertezza del premio atteso. L’adattamento alla differenza tra coppie ETF è nostro. Una minore volatilità dei prezzi è un concetto diverso.

### 2. Quanti ETF conviene tenere

**Danica Pavlović, Boris Korenak, Mladenka Balaban (2025)** · Economic Analysis · tabelle 4 e 6

[Navigating Sector Momentum: Evaluating Performance in the US and Global ETFs for Retail Investors](https://library.ien.bg.ac.rs/index.php/ea/article/download/1936/1530/10140) · [SciSpace](https://scispace.com/papers/navigating-sector-momentum-evaluating-performance-in-the-us-7nbbb2p5p7gb?utm_source=chatgpt&utm_medium=tool)

Rotazione mensile per rendimento dei tre mesi precedenti, pesi geometricamente decrescenti. Sul paniere globale iShares il rendimento geometrico annuo lordo è 13,46% per un settore e 12,66% per tre. Lo Sharpe passa da 0,73 a 0,76. Per 3, 5, 7, 9 e 11 settori è sempre 0,76 alla precisione pubblicata.

**Applicazione a Perseo** — A ordine fisso, confrontare pesi decrescenti ed equiponderati, poi separare l’effetto della numerosità da quello del peso del favorito. Confrontare anche il rischio a parità di esposizione.

**Limite** — Gennaio 2009–settembre 2024. Costi e imposte esclusi. L’alfa annuo a cinque fattori della selezione di tre settori globali è 1,93% (p = 0,342). La tabella mostra valori selezionati di K. Qui uso il paniere globale iShares.

### 3. Diversificare le esposizioni

**Antonello Cirulli, Michal Kobak, Urban Ulrych (2024)** · Journal of Portfolio Management · online 2023

[Portfolio Construction with Hierarchical Momentum](https://infoscience.epfl.ch/entities/publication/0b7716c3-dac6-48a3-aa55-4e793896210a) · [SciSpace](https://scispace.com/papers/portfolio-construction-with-hierarchical-momentum-3u7p4kw3xg?utm_source=chatgpt&utm_medium=tool)

Su azioni internazionali gli autori combinano raggruppamento gerarchico e momentum. Riportano migliori risultati fuori campione e cali inferiori al netto dei costi rispetto ai controlli studiati.

**Applicazione a Perseo** — Dopo il controllo per ISIN, raggruppare le esposizioni prima di formare la rosa. Mantenere il favorito e verificare quanto vale il primo sfidante appartenente a un gruppo diverso.

**Limite** — ET28 aveva già un filtro sui gruppi noti. La differenza da isolare è il momento in cui si formano i gruppi, usando soltanto la storia disponibile a ogni data. Correlazione elevata e identità del prodotto sono due cose diverse.

### 4. Quanto è incerta la scelta del portafoglio

**Davide Ferrari, Alessandro Fulci, Sandra Paterlini (2025)** · Preprint · arXiv 2510.14988v1

[Selection Confidence Sets for Equally Weighted Portfolios](https://arxiv.org/html/2510.14988v1) · [SciSpace](https://scispace.com/papers/selection-confidence-sets-for-equally-weighted-portfolios-ix2xrxlnfjjv?utm_source=chatgpt&utm_medium=tool)

Il metodo costruisce un insieme di portafogli equiponderati compatibili con l’ottimo secondo una funzione di perdita. Nell’esempio della figura 1 su 17 industrie, una finestra di tre anni lascia 408 combinazioni indistinguibili al 5%.

**Applicazione a Perseo** — Nelle rose ammissibili, distinguere quante combinazioni restano plausibili e con quale frequenza è presente ciascuna esposizione. Per confrontare politiche mensili dinamiche usare anche lo studio di Hansen, Lunde e Nason.

**Limite** — Una grande incertezza sulla selezione non implica che occorra comprare più ETF. Il risultato riguarda insiemi equiponderati con una perdita scelta. I pesi variabili, le serie dipendenti e gli stop richiedono un adattamento.

### 5. Prevedibilità diretta degli ETF

**Zihan Gong, Sebastian Müller (2026)** · Journal of Empirical Finance

[On the predictability of ETF returns with technical predictors](https://doi.org/10.1016/j.jempfin.2026.101729) · [SciSpace](https://scispace.com/papers/on-the-predictability-of-etf-returns-with-technical-6313gsn6gg07?utm_source=chatgpt&utm_medium=tool)

Una foresta casuale addestrata su azioni globali ordina ETF azionari internazionali. Lo scarto medio tra portafogli è 0,76% lordo al mese, con statistica t pari a 2,76. Il potere predittivo è maggiore sugli ETF meno liquidi.

**Applicazione a Perseo** — Controllare se il segnale di momentum e volatilità resta visibile fra i primi strumenti acquistabili, con una sola posizione lunga aggiuntiva e costi realistici.

**Limite** — Già nella base di Perseo. Lo scarto pubblicato non è il rendimento netto atteso di una coppia. La replica completa richiede anche lo storico azionario di addestramento.

### 6. Attendibilità del modello nel tempo

**Ursina Sanderink (2026)** · Preprint · arXiv 2611.27992

[Per-Prediction Uncertainty Is Not a Regime Detector: A Detectability Bound and Two-Level Deployment for Cross-Sectional Equity Rankers](https://arxiv.org/abs/2611.27992) · [SciSpace](https://scispace.com/papers/per-prediction-uncertainty-is-not-a-regime-detector-a-tedmkqx8idmo?utm_source=chatgpt&utm_medium=tool)

In un universo tematico azionario, aggregare l’incertezza dei singoli titoli discrimina poco le date sfavorevoli. L’autrice studia separatamente il monitoraggio degli esiti di rango via via osservabili.

**Applicazione a Perseo** — Confrontare l’errore atteso del singolo sfidante con l’andamento recente della correlazione fra ranghi previsti ed esiti maturati. Valutare i due avvisi separatamente, prima di ipotizzare un intervento.

**Limite** — Un solo universo tematico, al più 100 azioni. L’avvertimento teorico vale sotto ipotesi precise sul cambiamento della relazione fra segnali ed esiti. Nessuna soglia da importare.

### 7. Una verifica in direzione opposta

**Yan Liu, Ye Luo, Zigan Wang, Xiaowei Zhang (2026)** · Preprint · arXiv 2601.00593v1

[Uncertainty-Adjusted Sorting for Asset Pricing with Machine Learning](https://arxiv.org/pdf/2601.00593) · [SciSpace](https://scispace.com/papers/uncertainty-adjusted-sorting-for-asset-pricing-with-machine-x3hldd9e8u0m?utm_source=chatgpt&utm_medium=tool)

Nella versione esaminata gli autori ordinano la parte lunga sul limite superiore della previsione, ottenuto aggiungendo un quantile dei residui assoluti. Il miglioramento riportato deriva soprattutto dalla riduzione della volatilità.

**Applicazione a Perseo** — Tenere separati incertezza della media prevista e ampiezza degli errori realizzati. Verificare se una graduatoria diversa cambia il rendimento relativo oppure soltanto il rischio.

**Limite** — Il limite superiore favorisce alcune previsioni con banda ampia. Usare il limite inferiore per comprare invertirebbe la regola del lavoro. Dati azionari USA.

### 8. Quando il momentum perde efficacia

**Simon Huang (2022)** · Review of Financial Studies · online 2021

[The Momentum Gap and Return Predictability](https://doi.org/10.1093/RFS/HHAB093) · [SciSpace](https://scispace.com/papers/the-momentum-gap-and-return-predictability-3i3xqmstbd?utm_source=chatgpt&utm_medium=tool)

Negli USA e in 21 mercati internazionali una maggiore distanza di rendimento tra vincitori e perdenti nel periodo di formazione anticipa profitti inferiori della strategia momentum.

**Applicazione a Perseo** — Misurare la distanza tra gruppi di testa e di coda nella rosa depurata dai duplicati. Controllare se spiega gli errori successivi oltre alla dispersione e ai differenziali già presenti in ET28.

**Limite** — Il divario fra due gruppi estremi non coincide con la distanza fra i primi due ETF. Il segno per una strategia di soli acquisti resta da verificare.

### 9. Graduatoria e primi posti

**Daniel Poh, Bryan Lim, Stefan Zohren, Stephen Roberts (2021)** · Journal of Financial Data Science

[Building Cross-Sectional Systematic Strategies by Learning to Rank](https://arxiv.org/abs/2012.07149) · [SciSpace](https://scispace.com/papers/building-cross-sectional-systematic-strategies-by-learning-46lmy28g7i?utm_source=chatgpt&utm_medium=tool)

Il confronto su azioni con rotazione mensile studia modelli che apprendono direttamente confronti fra coppie o intere classifiche. I risultati degli autori favoriscono questi metodi rispetto agli approcci convenzionali considerati.

**Applicazione a Perseo** — Confrontare con D_LIST e Ridge sulla stessa rosa. Misurare separatamente il valore perso scegliendo il primo candidato errato e il vantaggio rispetto al mantenimento della coppia.

**Limite** — Una migliore classifica complessiva può lasciare identici i primi posti. In Perseo esiste già un ordinamento per lista. Va specificata la differenza nel criterio di apprendimento.

### 10. Costo di sostituzione

**Robert Novy-Marx, Mihail Velikov (2019)** · Financial Analysts Journal

[Comparing Cost-Mitigation Techniques](https://rpc.cfainstitute.org/research/financial-analysts-journal/2019/0015198x-2018-1547057) · [SciSpace](https://scispace.com/papers/comparing-cost-mitigation-techniques-g41xomv64q?utm_source=chatgpt&utm_medium=tool)

Applicare criteri più severi per entrare che per mantenere una posizione riduce gli scambi conservando meglio l’esposizione ai segnali rispetto a diradare uniformemente i ribilanciamenti.

**Applicazione a Perseo** — A titolari e calendario invariati, usare una semplice regola di mantenimento come controllo del filtro probabilistico di F7. Misurare il controvalore scambiato, i costi e i vincitori scartati.

**Limite** — Le bande dei portafogli azionari non fissano una soglia valida per due ETF. Con zero cambi le due politiche possono coincidere.

### 11. Valore netto a rischio comparabile

**Theis Ingerslev Jensen, Bryan Kelly, Semyon Malamud, Lasse Heje Pedersen (2026)** · Review of Financial Studies

[Machine Learning and the Implementable Efficient Frontier](https://academic.oup.com/rfs/article/39/10/3035/8524346) · [SciSpace](https://scispace.com/papers/machine-learning-and-the-implementable-efficient-frontier-cxttivety62l?utm_source=chatgpt&utm_medium=tool)

Il lavoro integra i costi nella scelta dei pesi e confronta le combinazioni di rendimento netto e rischio conseguibili fuori campione.

**Applicazione a Perseo** — Confrontare ciascun numero di posizioni con un controllo a rischio simile e costi effettivi del conto. Tenere separati incremento di esposizione e miglioramento della selezione.

**Limite** — Le ipotesi istituzionali di impatto sul mercato vanno sostituite con gli attriti di Perseo. ET28 ha già esaminato la comparabilità del rischio.

### 12. Che cosa condividere fra panieri

**Oliver Hellum, Lasse Heje Pedersen, Anders Rønn-Nielsen (2023/2025)** · Working paper · SSRN 4620157

[How Global is Predictability? The Power of Financial Transfer Learning](https://www.aqr.com/Insights/Research/Working-Paper/How-Global-is-Predictability) · [SciSpace](https://scispace.com/papers/how-global-is-predictability-the-power-of-financial-transfer-1lndeyr8nz?utm_source=chatgpt&utm_medium=tool)

Su azioni internazionali emerge una forte componente comune. Il lavoro propone di stimare una correzione locale regolarizzata rispetto alla base globale.

**Applicazione a Perseo** — Confrontare con stima locale e aggregata, mantenendo fisse date, strumenti e periodo di calibrazione. Separare il trasferimento della graduatoria da quello della probabilità finale.

**Limite** — Un broker non è un Paese. EU e TR si sovrappongono. Leggere insieme al lavoro di Cakici e Zaremba e al protocollo ET60–61.

### 13. Quanto aggiungono i dati globali

**Nusret Cakici, Adam Zaremba (2026)** · Journal of Banking & Finance

[The more, the better? Predicting stock returns with local and global data](https://www.sciencedirect.com/science/article/pii/S0378426626000324)

Su tre decenni e 45 mercati azionari, in media il vantaggio della stima globale è limitato. I benefici si concentrano soprattutto nei mercati piccoli con rischio specifico elevato.

**Applicazione a Perseo** — Quantificare il contributo di ciascun paniere alla stima degli altri, a parità di calendario e duplicazioni. Confrontare con la semplice frequenza storica locale.

**Limite** — Confronto bibliografico aggiunto dalla rivista. I mercati e i metodi differiscono da quelli di Hellum e colleghi. Nessuno dei due lavori decide il peso da applicare a TR.

### 14. Continuità del percorso

**Zhi Da, Umit G. Gurun, Mitch Warachka (2014)** · Review of Financial Studies

[Frog in the Pan: Continuous Information and Momentum](https://doi.org/10.1093/RFS/HHU003) · [SciSpace](https://scispace.com/papers/frog-in-the-pan-continuous-information-and-momentum-2hctcmpti1?utm_source=chatgpt&utm_medium=tool)

Fra azioni con rendimento cumulato analogo, una progressione distribuita su molti giorni è associata a una maggiore persistenza rispetto a movimenti concentrati.

**Applicazione a Perseo** — Confrontare candidati con momentum e volatilità simili. Usare la continuità del percorso come criterio di spareggio e misurarne il contributo oltre ai segnali di qualità esistenti.

**Limite** — Il meccanismo di attenzione degli investitori può attenuarsi in un fondo diversificato. Continuità dei segni, volatilità e curvatura sono misure distinte.

### 15. Convessità del percorso mensile

**Huseyin Gulen, Michael Woeppel (2026)** · Journal of Financial and Quantitative Analysis · online 2025

[Price-Path Convexity and Short-Horizon Return Predictability](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/pricepath-convexity-and-shorthorizon-return-predictability/02CDE05B2C35A6D8E7581851B690F35D) · [SciSpace · bozza](https://scispace.com/papers/price-path-convexity-extrapolation-and-short-horizon-return-2capkwzp83?utm_source=chatgpt&utm_medium=tool)

Il lavoro pubblicato trova una relazione negativa fra convessità dei prezzi e rendimenti azionari successivi a breve. La misura è uno meno il rapporto fra il prezzo medio del mese e la media del primo e ultimo prezzo.

**Applicazione a Perseo** — Controllare l’equivalenza con le formule archiviate prima di proporre altre finestre. Per gli ETF a distribuzione occorre specificare il trattamento degli stacchi.

**Limite** — La scheda SciSpace rimanda alla bozza del 2021 con titolo e autori diversi. Qui uso la versione finale, equazione 1. I precedenti sulla curvatura di Perseo riducono la priorità.

### 16. Copertura delle caratteristiche

**Joachim Freyberger, Bjoern Hoeppner, Andreas Neuhierl, Michael Weber (2025)** · Review of Financial Studies · online 2024

[Missing Data in Asset Pricing Panels](https://doi.org/10.1093/rfs/hhae003) · [SciSpace](https://scispace.com/papers/missing-data-in-asset-pricing-panels-50muo3wfqo?utm_source=chatgpt&utm_medium=tool)

Gli autori usano medie condizionate e stima ponderata per conservare osservazioni con rendimento noto ma caratteristiche mancanti. Documentano migliori previsioni fuori campione nella loro applicazione.

**Applicazione a Perseo** — Distinguere prezzo assente, caratteristica incompleta e archivio di calibrazione insufficiente. Mostrare separatamente risultati su date comuni e copertura aggiuntiva.

**Limite** — Non giustifica l’invenzione di prezzi, scambi o esiti mancanti. ET59 esclude l’imputazione. Qui interessa la diagnosi della perdita di copertura.

### 17. Evidenza contraria sul momentum

**Ding Du, Karen C. Denning, Xiaobing Zhao (2014)** · Journal of Asset Management

[Market states and momentum in sector exchange-traded funds](https://doi.org/10.1057/JAM.2014.24) · [SciSpace](https://scispace.com/papers/market-states-and-momentum-in-sector-exchange-traded-funds-4k4evdkre3?utm_source=chatgpt&utm_medium=tool)

Gli autori non trovano un premio affidabile del momentum sui loro ETF settoriali nel periodo successivo al 2000, neppure condizionando sullo stato di mercato.

**Applicazione a Perseo** — Usare una rotazione semplice e una posizione di riferimento come controlli. Riportare anche gli intervalli in cui prevale il mantenimento.

**Limite** — Il campione e la costruzione sono diversi da Pavlović e colleghi. La divergenza aiuta a stabilire quali risultati richiedono verifica su altri periodi.

### 18. Confrontare molte varianti

**Peter R. Hansen, Asger Lunde, James M. Nason (2011)** · Econometrica

[The Model Confidence Set](https://doi.org/10.3982/ECTA5771) · [SciSpace](https://scispace.com/papers/the-model-confidence-set-4l6xe5phgf?utm_source=chatgpt&utm_medium=tool)

Il Model Confidence Set conserva le alternative che i dati non consentono di eliminare rispetto alle migliori, per una perdita definita. Un insieme ampio segnala scarsa capacità di discriminare.

**Applicazione a Perseo** — Confrontare poche politiche congelate sugli stessi mesi usando le loro perdite nette appaiate. Conservare separatamente i risultati per paniere e la dipendenza temporale.

**Limite** — Non corregge da solo le idee scelte dopo avere letto lo storico. Le politiche rimaste non sono dimostrate equivalenti. Serve conferma su mesi nuovi.

## Metodo e tracciabilità

Ricerca mirata in SciSpace con domande in inglese su rotazione mensile di ETF, ampiezza della selezione, ordinamento, incertezza delle previsioni, apprendimento fra mercati, qualità della traiettoria, dati mancanti, costi e confronto fra modelli. La selezione privilegia strumenti negoziabili o procedure verificabili con i dati già disponibili. Include risultati contrari ed esclude il conteggio ripetuto delle diverse versioni. È una rassegna ragionata, senza pretesa di esaustività.

Diciassette schede provengono da SciSpace. Il confronto di Cakici e Zaremba è stato aggiunto dalla rivista. Sono stati controllati i metadati e, secondo disponibilità, gli abstract editoriali o i testi originali. Per i risultati numerici principali si vedano Pavlović e colleghi, tabelle 4 e 6, Ferrari e colleghi, figura 1, e Gong e Müller, abstract della rivista. Per il verso dell’ordinamento di Liu e colleghi si veda pagina 4 del preprint. Le date delle annate possono differire dalla prima pubblicazione online. Il CSV riporta gli identificativi delle versioni consultate e i collegamenti di ricerca.

Fonti interne di base fissate alla [revisione 2cc870a](https://github.com/AM1975MA/Test/commit/2cc870a5053cb263540d6222ed9c8dfe14c327fd) · [Base del progetto](https://github.com/AM1975MA/Test/blob/2cc870a5053cb263540d6222ed9c8dfe14c327fd/research/perseo_20261124/BASE_PROGETTO_ETF.md) · [Controlli sulla curvatura](https://github.com/AM1975MA/Test/blob/2cc870a5053cb263540d6222ed9c8dfe14c327fd/docs/perseo/SEGNALI.md) · [Estensione ET62B](https://github.com/AM1975MA/Test/blob/2cc870a5053cb263540d6222ed9c8dfe14c327fd/docs/perseo/esperimenti/2026-12-16_ET62B_v1.md). Questa nota registra soltanto la rassegna. Per riprendere gli esperimenti consultare lo stato corrente del ramo.
