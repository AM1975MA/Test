# Perseo U92 · Quali segnali di ETF Trader V2 aiutano a scegliere gli ETF?

**Decisione del 4 dicembre 2026. Si conserva la selezione geografica U91.** Abbiamo riaddestrato i modelli prima della scelta di entrambe le posizioni. Le tre variabili finaliste aumentano la quota di ETF scelti nel miglior decile rispetto allo stesso modello con otto variabili base in tutti i panieri. Sui 34 mesi di verifica, il vantaggio rispetto alle coppie U91 è economicamente positivo soltanto in Europa. L'incertezza statistica comprende zero in tutte le sedi.

## Quali feature portano informazione

Il producer originale impiega 42 colonne. Sei alimentano già il nuovo controllo base. Tre coppie di colonne sul livello medio di cluster danno la stessa graduatoria poiché sono ranghi della stessa media. Restano 33 colonne candidate, organizzate in sei blocchi. Il calcolo parte dalle barre locali e ricrea ranghi e cluster sul catalogo geografico pertinente. Il segnale storico di Perseo serve a verificare se una feature aggiunge qualcosa a quanto Perseo conosceva già. Tutte le previsioni negoziabili U92 provengono dai fit locali sui prezzi. [Schema verificato in U78](../u78/SCHEMI_ML.json) · [Formula MA3](../../../etf-trader-v3%20corrected/fullstack_legacy/scripts/build_ma3_panel_source_only.py) · [Codice del producer ETF Trader V2](https://github.com/AM1975MA/Etf_trader/blob/version/etf-trainer-v2/src/etf_trader/ma3/producer.py)

| Verifica | Risultato |
|---|---|
| Aggiunta di un intero blocco al medesimo modello | Nessuno dei sei blocchi migliora sia l'IC medio sia la presenza nel decile superiore con la diffusione fra sedi richiesta nello sviluppo. |
| Ridondanza matematica | L'energia a 21 e 63 sedute, l'energia direzionale a 63, i due momentum esclusa l'ultima settimana e le accelerazioni 5/21 e 21/63 si ricavano dai riepiloghi di prezzo già presenti. Possono facilitare una trasformazione del modello. La loro presenza in graduatoria non dimostra l'acquisizione di nuova informazione. |
| Selezione delle singole feature | Tre colonne superano i filtri di stabilità, ridondanza e numero massimo. Il **rapporto ATR 14/63** misura l'escursione recente rispetto alla storia, compresi i gap. Il **jerk** confronta due misure di accelerazione a orizzonti diversi. La **pendenza a 63 sedute** utilizza tutta la traiettoria dei log-prezzi. |
| Informazione al netto del rango storico Perseo | Nessuna delle tre finaliste supera lo zero con l'intervallo simultaneo al 95% nella finestra di verifica. L'efficienza a 63 sedute rispetto al proprio cluster emerge solo negli USA. Il risultato dipende da come si controllano le altre variabili. |
| Rimozione di ogni finalista, a parità delle altre due | Togliere l'ATR riduce la presenza nel decile superiore di 1,47 pp USA, 1,47 pp EU e 7,35 pp TR. Gli intervalli simultanei attraversano zero. Anche per jerk e pendenza gli intervalli attraversano zero. |

Nello screening iniziale delle singole feature, l'energia a 63 sedute era arrivata prima. L'identità $\sum r_t^2=(h-1)s^2+(\sum r_t)^2/h$, dove $s$ è la deviazione standard campionaria dei log-rendimenti, spiega il problema. I rendimenti cumulati e la volatilità sono già nel controllo. La verifica numerica sulle barre restituisce errore massimo inferiore a $6\times10^{-17}$. Conserviamo la lista iniziale, il suo replay e la correzione applicata prima di leggere le metriche 2024–2026. [Screening individuale](results/screen_singole.csv) · [Correzione](RIDONDANZA.md) · [Rimozione e aggiunta delle singole colonne](results/contributo_singole.csv)

## Risultati sui due ETF selezionati

Verifica da gennaio 2024 all'apertura del 2 novembre 2026, 34 cicli completi per sede. La percentuale nel decile misura quanti dei due posti sono occupati da una famiglia nel miglior 10% del mese seguente. Il vincitore è la singola famiglia col rendimento apertura-apertura più alto fra quelle valutabili. Per U91 una classe alternativa della stessa famiglia conta come la stessa esposizione nel ranking. Nel conto si esegue sempre il ticker scelto effettivamente da ciascun metodo. Il veto di cluster si applica al momento della selezione.

| Paniere | Decile superiore, base → base + tre | Vincitore nella coppia, base → base + tre → U91 | CAGR netto, base → base + tre → U91 | MaxDD, base + tre / U91 |
|---|---:|---:|---:|---:|
| USA | 29,4% → 32,4% | 8 → 6 → 5 su 34 | 12,25% → 10,17% → 31,41% | −36,64% / −27,53% |
| Europa | 27,9% → 33,8% | 5 → 5 → 7 su 34 | 7,39% → 15,44% → 14,34% | −24,73% / −24,42% |
| TR | 38,2% → 42,6% | 3 → 4 → 1 su 34 | 13,79% → 15,78% → 32,59% | −46,56% / −27,25% |

Gli strumenti sono pesati 50/50 per misurare soltanto la scelta. Il capitale iniziale è 100.000 USD negli USA e 100.000 EUR nelle altre sedi. Il conto applica 15 pb per lato più 1 per ordine, con stress a 30 pb e a un'apertura di ritardo. I costi riducono la cassa del conto. Un piccolo ribilanciamento con ricavo di vendita inferiore alla commissione viene omesso. Una gamba senza apertura resta liquida e una posizione sospesa resta in portafoglio fino alla vendita eseguibile. Il drawdown usa la valutazione a ogni apertura. Per entrambe le selezioni, pesi U90, riserva, stop e rientri restano fuori da questo confronto. [Conti e stress](results/conti.csv) · [Ordini](results/ordini_conferma.csv.gz) · [Accuratezza delle graduatorie](results/ranking.csv)

Il confronto con la stessa ridge di base isola l'effetto delle tre colonne. Le coppie cambiano in 11 mesi USA, 16 EU e 26 TR. In Europa, la quota di posizioni nel decile peggiore scende dal 23,5% al 19,1%. Negli USA resta al 27,9%. In TR scende dal 32,4% al 30,9%. Il mese TR più favorevole al cambiamento guadagna 13,83 punti sul conto base e il peggiore ne perde 11,59. La diversa frequenza dei vincitori da sola descrive solo una parte del risultato economico. [Attribuzione per coppia e per mese](results/attribuzione_mensile.csv) · [Code delle scelte realizzate](results/code_coppia.csv)

| Nuova ridge meno U91 | Δ medio mensile netto | Intervallo marginale 95% | Δ CAGR a 30 pb/lato, ordine alla prima apertura |
|---|---:|---:|---:|
| USA | −1,50 pp | [−3,66; +0,74] pp | −20,4 pp circa |
| Europa | +0,10 pp | [−1,02; +1,19] pp | +0,9 pp circa |
| TR | −1,15 pp | [−5,14; +2,19] pp | −16,0 pp circa |

Con 30 pb e un'apertura di ritardo il lieve vantaggio europeo in CAGR si inverte (11,3% contro 13,3%). La foresta ExtraTrees riaddestrata sulle tre variabili aggiunte ottiene 7,75% di CAGR USA, 13,29% Europa e 14,75% TR nella verifica a 15 pb. [Intervalli sui conti](results/incertezza_conto.csv) · [Intervalli sui risultati di ranking](results/ablazioni.csv)

### Intero periodo

82 rotazioni completate da gennaio 2020 a ottobre 2026, ultimo esito all'apertura del 2 novembre. La rotazione di novembre ha graduatorie archiviate e manca del mese di esito nella finestra. Per mostrare una sequenza temporalmente ammissibile, il percorso compatto usa il modello base fino a fine 2023 e abilita le tre feature da gennaio 2024. È la ricostruzione retrospettiva di un esperimento. La regola di ricerca è stata formulata nel dicembre 2026.

| CAGR / MaxDD su 82 cicli | USA | Europa | TR |
|---|---:|---:|---:|
| Coppie pubblicate U91 | 18,82% / −54,76% | 9,38% / −44,77% | 14,24% / −47,22% |
| Nuova base, otto colonne | −10,79% / −80,17% | 3,77% / −43,33% | 5,54% / −50,57% |
| Base, poi tre colonne dal 2024 | −11,48% / −77,55% | 6,93% / −43,33% | 6,31% / −50,57% |

### Verifica dell'efficienza relativa al cluster

Negli USA, l'efficienza del percorso su 63 sedute, misurata rispetto alla media del cluster, dà un IC residuo medio **+0,060**, intervallo simultaneo [+0,004; +0,117], controllando le otto colonne base e il rango storico disponibile di Perseo. In Europa il valore è +0,013 e in TR −0,011. Le mediane dei candidati effettivamente confrontabili al mese sono 71, 95 e 688. L'efficienza misura il rapporto fra movimento netto assoluto e somma dei movimenti giornalieri assoluti.

Abbiamo verificato a posteriori due possibili conseguenze. Con controlli stimati all'interno di ciascun mese e con la dimensione del cluster inclusa, il valore USA scende a +0,010, intervallo simultaneo [−0,043; +0,063]. Escludendo i cluster con un solo membro è +0,020 e l'intervallo include zero. Cambiano insieme la stima dei controlli e il controllo della dimensione, quindi non attribuiamo la variazione a una sola causa. Aggiungendo solo questa feature alla ridge base, il CAGR USA 2024–26 sale da 12,25% a 15,75%, quello europeo da 7,39% a 8,32% e quello TR scende da 13,79% a 6,82%. Questa analisi è successiva all'osservazione della feature e usa lo stesso storico. [Correlazioni condizionali](results/partial_base_perseo.csv) · [Sensibilità alla specificazione](results/sensibilita_cluster.csv) · [Replay della singola aggiunta](results/conto_efficienza.csv)

## Dati e verifiche temporali

- Cataloghi U91: 76 linee USA, 159 Europa, 1.848 TR. Classificazione geografica, banche, assicurazioni, gruppo World Opportunity e deroghe sulle commodity seguono U91. Si filtra prima del ranking, si sceglie un rappresentante per famiglia con copertura passata e controvalore mediano, poi si applica il veto U67 con cluster calcolati sui 126 rendimenti giornalieri precedenti e almeno 100 osservazioni. I pareggi tecnici di copertura/liquidità sono risolti in ordine di ticker. Il ticker non è un predittore. La serie recente per KIE e XSD permette l'ingresso dopo il riscaldamento. OD7F.DE e OD7L.DE non hanno aperture nell'archivio verificato e sono escluse dal calcolo in EU e TR.
- Le date sono locali. Ogni feature si ferma prima dell'ordine. Si usano le origini settimanali per aumentare il campione formativo; gli ordini sono mensili. I target settimanali si sovrappongono, perciò il numero di righe di addestramento non misura il numero di esiti indipendenti. Il primo fit TR di gennaio 2020 ha 19 origini settimanali/mensili mature, quello USA 907 e quello europeo 551. Le classi con cronologia insufficiente entrano soltanto quando hanno dati sufficienti. A partire dal 2020 gli universi di eleggibilità restano ricostruzioni condizionate ai cataloghi disponibili a posteriori.
- La ridge penalizzata usa i ranghi delle feature, con due cerniere per variabile. Il target attribuisce peso uguale al rango del mese futuro e all'ingresso nel suo decile migliore. Ogni origine pesa allo stesso modo. La foresta usa 64 alberi, profondità massima 7, minimo 40 righe per foglia. Il fit annuale utilizza solo target con uscita anteriore a gennaio. Tutte le posizioni del catalogo eleggibile possono competere. Nessun vecchio score decide chi entra nella prima selezione.
- Screening dei blocchi sul 2020–2023. Dicembre 2023 escluso dalla selezione perché l'esito matura nel 2024. Lo screening individuale richiede almeno dieci rotazioni passate con score originario e usa due frammenti temporali del solo sviluppo. I nomi sono congelati durante l'esperimento prima di leggere le metriche 2024–2026. Gli anni di verifica erano già stati esaminati nelle campagne Perseo precedenti. Gli intervalli usano 4.000 bootstrap a blocchi circolari di sei mesi con date sincronizzate sui mercati. Gli intervalli simultanei valgono per la famiglia di confronti riportata; non coprono l'intera storia della ricerca Perseo.
- Nel 2024–2026 si osserva l'esito per 2.450 di 2.450 candidati-mese USA, 3.635 di 3.636 EU e 31.658 di 31.838 TR. Tagliando fisicamente gli array giornalieri al 14 giugno 2024 si riproducono esattamente le feature di 300.411 righe e le etichette già mature. Per 5.590 candidati delle rotazioni gennaio–giugno le previsioni ridge e forest coincidono con quelle pubblicate entro l'arrotondamento del CSV. [Copertura](results/copertura.csv) · [Verifiche](results/verifica.csv) · [Fit annuali 2020–2023](results/fits_dev.csv) · [Fit annuali 2024–2026](results/fits_confirm.csv)

## Riproduzione

Usare Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Dalla directory U92 eseguire i comandi sotto. INPUTS contiene gli archivi Original39, OLC100 Source Final, OLC100 Capture Recheck e OLC108. I nomi completi e gli SHA-256 sono in bars.py. Il codice non scarica quotazioni durante l'esecuzione.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python bars.py "$INPUTS" "$CACHE"
for m in USA EU TR; do python features.py "$CACHE" "$m"; done
python retrain.py screen "$CACHE"
python retrain.py confirm "$CACHE"
python single.py select "$CACHE"
python single.py confirm "$CACHE"
python single.py distinct "$CACHE"
python evidence.py "$CACHE"
python account.py "$CACHE"
for m in USA EU TR; do python features.py "$CACHE" "$m" --cut 2024-06-14; done
python verify.py "$CACHE"
python cluster_check.py "$CACHE"
python attribution.py "$CACHE"
```

[Protocollo iniziale](PROTOCOLLO.md) · [Screening delle singole variabili](SINGOLE.md) · [Lista finale](results/freeze_distinte.json) · [Tutte le previsioni del confronto principale](results/previsioni_distinte.csv.gz)
