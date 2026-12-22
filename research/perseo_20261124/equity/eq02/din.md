# EQ02 · Pesi DIN per la strategia X

Si parte dal [piano ET185](https://github.com/AM1975MA/Test/blob/2331c77327be740b2ac1b9b56fddbff63bd0e795/research/perseo_20261124/et/et185/PIANO.md) e dal suo [motore di calcolo](https://github.com/AM1975MA/Test/blob/2331c77327be740b2ac1b9b56fddbff63bd0e795/research/perseo_20261124/et/et185/motore.py). Le politiche, i sei regressori, la regressione ridge, la regolarizzazione della calibrazione e il criterio di incertezza restano quelli del progetto. Ogni previsione riguarda una coppia ordinata, prima il favorito e poi lo sfidante. Il peso restituito è quello del favorito, prima di riserva, protezioni e riesame.

- **B** usa una coppia al mese dal catalogo azionario intero. I 20 sottocampioni di verifica ricevono le previsioni dello stesso modello, calcolate sui loro regressori. I loro esiti non entrano nella stima.
- **C** usa il proprio selettore e aggiunge le 210 repliche di sviluppo ETF USA di ET185. Una prima regressione assegna metà peso a ciascun dominio. Al suo interno ogni mese ha uguale peso, poi ogni piano e ogni coppia ordinata distinta del piano, suddividendo il peso fra le copie. Una seconda regressione si addestra sui soli titoli azionari. Le due previsioni vengono mediate in parti uguali. Il bilanciamento 50/50 fra domini riguarda il regressore congiunto. La successiva media con il modello locale e la ricalibrazione azionaria aumentano l'influenza dello specifico dominio di destinazione.

## Dati e calendario

Le 58 coppie mensili iniziano nel gennaio 2022. Le prime 24 servono per costruire lo storico. Il conto valutato riparte liquido nel gennaio 2024. DIN usa esclusivamente i piani N. Le chiusure per il segnale di una data si fermano alla vigilia. I regressori misurano il rendimento relativo normalizzato a 21 e 63 sedute, il differenziale tra movimenti intraday e notturni a 21 sedute, la frequenza dei segni relativi, il rapporto di volatilità e la conferma del favorito.

Per calcolare gli esiti di addestramento si usa il Freno della configurazione e si ricostruiscono tre obiettivi.

1. P stima la probabilità che lo sfidante batta il favorito fra l'apertura del piano corrente e quella del successivo, al lordo dei costi.
2. V misura il guadagno logaritmico netto derivante dallo scambio isolato dei pesi di E14 sullo stesso intervallo. Seguendo la funzione originale di ET182, questa misura conserva tetto e shock.
3. I quattro G misurano il guadagno logaritmico netto di un singolo sovrappeso rispetto al portafoglio R3, con quote del favorito di 2/3, 1/3, 3/4 o 1/4. R3 resta 50/50 negli altri piani e applica Freno, protezione dei profitti e rientro senza tetto e shock. Il valore finale è misurato all'apertura successiva al ripristino del piano seguente per includere il costo del rientro.

La stima si aggiorna a inizio trimestre da gennaio 2023 con almeno nove mesi maturi. Per tutti gli obiettivi richiede l'esito più tardivo disponibile entro la vigilia del primo piano e in un mese precedente al trimestre. L'ultimo piano è escluso dall'addestramento. Con almeno sei mesi di previsioni storiche si ricalibrano P e V verso i riferimenti 0,5 e zero, regolarizzando con l'equivalente di dodici mesi. L'incertezza di G è stimata escludendo a turno ciascun trimestre di origine. Se i segni non concordano o il vantaggio stimato è insufficiente, DIN mantiene metà capitale per azione.

## Controlli e riproduzione

Per il controllo storico è stata utilizzata la replica USA 1 di ET185. I sei regressori, P, V e i quattro G calcolati sulle 57 righe mature coincidono con i riferimenti archiviati, con scarto massimo zero. Le differenze di calibratura tra EQ01 e le varianti di EQ02 comprendono la minore numerosità delle coppie azionarie, il cambio di area di sviluppo e il diverso modello dei target. Non isolano una sola modifica.

Dalla radice del laboratorio, dopo la preparazione di selettori, indicatori di rischio e Freno, eseguire `python -B eq02/din.py B` e `python -B eq02/din.py C`. A ogni esecuzione la sostituzione di tutti gli esiti azionari maturati da luglio 2025 in avanti non può alterare i pesi o le previsioni dal gennaio 2024 a settembre 2025 incluso. Il programma richiede la coincidenza esatta su questo intervallo. I CSV in `eq02/out` riportano le date limite, i mesi validi e i coefficienti di calibrazione. Gli archivi locali `tmp02/din_audit_B.npz` e `tmp02/din_audit_C.npz` contengono i regressori, le previsioni e gli esiti del catalogo.
