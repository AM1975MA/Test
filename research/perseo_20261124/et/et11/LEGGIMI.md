# Perseo ET11 · Verifica della strategia

14 dicembre 2026. Studio retrospettivo, nessuna operazione reale. Iniziare da **Perseo_ET11_Strategia.html**. Aprire il rapporto in un browser con JavaScript per esplorare i tre conti, la curva del patrimonio, i cali dal massimo, gli anni e i controlli per componente. I dati sono incorporati. Le tabelle principali rimangono leggibili senza JavaScript.

## Conclusione di ricerca

Conservare la strategia mensile UNICA e i suoi aggiornamenti intermedi nativi su Trade Republic. I tre confronti da distinguere sono UNICA, lo stop adattivo con allerta di ET07 e il modello aggiuntivo Freno ET08. Il conto con Freno ET08 migliora la crescita storica rispetto a UNICA, soprattutto su TR. L’Europa rimane sotto il requisito di 0,50 pp annui e gli intervalli del vantaggio economico comprendono lo zero. Budget, il limite per posizione, non è una soluzione comune migliore. Lo studio non autorizza cambi operativi.

## Fonti e perimetro

Gli archivi del progetto S, Q ed ET10 sono elencati con SHA-256 in fonti.sha256. I rispettivi manifesti sono stati verificati. La specifica iniziale è in Protocollo.md, i controlli successivi sono in Estensione.md. I risultati precedenti sono noti. Non c’è un campione di conferma indipendente. I segnali F7, la data del piano, il favorito e la riserva sono quelli storici conservati. Lo studio non rigenera da zero U90 o il ranking di tutti gli strumenti. La graduatoria degli strumenti originariamente disponibili, le rettifiche, i dividendi, gli orari delle fonti e la qualità degli eseguiti restano limiti. I prezzi della griglia sono proxy. L’esposizione è alle aperture e il calo massimo non misura i minimi intragiornalieri.

- dati/storico contiene la rappresentazione ET10 verificata prima degli inserimenti Xetra. dati/D2 è la griglia principale di Q. dati/severo ripete lo scenario prudente di Q. I tre percorsi sono separati. Le righe di inserimenti.csv sono le integrazioni nelle griglie dei conti, anche per sottostanti condivisi.
- dati/piani.csv conserva le 272 decisioni iniziali, inclusi i piani vuoti. I due file NPZ mensile e origini contengono le specifiche alternative TR. Per il confronto mensile si conserva la prima formazione di ogni mese dal 2022 e tutto lo stato precedente. Per origini si sostituiscono le quattro coppie cambiate da F7 con quelle iniziali, conservando il favorito di posizione e ricalcolando la conferma sulla coppia. Le difese dipendenti dalle identità sono ricalcolate.
- Le matrici degli input usano righe per seduta e colonne per titolo. Le due ultime colonne contengono liquidità. Le maschere observed e low_observed regolano gli eseguiti. Le tabelle di controllo Q ed ET10 sono lette per validare i risultati. Non entrano nei segnali. Il campo volume degli ordini dei due casi alternativi TR è lasciato vuoto perché la matrice dei simboli cambia.
- Lo script estrai.py serve solo a ricostruire gli input a partire dagli archivi originali già estratti nelle cartelle sorelle q, et10 e con i piani del ciclo S disponibili. Non serve per replicare ET11. Le date del confronto sono il 3 gennaio 2022 e il 2 novembre 2026, con stato ereditato dal gennaio 2020. Inizio e fine sono aperture. La data finale serve solo alla valorizzazione.

## Replica in una directory separata

Usare Python 3.12.16 con le versioni di requirements.txt. Il codice non richiede una connessione una volta installate le dipendenze. Lo script sovrascrive i risultati nella copia estratta. Nella stessa configurazione la replica ha prodotto i 45 file di risultati e il rapporto identici byte per byte.

```sh
cd et11
sha256sum -c SHA256SUMS
sh replica.sh
sha256sum -c SHA256SUMS
```

Per eseguire il controllo facoltativo del codice interattivo usare Node.js e il comando seguente.

```sh
node code/verifica_html.js
```

Il controllo usa un ambiente di prova per gli elementi della pagina e copre 184 combinazioni di stato. Non sostituisce una verifica grafica in browser. Versioni diverse delle librerie, dei calcoli in virgola mobile o della compressione possono dare impronte differenti. In tal caso verificare i singoli dati prima di interpretarli.

## Mappa dei risultati

| File in results | Contenuto |
|---|---|
| conti.csv e scarti.csv | 368 simulazioni autonome, costi, rischio, scarti rispetto a UNICA sulla stessa griglia e nello stesso scenario |
| annuali.csv, mesi.csv.gz, periodi.csv | Rendimenti per anno e periodo, log rendimenti mensili. Il 2026 ha dieci mesi completi di conto |
| serie.csv.gz e ordini.csv.gz | Valori giornalieri e ordini dal 2020. NAV prima degli ordini, cassa dopo le operazioni. Controvalori con segno e costi positivi |
| riproduzione.csv, prefissi.csv, verifica_finale.csv | 60 repliche di controllo, 30 verifiche per troncamento e 72 ricostruzioni indipendenti del saldo terminale dagli eseguiti |
| *_stima.csv, *_parametri.csv, *_freno.npz, *_tocchi.csv.gz | Date di stima, normalizzazioni, coefficienti, punteggi per seduta e titolo, esiti sui passaggi del −5,5%. Il pannello comprende titoli fuori posizione |
| occasioni.csv, ripetizioni.csv, dettaglio_eventi.csv, protezione.csv | Posizioni ET07, 274 confronti appaiati, effetti a 1, 5 e 21 aperture e confronti aggregati con pari frequenza per Freno |
| intervalli.csv, concentrazione.csv | Incertezza a blocchi e dipendenza dai mesi. trim_log è la somma degli scarti log rimasti togliendo i tre maggiori. Non è un rendimento annualizzato |
| anomalie.csv, cambi_score.csv, cambi_stop.csv | Ordini con volume o minimo mancante nei controlli, cambi di lato della soglia e differenze di stop Freno rispetto alla griglia precedente |
| costi.csv, titoli.csv, coppie.csv | Scomposizione logaritmica del conto, contributi lordi per titolo ed esiti tra due piani completi a parità di coppia. I risultati di coppia sono lordi di difese e costi. Per USA e TR non si inventa un piano finale a novembre |
| stop.csv e oltre_soglia.csv | Stop, aperture oltre barriera e diagnostica della distanza moltiplicata per il peso effettivo all’apertura. Questo prodotto è un indicatore di rischio teorico, diverso dalla perdita osservata |
| prove_extra.csv, ordini_extra.csv.gz, serie_extra.csv.gz | Dodici simulazioni diagnostiche aggiunte dopo le prove principali. Vedere Estensione.md |

## Convenzioni

Nei CSV i tassi sono frazioni. 0,01 indica l’1% del patrimonio oppure, per una differenza, un punto percentuale. La colonna annual_cost somma costi normalizzati per il patrimonio di apertura e slittamento sullo stop per anno. fee_log in costi.csv è l’effetto logaritmico a quantità costanti. turnover somma i controvalori assoluti di acquisti e vendite divisi per i rispettivi patrimoni di apertura e per gli anni. Non è dimezzato. I ticket e i controvalori sono in USD negli Stati Uniti e in EUR negli altri conti. Le quantità simulate sono frazionarie e la liquidità non rende. Le spese fiscali sono escluse.

F8 indica il conto ET07 con Freno ET08, F7 il riferimento storico. Pari e PesoF7 cambiano solo i pesi delle coppie attive. NoTrail rimuove la protezione del profitto mantenendo i pesi del piano e la riserva. NoShock disattiva lo shock da gap e conserva il blocco da stop. Fisso4 sostituisce la regola di riapertura con il quarto giorno. Banda congela il piccolo cambiamento del peso obiettivo tra due strumenti invariati, fino a 1/12, se il capitale assegnato alla coppia resta uguale. Nessuna di queste prove consente di sommare le differenze di CAGR per costruire un portafoglio. Le variazioni partono dallo stato nativo della rispettiva regola, mentre le nuove distanze variabili si applicano dal 2022. I confronti singoli su ET07 partono dagli stessi pesi e patrimoni.

Il numero di ordini misura l’efficienza di esecuzione. Rarità e concentrazione degli episodi vanno considerate per l’incertezza della stima. Il giudizio sulla protezione tiene conto delle occasioni disponibili, dell’entità della perdita evitata e del costo delle uscite premature.
