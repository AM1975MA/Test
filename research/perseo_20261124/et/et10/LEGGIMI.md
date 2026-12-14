# Perseo ET10 · Valutare uno stop raro

14 dicembre 2026 · Analisi retrospettiva su USA, Europa e Trade Republic.

Aprire **Perseo_ET10_Protezione.html** in un browser con JavaScript per esplorare gli episodi, gli scenari e i conti. Funziona anche senza rete. Per ritrovare il confronto iniziale scegliere Freno ET08, tutti i panieri e costi base.

## Come leggere la prova

La domanda è quanta perdita si poteva evitare e a quale costo. Si confrontano le decisioni anche con lo stesso numero di interventi casuali in ciascun paniere. La rarità influisce sulla precisione delle stime. Non è previsto un minimo di interventi.

- Periodo di valutazione dal 3 gennaio 2022 all’apertura del 2 novembre 2026. Lo stato iniziale comprende la storia dal 2020. I conti sono separati, in USD per gli USA e in EUR per EU e TR.
- Su 108 passaggi del −5,5% delle posizioni di ET07, 40 erano già difesi alla stessa soglia e 3 aperture producevano lo stesso eseguito. Su 65 occasioni modificabili, 63 hanno cinque aperture successive e 60 hanno anche la ventunesima. Le quattro inversioni persistenti sono definite in Protocollo.md.
- Ogni confronto isolato parte dalla stessa situazione di ET07 MarketOff. Si modifica la sola soglia del giorno per una posizione e si lascia poi evolvere il conto. La protezione misura il miglioramento del peggior livello tra il capitale iniziale e le successive cinque aperture. Il saldo misura la differenza alla sola quinta apertura. Valori positivi favoriscono la modifica. Le finestre possono sovrapporsi. Evitare di sommarle per stimare un rendimento.
- F8 e F9 indicano Freno ET08 ed ET09. R8 e R9 indicano Rimbalzo ET08 ed ET09. La regola ET10 richiede rischio almeno doppio rispetto allo storico di stima e beneficio atteso superiore al costo. Nel caso base non cambia esecuzioni e manca tutti e quattro i casi persistenti. F8 ne intercetta tre, tutti nel 2024. Da verificare su eventi futuri. UNICA resta invariata.
- Nei CSV le frazioni 0,01 di rendimento o di variazione del capitale equivalgono rispettivamente all’1% o a un punto percentuale. La quota di perdita evitabile è calcolata sui benefici positivi possibili nei confronti isolati. Le simulazioni autonome del conto includono l’effetto cumulativo degli ordini successivi, dei rientri e dei costi.
- La storia è stata già studiata. Gli intervalli e i confronti casuali sono descrittivi. Il pannello più ampio si sovrappone alle posizioni e può comprendere osservazioni correlate. Nessun esito è una verifica prospettica o un ordine reale.

## Contenuto

- Protocollo.md conserva la specifica fissata prima dei calcoli. Estensione.md distingue i controlli esplorativi aggiunti successivamente.
- dati/ contiene la base congelata ET09 per i tre mercati, le previsioni di controllo già calcolate (*_09.npz) e le serie di confronto (*_ref.csv.gz). L’identificativo SHA-256 dell’archivio ET09 è nel protocollo. Le prove sono eseguibili con i soli file qui inclusi.
- code/ contiene il motore e gli script. results/ contiene le 29 uscite di calcolo. occasioni.csv, controfattuali.csv, protezione.csv e copertura.csv descrivono le decisioni. casuale.csv, esatto_TR.csv e incertezza.csv riportano i confronti a frequenza uguale e l’incertezza. previsione.csv, stime_importi.csv e persistenza_estesa.csv riguardano il modello. conti.csv, annuali.csv, le serie, gli ordini e gli stop documentano i conti autonomi. prefissi.csv e riconciliazione.csv documentano le verifiche.
- Le soglie di prova, i ritardi e i costi sono descritti in Protocollo.md. I 32 punti base convenzionali servono al modello predittivo e non vengono sottratti una seconda volta nei conti.

## Riproduzione

Estrarre lo ZIP in una cartella separata. Il comando di replica rigenera risultati e rapporto. Per replicare l’ambiente usato, utilizzare Python 3.12.16 con le versioni di NumPy, pandas e SciPy in requirements.txt. L’installazione delle dipendenze è necessaria solo se mancanti. Dalla cartella di estrazione, in una shell Linux, eseguire le righe seguenti.

```sh
cd et10
sha256sum -c SHA256SUMS
sh replica.sh
sha256sum -c SHA256SUMS
```

La replica nello stesso ambiente ha restituito risultati e rapporto identici byte per byte. Su altre piattaforme possono esserci differenze numeriche o di compressione. In tal caso esaminare le differenze e i controlli contabili prima di usare i risultati.
