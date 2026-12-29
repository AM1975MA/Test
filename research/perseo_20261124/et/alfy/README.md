# Alfy · Il codice supera il controllo sul rumore. I dati storici restano in quarantena.

29 dicembre 2026 · [Piano preregistrato](https://github.com/AM1975MA/Test/blob/9cc87f60aca59db385e8c188fc08b26bda756a84/research/perseo_20261124/et/alfy/PIANO.md) · [ALFY-00](ALFY-00.md) · [Procedura di replica](REPLICA.md) · [Verdetto per mercato](results/gate01.json)

## 1. Si osserva un segnale spurio sul rumore?

Nessuno dei 12 test su 100 repliche indipendenti indica un effetto significativo. Il p minimo prima della correzione è 0,1812. Tutti gli 11 controlli tecnici superati. Il segnale che legge intenzionalmente il futuro ha Rank IC 1 a entrambi gli orizzonti. Autorizzata l'analisi di qualità dei dati. Questi risultati non dimostrano l'assenza di ogni possibile forma di contaminazione.

## 2. Sono disponibili dati idonei per TR, USA ed EU?

**ALFY-01 si arresta al controllo degli input per tutti e tre i mercati.** Dal 2 gennaio 2020 al 2 novembre 2026 sono presenti 2.083 serie di catalogo su 3.626.762 combinazioni di data e strumento, comprese le date senza quotazione. La base storica riutilizzata da Perseo non documenta l'universo ammesso in ogni data, il momento di pubblicazione delle revisioni, i cambi di leva e le cessazioni. Non è possibile distinguere sempre una sospensione, un'assenza di dati e un delisting.

| Pannello EQ17 | TR | USA | EU |
|---|---:|---:|---:|
| Serie | 1.848 | 76 | 159 |
| Sedute | 1.742 | 1.718 | 1.742 |
| Chiusure positive | 2.226.293 | 130.568 | 250.234 |
| Chiusure mancanti tra la prima e l'ultima disponibile | 288.895 | 0 | 6.089 |
| Apertura assente con chiusura disponibile | 221 | 0 | 0 |
| OHLC fuori intervallo di oltre 1 pb | 7.027 | 59 | 60 |
| Rettifiche con conferma successiva | 7.832 | 0 | 823 |
| Serie coinvolte nelle rettifiche | 1.748 | 0 | 133 |
| Sedute con rettifiche | 472 | 0 | 407 |
| ISIN assenti in W17 | 0 | 72 | 0 |

I mancanti interni includono anche sospensioni e disallineamenti di calendario. Le violazioni OHLC sono misurate nei pannelli dei segnali. Non provano che il prezzo originario fosse errato. La soglia di 1 pb separa i casi più grandi dai possibili arrotondamenti. [Totali](results/01_audit.csv) · [Anni](results/01_anni.csv) · [Geometria dei prezzi](results/01_geometria.csv).

### Correzioni che richiedono dati futuri

In EQ17, archivio privato, il programma `eq17/bonifica.py` confronta il fattore di rettifica prima e dopo la data da correggere, usando anche un riscontro a destra per l'accettazione. Due registri ricontati, `controlli/rettifiche.csv` e `controlli/variazioni.csv`, permettono di datare la conferma successiva. Le 8.655 righe con data di conferma posteriore diventano 7.874 coppie ISIN-data uniche per effetto delle sovrapposizioni. La mediana è 3 giorni di calendario, il massimo 554. Nessuna di queste correzioni è stata importata in un dataset approvato. Le due fonti storiche non costituiscono verifiche indipendenti.

La correzione può migliorare la ricostruzione di un prezzo realmente avvenuto. Il problema è retrodatare la decisione di accettarla. La data del confronto successivo è il primo limite documentato, non l'orario effettivo in cui quella correzione divenne disponibile. Per stabilire l'impatto su una strategia servirebbe ripetere le singole decisioni con versioni dei prezzi archiviate nel tempo. Questi conteggi non misurano il bias del CAGR di Perseo.

### Conseguenze sul filtro TR

Le barre nominali TR sono state separate dai dati rettificati. Le 1.848 anagrafiche collegate alla tabella di F29 riportano la medesima fonte datata 24 ottobre 2026. La quotazione Xetra non certifica la negoziabilità sul broker. Su 2.226.072 aperture confrontabili, dopo la conversione con il rapporto fra chiusura rettificata e nominale della stessa seduta, 9.639 differenze superano 1 pb e 3.315 superano l'1%. Nessuna sostituzione automatica del prezzo di esecuzione.

| Controllo ADV21 ≥ 1 milione di euro | Risultato |
|---|---:|
| Numero mediano giornaliero di ETF oltre soglia, dopo le prime 20 sedute | 162 |
| Mediana escludendo interamente le 7.832 rettifiche | 158 |
| Casi oltre soglia che perdono la finestra completa escludendo sempre le rettifiche | 13.629 su 261 sedute |
| Casi oltre soglia con almeno una conferma ancora futura in quel momento | **948 su 113 sedute e 350 ETF** |

I 948 casi sono un sottoinsieme dei 13.629. Indicano dipendenza della finestra dai dati in esame. Non dimostrano che ricalcolando sui prezzi originari la liquidità scenderebbe sotto soglia. Controllo diagnostico su barre nominali osservate, geometricamente coerenti, con volume positivo e campi evento validi. Un buco annulla la finestra. Il conteggio completo di 253 barre richieste per la PCA risente particolarmente dei vuoti simultanei. [Serie TR](results/01_TR_liquidita.csv) · [Riscontro con somme cumulative](results/01_riscontro.json) · [Altri conteggi](results/01_dettagli.json).

### USA, EU e copertura aggiuntiva

- **USA.** Nessuna delle 8.655 rettifiche proviene da questo pannello. La presenza di 76 serie complete, con 72 ISIN assenti e un solo elenco retrospettivo, non prova una selezione storicamente riproducibile. Mancano evidenze sugli strumenti usciti e sugli eventi puntuali nel pannello usato dai segnali.
- **EU.** 145 strumenti su 159 sono associati a Xetra tramite il suffisso di quotazione. Il calendario comune include il 1° giugno 2020 e omette il 24 ottobre 2025, in contrasto con i calendari di [Deutsche Börse 2020](https://www.deutsche-boerse.com/resource/blob/1665532/61d7d5f0793e20e0fb3afa4d5415b38a/data/Xetra-Handelskalender-2020.pdf) e [2025](https://www.cashmarket.deutsche-boerse.com/resource/blob/4064968/4079a2d5a9fec324905942b807b398ed/data/xetra-trading-calendar-2025.pdf). Per Xetra, fra le possibili date comuni di segnale, divergono due date di entrata e 12 date di uscita a 5 sedute, 44 uscite a 21. Sono casi potenziali calcolati sulle sedute, senza ipotizzare operazioni. [Confronti per sede](results/01_calendari.csv).
- **Sovrapposizioni.** 139 ISIN condivisi fra EU e TR. I due mercati non forniscono repliche statisticamente indipendenti.
- **Ricerca di alternative.** Sette archivi identificati dalle [impronte](inputs.sha256). Oltre ai pannelli principali, controllate 4.389.791 barre in 3.078 serie di fonte, con sovrapposizioni. Fra queste le 2.096 serie ETF Xetra ammesse nel catalogo OLC108, il campione USA149 e le 573 serie W18. Anche i cataloghi più ampi sono ricostruiti a posteriori. [Dettaglio](results/01_archivi.csv). La colonna off_calendar di questa tabella è un confronto preliminare con Xetra o NYSE, non un giudizio di anomalia per le altre sedi.

## Come riaprire ALFY-01

1. Recuperare un'anagrafica versionata per sede con intervalli effettivi, date di disponibilità e fondi rimossi. Per TR serve anche il listino effettivo del broker nel tempo. Verificare identificativi, leva e valuta di negoziazione.
2. Ricostruire i prezzi nominali e le azioni societarie con versioni storiche datate, trattare le revisioni solo dal momento documentato e distinguere i ritiri dai buchi di fonte. Applicare calendari per sede.
3. Ripetere i controlli sugli stessi input troncati e sulle revisioni, senza ridurre la soglia ADV per aumentare il campione. Se manca una storia ricostruibile, avviare una raccolta prospettica separata solo dopo averne definito le fonti.

**Nessun ALFY-02.** Non sono stati prodotti ranking, previsioni, backtest, serie di feature o target reali ammessi. I Parquet dimostrativi sono sintetici. I file di audit per ETF sono privati e separati. Nessun cambiamento ai riferimenti di Perseo.
