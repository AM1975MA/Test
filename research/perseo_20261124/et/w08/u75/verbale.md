# W08 · Ricostruzione dei segnali U75

**Esito della domanda 2.** I 25 campi di U75 coincidono su 498 righe, inclusi i valori mancanti. Lo scarto numerico massimo è 4,98 × 10⁻¹⁴ con tolleranza assoluta 10⁻¹⁰. La verifica riguarda 83 date per mercato a 15 e 30 punti base. Il 2 novembre 2026 serve da ultimo controllo, resta escluso dal rendimento. Le due serie di costo condividono le date.

| Area, 15 pb | Mesi | Coppie valide | Correlazioni disponibili | Corr. ≥ 0,80 | Esenzioni | Senza trend dopo esenzione | Riserva su indice | Riserva in cassa | Ordini U75 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TR | 82 | 63 | 60 | 16 | 2 | 0 | 12 | 2 | 653 |
| USA | 82 | 75 | 75 | 18 | 18 | 0 | 0 | 0 | 699 |
| EU | 82 | 50 | 50 | 14 | 7 | 4 | 2 | 1 | 535 |

La regola U75 accantona metà del capitale se la correlazione sui 63 rendimenti precedenti, con almeno 50 osservazioni congiunte, raggiunge 0,80, manca la doppia conferma delle famiglie tra i primi dieci e il trend del benchmark è disponibile. Se il trend è positivo la riserva va all’indice. Questi sono mesi in regime di riserva, anche consecutivi. I conteggi della tabella si riferiscono alla fase U75, prima della gestione finale di E0414 e S11.

## Origine e controlli

1. La prima verifica in `archivio.py` ricostruisce le coppie e il patrimonio U44 fino a giugno 2026 e usa i raccordi salvati per i mesi seguenti. La seconda, in `verifica.py`, ricalcola anche i raccordi. Da luglio USA usa la coppia U44 aggiornata, EU i due primi del ranking U56 e TR l’insieme ordinato dei bersagli positivi U59. In agosto 2026 il piano TR a tre strumenti non produce una coppia valida.
   Nel conto continuo USA il veto opera dalla prima stima utile. Per le sole etichette ausiliarie U75, il programma U44 originale attiva il veto nella fase POST_LUGLIO dal 1º luglio 2026. Usando invece la curva continua emergono sei scarti nelle stime ausiliarie, al massimo 5,67 × 10⁻⁷, senza variazioni di coppie o riserve. Ripristinando l’attivazione per fase con `fase_usa.py` le due curve post luglio a 15 e 30 pb coincidono esattamente con la fonte. Scompaiono tutti e sei gli scarti.
2. Le chiusure derivano dagli archivi U19 con estensione OLC100 e OLC108. Le funzioni storiche U74 e U75 ricostruiscono prezzi e indicatori. Il trend confronta l’ultima chiusura mensile con la media di dieci chiusure di fine mese. Graduatoria locale sui punteggi W07, con spareggio alfabetico, famiglie U64 e U69. Si controllano anche le tre date TR e le tre EU in cui il punteggio locale precede la seduta usata per gli indicatori.
3. Controlli su ogni decisione con prezzi troncati e classifica ricalcolata sui soli punteggi anteriori. Le stime ausiliarie usano le altre due aree e prendono solo etichette con fine strettamente anteriore alla seduta nota. Anche i risultati dei modelli ausiliari coincidono. U75 usa la conferma locale per la riserva. Tutte le date dei segnali sono precedenti all’azione. Gli archivi dei prezzi, i cataloghi e i punteggi salvati non dimostrano l’ora o la versione effettivamente disponibile all’epoca.
4. Sul nastro U87 congelato i 1.887 ordini del ramo U75 di U90 a 15 pb senza ritardo coincidono per data, tipo e strumento. Scarto massimo di 7,28 × 10⁻¹⁰ sugli importi, sotto la tolleranza di 10⁻⁶ anche per commissioni e prezzi. Il confronto non copre la successiva riponderazione MOMENTUM_2020, per cui W07 segnalava scarti USA ed EU.

## Replica dalla radice di lavoro

Dopo la ricostruzione di stati/priv, stati/tail e fase_usa.py, con W06, W07 (cartelle scores e usa), ET208 e F7 estratti come nel piano, eseguire `python -B W08/u75/verifica.py` e `python -B W08/u75/ordini.py`. I file ZIP in lib sono privati e reperibili per nome e impronta in fonti.sha256. U44 proviene da W08/stati/archives/ETF. I file in src provengono da AM1975MA/Test, revisione 9306d9bbfdd1d68ec49eec23cc27c2075a713bdc, sotto research/perseo_20261124. Per SLOT_* e u60_NAV_* usare u60/results, rimuovendo il prefisso u60_. Per u56_NAV e u59_NAV usare i rispettivi results/NAV.csv. Le due coperture sono in u56/results/COPERTURA_RANKING_U44.csv e u59/results/COPERTURA_U51.csv. Il raccordo ISIN è in u59/results, i GIORNI_* in u87_esecuzione. Per gli input U74 e U75 usare il project del pacchetto F7.

Le tabelle sintetiche sono sintesi.csv e riscontro.csv. Gli archivi dei segnali e degli ordini restano privati.
