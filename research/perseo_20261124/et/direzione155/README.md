# Perseo · Previsione della direzione degli ETF

19 dicembre 2026 · Rassegna mirata, verifica delle scale e programma di ricerca dopo ET155

**Decisione.** Tenere UNICA come riferimento ed E14 in osservazione. Conservare il percentile tra ETF della stessa data come candidato per ordinare i titoli. Misurare separatamente il rischio comune di ribasso e la probabilità di sovraperformare. Il confronto non giustifica cambi di peso o nuovi veti.

## Domanda e fonti

Quali metodi aiutano a prevedere il segno del rendimento di un ETF prima dell’ordine e quali aiutano solo a scegliere tra ETF? Tre ricerche SciSpace, 60 risultati prima della deduplicazione, 16 lavori selezionati per diversità di ipotesi e rilevanza. Sei studi direttamente sugli ETF e dieci su azioni, mercati, futures o metodi. La rassegna è mirata, non sistematica. Include articoli, documenti di lavoro e preprint. Le date in bibliografia identificano le versioni indicizzate, che possono precedere la pubblicazione finale.

Ho usato le schede e gli abstract SciSpace, le estrazioni disponibili e i passaggi tecnici dei documenti di progetto S01, S04 e S16. Ho verificato i risultati centrali con le schede editoriali. Le fonti non hanno tutte lo stesso livello di dettaglio. Non confronto direttamente accuracy riportate su mercati, orizzonti e criteri differenti.

## Quattro conclusioni dalla letteratura

**1. Il bersaglio viene prima del modello.** Gong e Müller ordinano ETF internazionali per rendimento relativo. Liew e Mayster affrontano invece il verso del prezzo. Bastos e coautori introducono un confronto severo con la classe maggioritaria. I tre risultati sono compatibili. Se tutti perdono, scegliere chi perde meno è un successo di graduatoria ma non un acquisto profittevole. Il risultato di ET63 sulla coppia non prova di saper prevedere il segno. [Gong e Müller](https://doi.org/10.1016/j.jempfin.2026.101729) · [Bastos et al.](https://doi.org/10.3390/math14183318)

**2. Distinguere movimento comune e differenze individuali.** Nell’ET151 giornaliero il modello completo separa rialzi e ribassi estremi con AUC aggregata 0,532 / 0,611 / 0,523, ma nella stessa data 0,497 / 0,513 / 0,482. Il bersaglio è il rendimento dall’apertura seguente alla quinta chiusura, condizionato ex post a |r| ≥ 4%. “Stessa data” riguarda l’allineamento dei segnali. Non significa previsione intraday. L’AUC giornaliera usa solo le date con entrambi i segni estremi. La differenza fra le misure suggerisce di isolare il regime di mercato, ma non ne dimostra da sola la causa.

**3. Un evento forte può andare in entrambe le direzioni.** Una maggiore dispersione può aumentare entrambe le probabilità di coda lasciando quasi invariato il segno. Il lavoro di Brou e Luger suggerisce di stimare congiuntamente ampiezza e segno. Per ogni fascia di ampiezza k, stimare P(k|X) e P(r>0|k,X) sugli esiti maturi. Prima dell’ordine usare la somma dei prodotti sulle fasce. Per il rendimento atteso, moltiplicare anche per le ampiezze medie condizionate separatamente al segno. Un modello valutato solo sugli estremi futuri non è ancora una regola d’ingresso. [Brou e Luger](https://doi.org/10.1016/j.jbankfin.2026.107716)

**4. Cercare informazione disponibile prima dell’ordine.** La priorità va alle esposizioni dei componenti, alla diffusione tra mercati e alla parte inattesa dei flussi. Sono ipotesi distinte da altre trasformazioni del prezzo. Un fondo quotato in Europa può contenere azioni USA. Usare orari effettivi di disponibilità e fusi locali. Le pubblicazioni dei flussi, le rettifiche e le composizioni correnti non possono essere retrodatate. [Xu et al.](https://doi.org/10.1111/fima.12396) · [Nyberg e Pönkä](https://www.sciencedirect.com/science/article/abs/pii/S0264999316301766)

## Controllo delle scale

Il rendimento semplice P₂/P₁ − 1 è una frazione. 0,02 equivale al 2%. Il log-rendimento log(P₂/P₁) è adimensionale e si somma nel tempo. Un rialzo del 2% ha lo stesso impatto percentuale su ETF da 10 e 1.000, ma è meno insolito per un ETF con volatilità giornaliera del 3% che per uno allo 0,5%. Lo z-score rispetto a tutto il mercato e quello rispetto alla storia del ticker rispondono a domande diverse.

| Codice verificato | Trattamento | Limite |
|---|---|---|
| ET140–144, moduli di previsione e controllo | Medie e dispersioni sul passato, limiti tipici ±3, rendimenti da rapporti di prezzi e ranghi | La standardizzazione tra osservazioni non equivale a quella specifica per ETF |
| ET145 e ET147S | Assi da log-prezzi, volatilità, normalizzazione con RMS ritardata. ET147S scala sulle date mature con pesi per data e limiti ±4 | La stabilità dipende da finestra e pavimenti |
| ET148 | Rendimento logaritmico a 5 sedute diviso per volatilità a 63 sedute ritardata di 5, minimo 0,5% al giorno, e radice di 5. Tag e contesti discreti | Le soglie economiche assolute restano intenzionali |
| ET149–151 | Sequenze in unità di volatilità, rapporti, angoli, indicatori binari, limiti ±3. ET150–151 usano anche cinque log-rendimenti giornalieri moltiplicati per 80 e limitati a ±3 | Lo stesso fattore fisso per tutti tronca variazioni oltre ±3,75% log. Mediane, interazioni e frequenze non hanno tutte varianza unitaria |
| ET152–153 | Riutilizzo dei segnali e simulazione dei conti, contributi in rapporto al capitale | Prezzi di esecuzione, costi e liquidità devono conservare le loro unità |
| ET154–155 | 14 variabili, rendimenti semplici a 5/21/63 sedute, drawdown relativo, volatilità logaritmica, ranghi relativi, probabilità, indicatore di assenza. Media e deviazione per mercato sul solo training, imputazione con media, limiti ±4 | Peso delle date proporzionale agli idonei nel ramo uniforme. Le variabili non sono tutte corrette per la volatilità individuale |

Controllo mirato dei moduli recenti e della loro catena. Non certifica tutti i layer originari né tutti i test storici. Non risultano livelli nominali di prezzo tra i 14 regressori verificati. La prova di invarianza moltiplica l’intera serie di aperture e chiusure di ogni ticker per 0,01, 10 o 100. Su 58.030 ETF-piano lo scarto massimo fra le sei grandezze ricalcolate è inferiore a 5×10⁻¹⁶. Le previsioni a monte sono congelate. Questo non testa split non rettificati, dividendi, cambi variabili, qualità dei volumi o calendari incompleti.

**Copertura.** Tra 37.519 previsioni, i due segnali ET151 mancano insieme 4.905 volte, di cui 4.601 TR, 301 EU e 3 USA. ET155 li imputa e segnala l’assenza. Mancano separatamente 292, 268, 279 rendimenti a 5, 21, 63 sedute. Il pavimento dello 0,5% nella sensibilità per volatilità interessa 376 / 736 / 8.034 osservazioni USA / EU / TR. Questi dati richiedono un’analisi per anzianità e liquidità prima di attribuire ogni differenza alla sola scala.

## Prova eseguita

[Protocollo fissato prima del confronto](https://github.com/AM1975MA/Test/blob/bb9e8b27ae5c55781076deba21d99b8a947edbea/docs/perseo/esperimenti/2026-12-19_audit_normalizzazione.md). Universo P01 dal 2022, gennaio 2024–ottobre 2026 in valutazione. Logistica con C=0,1 per mercato, memoria crescente, solo esiti con fine strettamente anteriore alla decisione. Bersaglio r<0 fra apertura del piano e successiva apertura nativa, anche intermedia in TR. Previsione di perdita, con zero nella classe non negativa. Modello uniforme ET155 riprodotto su 37.519 righe con differenza massima 5,6×10⁻¹⁶. Esiti osservabili 37.081, assenti 3 EU e 435 TR. Le 191 scelte UNICA coperte sono un sottoinsieme delle 201 posizioni, le altre dieci restano fuori dalla misura.

**Brier a pari peso per data, più basso è meglio.** Confronto tra probabilità e indicatore di perdita. La frequenza è quella di tutte le osservazioni mature del mercato. Non è stimata a posteriori sul sottoinsieme valutato.

| Tutti gli idonei | USA | EU | TR |
|---|---:|---:|---:|
| Frequenza storica | 0,24654 | 0,24394 | 0,25363 |
| Unità originali, rendimenti già relativi | 0,24656 | 0,24194 | 0,25876 |
| Z-score ET155 | 0,24761 | 0,24466 | 0,26450 |
| Rendimenti e drawdown corretti per volatilità, poi z-score | 0,25423 | 0,24330 | 0,26451 |
| Percentili per mercato e data, poi z-score | 0,24188 | 0,24280 | 0,25429 |
| Storia del ticker, poi z-score, verifica successiva | 0,25387 | 0,25313 | 0,26320 |

Per il rischio si usa σ63 con pavimento 0,005 moltiplicato per la radice della durata, 63 per il drawdown. Per i ranghi si usa tutta la sezione idonea nota al segnale, preservando il flag di assenza. La verifica aggiuntiva per ticker usa almeno sei piani precedenti disponibili per variabile, storia espansiva e nessun dato della riga corrente nella media o deviazione individuale. Storia insufficiente o deviazione nulla portano a imputazione sul training. In TR per i segnali giornalieri si arriva al 23% di assenze dopo questa trasformazione. Il confronto a C fisso modifica anche la penalizzazione effettiva dei coefficienti.

| Primi 10 R | USA | EU | TR |
|---|---:|---:|---:|
| Esiti / date con segni misti | 340 / 33 | 340 / 31 | 339 / 25 |
| AUC nella data, z-score ET155 | 0,538 | 0,506 | 0,452 |
| AUC nella data, percentili | 0,618 | 0,555 | 0,598 |
| AUC nella data, ordine ORIG | 0,532 | 0,509 | 0,509 |
| Brier z-score | 0,25950 | 0,26890 | 0,28885 |
| Brier percentili | 0,24791 | 0,24175 | 0,26244 |
| Brier frequenza | 0,24935 | 0,24191 | 0,25328 |

L’AUC confronta ETF con esiti opposti nello stesso piano e poi media le date ammissibili. Non è la percentuale di operazioni vincenti. Le bande descrittive al 95% da 5.000 ricampionamenti circolari di tre date per ΔBrier percentili meno z-score sono [−0,0301, +0,0054], [−0,0479, −0,0070], [−0,0593, +0,0073]. Per ΔAUC, analisi successiva, sono [+0,0054, +0,1654], [−0,0831, +0,1617], [−0,0003, +0,3254]. Nessuna correzione per i numerosi confronti. Nessun vantaggio Brier dei percentili contro la frequenza resta distinto da zero nei primi dieci. In EU quasi tutto il progresso riassorbe lo svantaggio del modello precedente.

**Sui titolari UNICA** il Brier dei percentili vale 0,25752 / 0,25471 / 0,26816 contro 0,24594 / 0,23956 / 0,25089 della frequenza. Solo 5 / 12 / 9 piani hanno entrambi i segni rappresentati. Il valore della scelta interna alla coppia resta indeterminato. Occorre anche confrontare i due rendimenti quando entrambi sono positivi o negativi. Nessun nuovo CAGR è stato calcolato e nessuna regola operativa è stata modificata.

## Linea di ricerca proposta · ET156–160

Le prove seguenti sono proposte. La diagnosi appena descritta non avvia ET156. Rimangono fermi R, F7, pesi, stop e motore del conto. Mantenere tutto lo storico disponibile, registrare i valori mancanti e le revisioni, usare solo target maturi e salvare lo stato a ogni piano.

**ET156 · Separare le domande e verificare la selezione.** A controllare tempo di pubblicazione, split, valuta di negoziazione, distribuzioni, duplicazioni di esposizione e anzianità. B ripetere su tutti gli idonei le due rappresentazioni di partenza, percentili e z-score. C aggiungere una rappresentazione doppia con percentile e livello di volatilità conservati, senza ricercare ulteriori combinazioni. D calibrare separatamente universo, primi 50, 20, 10 e titolari con stime ricondotte verso la media comune quando ci sono pochi dati. Solo previsioni storiche prodotte fuori campione per la calibrazione. E valutare le tre domande con bersagli distinti, segno assoluto, superamento della mediana del paniere e differenza di rendimento tra due candidati. Per quest’ultima includere anche le coppie con lo stesso segno. Non attribuire a un ETF un rendimento futuro della mediana fra le variabili.

**ET157 · Mercato comune e contributo specifico.** Stimare a parte il movimento comune del paniere e lo scarto di ogni ETF. Usare un indice negoziabile definito prima della prova o un aggregato a pesi noti, escludendo la famiglia del titolo studiato. Stimare le sensibilità solo sul passato. Confrontare mercato da solo, scarto da solo e ricomposizione. Per il segno assoluto ricombinare le distribuzioni congiunte o scenari appaiati per data, senza sommare probabilità. Valutare se il mercato aiuti l’ingresso e lo scarto aiuti l’ordine dei titoli.

**ET158 · Distribuzione delle due code.** Sviluppare su storico maturo la decomposizione di Brou e Luger. Misurare separatamente rialzo forte, ribasso forte e fascia ordinaria, distinguendo eventi a 5 e 21 sedute dai periodi nativi. Confrontare con logistica diretta, frequenza, volatilità sola e modello ET151. Verificare probabilità e severità delle opportunità perse, soprattutto quando il modello vorrebbe ridurre una posizione. Per i casi estremi usare anche precisione e richiamo a uguale numero di avvisi.

**ET159 · Informazione nuova.** Prima diffusione dei mercati già chiusi e ampiezza della partecipazione dei componenti con composizione storica, poi flussi inattesi solo se disponibili con orario documentabile. Una famiglia alla volta, sulla stessa copertura del controllo. Volumi come log-rapporti alla mediana precedente, flussi rapportati al patrimonio precedente, spread in punti base. I dati strutturalmente assenti richiedono un indicatore esplicito. Non sostituire i flussi mancanti con variazioni di volume. Escludere dal test causale fonti con data di pubblicazione incerta.

**ET160 · Verifica economica e prospettica.** Una sola specifica congelata prima dei piani nuovi. Controlli di frequenza, classe maggioritaria, momentum semplice, ORIG, UNICA ed E14. Predizioni anche quando si decide di non agire. Confronto a pari esposizione, frequenza di intervento e costi, con stress e sensibilità ai tre episodi migliori. Valutare separatamente ogni mercato. Prima di aprire la verifica calcolare la numerosità richiesta sulla variabilità dei differenziali mensili e fissare il criterio di arresto. Nessuna promozione con pochi mesi o scelte rare.

**Criterio per proseguire.** Richiedere Brier migliore del riferimento semplice e del modello congelato su dati nuovi, con intervalli appaiati a blocchi per data e controllo delle ipotesi multiple. Per la sola graduatoria usare il vantaggio tra coppie rispetto a ORIG e al momentum, senza imporre che i due rendimenti abbiano segni diversi. Per il conto richiedere valore netto incrementale dopo costi, verificando i vincitori penalizzati e il drawdown. Presentare risultati inconclusivi se manca potenza. Definire prima del test eventuali soglie di beneficio economico, senza sceglierle dai risultati di questa diagnosi.

## Bibliografia ragionata

**D01 · Z. F. Gong (2026)** · [On the predictability of ETF returns with technical predictors](https://scispace.com/papers/on-the-predictability-of-etf-returns-with-technical-6313gsn6gg07)

Gong e Müller trasferiscono indicatori tecnici da azioni internazionali a ETF azionari. Il risultato riguarda la capacità di ordinare la sovraperformance, con rendimenti lordi. Verificare contro momentum e contro una rosa a rischio simile prima di assumere di saper prevedere il segno.

**D02 · Hossein Pirayesh (2026)** · [Forecasting Daily Price Movements of ETFs Using a Bayesian-Optimized Dynamic Sliding Window Size Approach](https://scispace.com/papers/forecasting-daily-price-movements-of-etfs-using-a-bayesian-idfqdrvyvwy8)

Pirayesh e Sallan scelgono la finestra su una validazione interna per una SVM su ETF USA. Preprint. Una finestra mobile scarterebbe storia. In Perseo confrontare invece una calibrazione per regime con la stima cumulativa, senza eliminare esempi.

**D03 · Edson Vinícius Pontes Bastos (2026)** · [Statistical Accuracy, Economic Value and Model Instability in ETF Return Forecasting: A Comparison Across Developed and Emerging Markets](https://scispace.com/papers/statistical-accuracy-economic-value-and-model-instability-in-rf7co2468o67)

Bastos e coautori confrontano EWZ e IVV su 1, 5 e 21 sedute, con test successivo al 2022. Nessun modello batte il classificatore di maggioranza nella loro griglia. Due ETF non rappresentano tutto P01. Inserire una previsione costante tra i controlli.

**D04 · Raphael P. B. Piovezan (2022)** · [Machine learning method for return direction forecasting of Exchange Traded Funds using classification and regression models](https://scispace.com/papers/machine-learning-method-for-return-direction-forecasting-of-3vf0orx1)

Piovezan e Andrade Junior studiano il segno degli ETF usando le serie dei componenti. Preprint. I risultati selezionati non sono una promessa di rendimento. Servono pesi e composizioni noti a ogni data, inclusi titoli poi usciti.

**D05 · Jim Kyung-Soo Liew (2017)** · [Forecasting ETFs with Machine Learning Algorithms](https://scispace.com/papers/forecasting-etfs-with-machine-learning-algorithms-17m78qjmfw)

Liew e Mayster usano rendimenti, volumi e calendario su ETF liquidi. I risultati sono più favorevoli a uno–tre mesi che a pochi giorni. Circa cinque anni di dati. Non trasferire una precisione da un orizzonte all’altro.

**D06 · Liao Xu (2022)** · [Are the flows of Exchange‐Traded funds informative?](https://scispace.com/papers/are-the-flows-of-exchange-traded-funds-informative-2l7myqxw)

Xu, Yin e Zhao separano il flusso inatteso da market making e arbitraggio. Il segnale riguarda la giornata seguente. Volume di scambio e creazioni nette sono grandezze diverse. La disponibilità originaria del dato decide se sia utilizzabile.

**D07 · Janis Becker (2018)** · [Directional predictability of daily stock returns](https://scispace.com/papers/directional-predictability-of-daily-stock-returns-31n9uoi4ed)

Becker e Leschinski separano la selezione del modello dal test giornaliero 2004–2017 su azioni del Dow. Trovano prevedibilità in certi periodi. Campione azionario e regimi specifici limitano il trasferimento.

**D08 · Henri Nyberg (2015)** · [International Sign Predictability of Stock Returns: The Role of the United States](https://scispace.com/papers/international-sign-predictability-of-stock-returns-the-role-3453rg016i)

Nyberg e Pönkä studiano il segno USA con dieci mercati esteri tramite modelli binari congiunti. La diffusione temporale è un’ipotesi utile per EU. Una chiusura USA ancora futura rispetto al segnale europeo è vietata.

**D09 · Peter Christoffersen (2003)** · [Financial Asset Returns, Direction-of-Change Forecasting, and Volatility Dynamics](https://scispace.com/papers/financial-asset-returns-direction-of-change-forecasting-and-23qwqio5ge)

Christoffersen e coautori collegano volatilità e probabilità del segno quando il rendimento atteso è diverso da zero. La relazione è non lineare. Un buon modello di volatilità da solo può dare probabilità quasi simmetriche.

**D10 · Peter Christoffersen (2006)** · [Direction-of-Change Forecasts Based on Conditional Variance, Skewness and Kurtosis Dynamics: International Evidence](https://scispace.com/papers/direction-of-change-forecasts-based-on-conditional-variance-2rvyu4fdsb)

Il lavoro sul segno con varianza, asimmetria e curtosi condizionali trova benefici probabilistici in mercati azionari sviluppati. Stimare le code con regolarizzazione e confrontarle con la sola volatilità. I momenti alti su pochi dati sono instabili.

**D11 · Arsène Brou (2026)** · [A new decomposition approach to modeling financial returns: Conditioning sign on magnitude](https://scispace.com/papers/a-new-decomposition-approach-to-modeling-financial-returns-gqj2i5orhmeh)

Brou e Luger stimano la distribuzione dell’ampiezza e il segno condizionato all’ampiezza. Test mensile sul rendimento in eccesso del mercato USA. Per un avviso ex ante occorre integrare su ampiezze previste, senza passare al modello il modulo futuro osservato.

**D12 · Oliver Linton (2003)** · [A Quantilogram Approach to Evaluating Directional Predictability](https://scispace.com/papers/a-quantilogram-approach-to-evaluating-directional-2u76pmble9)

Linton e Whang propongono il quantilogramma per misurare dipendenze fra superamenti di quantili. Utile per verificare se gli errori di coda si raggruppano. Una dipendenza statistica non quantifica il guadagno negoziabile.

**D13 · Daniel Poh (2020)** · [Building Cross-Sectional Systematic Strategies By Learning to Rank](https://scispace.com/papers/building-cross-sectional-systematic-strategies-by-learning-4tlx050ibz)

Poh e coautori ottimizzano direttamente la graduatoria trasversale. Misurare qualità ai primi posti e risultato dopo turnover. ET147S ha già provato LambdaRank, quindi ripeterlo sulle stesse variabili aggiungerebbe poco.

**D14 · Abby Kim (2016)** · [Time Series Momentum and Volatility Scaling](https://scispace.com/papers/time-series-momentum-and-volatility-scaling-3u2qbvo2cx)

Kim, Tse e Wald mostrano su futures quanto il ridimensionamento per volatilità contribuisca al risultato del momentum. Separare scala delle variabili, scala del target e peso investito. Non sono la stessa operazione.

**D15 · Wee Ling Tan (2023)** · [Spatio-Temporal Momentum: Jointly Learning Time-Series and Cross-Sectional Strategies](https://scispace.com/papers/spatio-temporal-momentum-jointly-learning-time-series-and-3655wpft)

Tan e coautori combinano informazione temporale e trasversale su azioni e futures, considerando anche il turnover. Motivano la prova di due componenti distinte. Portabilità agli ETF ancora da dimostrare.

**D16 · Dashan Huang (2019)** · [Time-Series Momentum: Is It There?](https://scispace.com/papers/time-series-momentum-is-it-there-2lxje4wqb9)

Huang e coautori confrontano il momentum temporale con una semplice media storica. Una strategia redditizia può non dimostrare abilità sul segno. Controllare dipendenze tra titoli e periodi prima di usare la numerosità del pannello.

## Tracciabilità

Query SciSpace eseguite

- Exchange traded funds ETF return direction prediction sign out-of-sample ETF flows technical indicators
- Directional predictability financial time series sign forecasting equity returns probability out of sample Christoffersen Diebold
- Volatility scaled time series momentum cross sectional return predictability machine learning standardization rank normalization stocks out of sample

Archivio dati della diagnosi incluso nel pacchetto con previsioni, misure mensili, bande, controlli delle scale, script e istruzioni. Il ramo di origine dei dati è [Test dopo ET155](https://github.com/AM1975MA/Test/tree/fec104e96c88b302e5e0057cb0274fd8787b429c/research/perseo_20261124/et). La replica integrale richiede il pacchetto privato dei prezzi.
