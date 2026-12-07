# Perseo · Le barre giornaliere aiutano a scegliere il prossimo ETF vincente?

7 dicembre 2026. **Nessuna delle tre nuove feature giustifica una modifica a U109 sui tre panieri.** Il limite più evidente è direzionale. Negli USA e su Trade Republic, tra gli ETF ai quali il controllo assegna le probabilità di vittoria più alte, il decile peggiore è frequente almeno quanto il migliore. Anche un modello costruito appositamente per distinguere questi due esiti rimane sotto la soglia fissata per l’adozione.

## Che cosa si poteva conoscere prima dell’ordine

| Feature | Calcolo alla chiusura già disponibile | Informazione cercata |
|---|---|---|
| Pressione prezzo-volume | Su 21 sedute, differenza tra la posizione media della chiusura nell’intervallo minimo-massimo ponderata per il volume relativo e la stessa media semplice. Il volume è normalizzato rispetto alla propria mediana a 63 sedute. | Se l’ETF tende a chiudere verso i massimi proprio nelle sedute più scambiate. |
| Continuità intraday–apertura | Correlazione su 63 coppie complete fra rendimento intraday e variazione dalla chiusura all’apertura successiva, entrambi al netto del benchmark. | Se l’apertura successiva ha storicamente confermato il movimento relativo della seduta. |
| Tenuta nei ribassi | Su 126 sedute si stima il beta dell’ETF. Nei giorni del peggior quintile del benchmark si calcola il rendimento residuo medio, rapportato alla deviazione standard dei residui. | Se l’ETF ha retto meglio di quanto avrebbe fatto prevedere la sua normale esposizione al mercato. |

Il controllo BASE parte dalla probabilità archiviata di DIREZIONE e aggiunge mercato, posizione media della chiusura, volume relativo, rendimento medio intraday, gap medio, beta e volatilità residua. Il confronto verifica quindi se le tre relazioni aggiungono qualcosa alle grandezze semplici già disponibili. Il volume osservato è quello delle barre dell’archivio. I flussi di sottoscrizione e rimborso degli ETF richiederebbero altri dati.

## Capacità predittiva sul prossimo piano

Il modello si ristima ogni mese usando soltanto esiti già maturi prima dell’inizio del mese, dopo almeno 12 mesi disponibili per l’addestramento. Dal gennaio 2023 ha emesso 53.760 previsioni ETF-piano. Sono valutabili 50.756 esiti, distribuiti su 44 piani USA (2.946 esiti), 42 europei (4.090) e 57 TR (43.720). Le metriche danno uguale peso ai piani all’interno di ciascun paniere. Una stessa data può contribuire a più panieri.

La tabella riporta la riduzione percentuale dell’errore di Brier rispetto a BASE per la probabilità di finire nel miglior decile al piano successivo. Un numero positivo indica un miglioramento. La soglia fissata prima del test era +2% in ciascun mercato, con intervallo simultaneo favorevole e verifica nei due sottoperiodi.

| Feature aggiunta | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Pressione prezzo-volume | −0,0158% | +0,0214% | +0,0059% |
| Continuità intraday–apertura | −0,0125% | −0,0026% | −0,0163% |
| Tenuta nei ribassi | −0,0025% | +0,0075% | −0,0124% |
| Tutte e tre | −0,0308% | +0,0257% | −0,0229% |

La pressione migliora di 0,00027, 0,00031 e 0,00009 la correlazione di rango tra previsione e rendimento futuro. Nei primi tre ETF selezionati intercetta almeno un vincitore in 22 piani USA su 44, 25 europei su 42 e 37 TR su 57. Il controllo ne intercetta rispettivamente 21, 27 e 37. [Metriche per paniere](risultati/metriche_predittive.csv) · [Esiti per piano](risultati/metriche_per_piano.csv)

## Quali ordini cambiano e quanto rendono

La regola economica esamina soltanto le sostituzioni proposte dal COMBINATO. BASE accetta lo sfidante quando gli assegna una probabilità di vittoria superiore a quella del titolare. Per le varianti con nuove feature, il vantaggio deve anche aumentare rispetto a BASE sulla scala dei log-odds. In assenza di stima si segue U109. Il conto conserva allocazioni, stop e riserva nativi e include 15 punti base per lato più un’unità monetaria per ordine, prima delle imposte. I CAGR includono tutti gli 82 intervalli dal 2 gennaio 2020 al 2 novembre 2026, quindi anche i periodi iniziali comuni.

| CAGR netto dei costi simulati | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| U109 | 44,53% | 19,85% | 25,57% |
| COMBINATO precedente | 42,25% | 17,29% | 29,26% |
| BASE, controllo senza le nuove feature | 40,76% | 17,45% | 30,28% |
| Pressione prezzo-volume | 40,98% | 20,13% | 28,20% |
| Continuità intraday–apertura | 38,77% | 18,40% | 27,84% |
| Tenuta nei ribassi | 42,62% | 18,37% | 27,58% |
| Tutte e tre | 39,18% | 19,01% | 27,95% |

- **USA.** La pressione accetta 16 sostituzioni su 32 contro 31 del controllo. Guadagna 0,22 punti di CAGR rispetto a BASE e perde 3,55 punti rispetto a U109. La perdita massima dal picco passa dal 27,79% di U109 al 31,60%.
- **Europa.** La pressione accetta 12 proposte su 30 contro 30 del controllo e guadagna 2,69 punti su BASE. Il vantaggio rispetto a U109 è però di soli 0,29 punti. Escludendo gli intervalli iniziati nel 2025, la differenza diventa −0,03 punti.
- **Trade Republic.** La pressione accetta 17 proposte su 40 contro 40 del controllo. Il suo CAGR supera U109 di 2,63 punti. Il controllo senza pressione supera U109 di 4,71 punti, quindi aggiungere il filtro costa 2,08 punti nel confronto diretto. Anche il COMBINATO originario otteneva un CAGR più elevato.

Un controllo descrittivo tiene fisso il numero di decisioni per anno. Sugli episodi per cui è disponibile il controfattuale netto isolato, il vantaggio medio della pressione rispetto alla scelta casuale dello stesso numero di proposte è di +0,77 punti di log-rendimento per episodio negli USA, +0,73 in Europa e −0,09 su TR. L’unità è il singolo episodio. Il conto completo incorpora anche l’interazione tra operazioni successive. [Scenari, ritardo e costi](risultati/scenari.csv) · [Sostituzioni accettate](risultati/cambi.csv) · [Confronto a pari numero annuo](risultati/selezione_a_pari_numero.csv)

## Dove il modello confonde rialzo e ribasso

Per ciascun piano abbiamo selezionato il quinto degli ETF con probabilità BASE più alta di entrare nel decile migliore. La tabella mostra la quota media che, al piano successivo, finisce effettivamente in ciascuno dei due decili estremi.

| Esito del quinto più promettente | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Finisce nel miglior decile | 24,3% | 27,5% | 23,3% |
| Finisce nel peggior decile | 25,6% | 21,0% | 25,3% |

Abbiamo quindi fissato una seconda prova dopo questa diagnosi. Per ogni ETF si conserva la probabilità archiviata di finire in uno dei due estremi e si ristima la probabilità condizionata che sia l’estremo superiore. Lo stesso modello e la stessa regola di ordine vengono confrontati con e senza le tre feature.

| Effetto di aggiungere le tre feature | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Riduzione relativa del Brier sul segno, tra gli estremi | +0,176% | +0,199% | −0,441% |
| Riduzione relativa del Brier sul miglior decile, su tutti gli ETF | −0,033% | +0,034% | −0,051% |
| CAGR del controllo direzionale | 43,12% | 17,76% | 29,60% |
| CAGR con le tre feature | 43,54% | 18,73% | 29,16% |
| Scelte diverse dal controllo direzionale | 4 su 32 | 5 su 30 | 3 su 40 |

La prova condizionale è esplorativa, perché nasce dall’analisi dello stesso storico. I 12 contrasti aggiuntivi sono stati riuniti ai 48 iniziali. **Tutti i 60 intervalli simultanei al 95% comprendono zero.** Il ricampionamento usa 12.000 repliche di blocchi di sei mesi comuni ai mercati per conservare la dipendenza temporale e tra panieri. L’ampiezza campionaria effettiva dipende dal numero di periodi di mercato, molto inferiore alle 50.756 osservazioni ETF-piano. Anche l’ammissibilità storica del catalogo TR è ricostruita. [Frequenze delle code per piano](risultati/code_per_piano.csv) · [Errore direzionale](risultati/metriche_segno.csv) · [Intervalli congiunti](risultati/intervalli_60.csv)

## Riproduzione

Le regole, le finestre, le soglie e la gestione dei pareggi sono descritte nel [protocollo primario](PROTOCOLLO.md) e nel [protocollo direzionale](PROTOCOLLO_DIREZIONE.md). L’estrazione è stata ripetuta troncando le barre al 14 giugno 2024. Sul tratto comune coincidono 31.670 righe di feature, 21.966 previsioni del test principale e le esecuzioni delle regole. Sono stati riconciliati i 618 ordini USA, 446 europei e 623 TR del riferimento U109.

1. Preparare i prezzi rettificati e gli stati U110 come nel [capitolo sulla riproduzione del genitore](../condizioni_combinato/README.md). Estrarre gli archivi input dei tre mercati nella radice di ricerca che contiene la cartella spettro_momenti. Conservare probabilita_decili.zip nella cartella previsione_sfida.
2. Impostare PERSEO_WORK alla directory con gli stati e i prezzi rettificati e INPUT_PERSEO alla directory dei cinque archivi nativi. Le impronte verificano i file di ingresso di questo capitolo e del [genitore economico](../valore_marginale/FONTI.sha256). [Impronte del capitolo](FONTI.sha256)
3. Eseguire `bash riproduci.sh` da questa cartella. I risultati contengono feature, previsioni, coefficienti mensili, segnali, ordini e curve giornaliere. [Script di riproduzione](riproduci.sh) · [Risultati completi](risultati/)
