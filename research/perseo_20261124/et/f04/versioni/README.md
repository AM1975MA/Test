# F04 · I due ingressi di W13 e la calibrazione F7

29 dicembre 2026. **29 dei 31 file coincidono byte per byte con il manifesto W13.** Per i due rimanenti una seconda ricostruzione dagli archivi M4 e M6 conferma ogni valore della ristima F03. L'esecuzione con questi dati riproduce i tre piani F7, la calibrazione e i controlli storici. Restano da reperire le due copie fisiche indicate in `W13/fonti.sha256`. Le verifiche coprono i dati conservati e gli esiti ripetuti. Le impronte da sole non permettono di stabilire se gli originali assenti contenessero altre differenze.

## Dati confrontati

| Fonte anteriore e contenuto | Righe | Colonne | Celle con differenze |
|---|---:|---:|---:|
| M4, scadenze complete | 6.084 | 4 | 0 su 24.336 |
| M6, coppie complete | 33.304 | 30 | 0 su 999.120 |
| M4, porzione iniziale | 3.720 | 4 | 0 su 14.880 |
| M6, porzione iniziale | 22.083 | 30 | 0 su 662.490 |

Le prime due righe riguardano direttamente W13. Le porzioni iniziali sono controlli aggiuntivi e si sovrappongono alle serie complete. [Registro dei 31 ingressi](ingressi.csv) · [Impronte del contenuto](contenuti.csv) · [Coppie per area e periodo](aree.csv).

**M4.** Ho estratto dai coefficienti di M4 i quattro campi scelti da `W09/parents.py`, nell'ordine originario. I 216.016 byte del CSV completo coincidono con la decompressione di `W09/ridge_full.csv.gz` nell'archivio W09 e nella ristima F03. Tra questi due gzip di 23.983 byte cambiano soltanto byte del campo MTIME, posizioni da 4 a 7 contando da zero. Le ore registrate sono il 26 dicembre 2026 alle 20.54.11 UTC e il 29 dicembre alle 09.31.54 UTC. Lo stesso controllo passa sul prefisso. W13 legge le scadenze per verificare che l'ultima maturazione preceda il mese di previsione. Il vincolo vale per tutte le 6.084 righe.

**M6.** L'archivio F7 dell'11 dicembre contiene `m6/results/pair_forecasts.csv.gz` e `pair_prefix.csv.gz`. Ho riletto i decimali con `float_precision='round_trip'`, mantenuto l'ordine delle righe e allineato i campi per nome. La ristima di `pairs.pkl` coincide con i CSV per tipi, indice, valori numerici a livello di bit e posizioni dei valori mancanti. Cambiano le posizioni di 11 colonne nella serie completa e 10 nel prefisso. M6 usa `set(RF+DF)`, un insieme che non fissa l'ordine di iterazione. L'impronta di contenuto è calcolata sul CSV con colonne in ordine alfabetico, senza indice, con fine riga LF. Il confronto sui dati precede questa normalizzazione.

Le differenze documentate di MTIME e di ordine delle colonne riguardano le copie confrontabili. Sono spiegazioni plausibili della variabilità dei file e non provano la causa delle due impronte storiche discordanti.

## Effetto verificato sul calcolo

I due nuovi contenitori sono stati creati direttamente da M4 e M6. Due esecuzioni locali hanno restituito file identici. Il gzip omette il nome e usa MTIME zero. Il pickle conserva l'ordine dei campi M6 e usa il protocollo 5. [Manifesto aggiuntivo della copia di prova](sostitutivi.sha256). Il manifesto di W13 resta invariato.

- `W09/f7.py` passa i tre tagli del 14 giugno 2024, 30 giugno 2025 e 2 febbraio 2026. Le 86 proposte DD0 includono 56 calibrate e portano a 4 sostituzioni in TR.
- Le date dei piani sono 106 in TR, 83 in USA e 83 in EU. L'ultima data EU coincide con il limite del 2 novembre 2026. Restano 271 date prima di tale limite.
- `W13/calibra.py` oscura gli esiti con scadenza dal primo giorno del mese in poi. I 54 mesi da maggio 2022 a ottobre 2026 superano il controllo in ciascuna area. I 162 riscontri sono confronti storici sulla calibrazione, senza attestazione degli orari di pubblicazione.
- [Sei file con impronta esatta](conferma.csv) comprendono tre piani, la tabella delle proposte, la diagnostica W09 e il verbale mensile W13. La verifica dell'intera catena W13 è separata.

**Controllo dei sei campi di rischio.** Il codice W09 confronta la propria ricostruzione con i campi esterni di ET12 letti dalla griglia D2. Ho fornito a questa sola diagnostica i sei campi originali copiati da ET12, come nella procedura ET182. Si riproducono i 34 scarti di campo oltre la tolleranza assoluta di 10⁻¹², già registrati in W09. Sono 13 in TR, 21 in EU e zero in USA. Sul riferimento D2 rigenerato senza innesti, coincidono tutti i 31.212 valori dei sei campi su 5.202 sedute complessive. [Confronto per area e campo](diagnosi.csv). Qui non vengono ricalcolati i prezzi.

## Riproduzione con gli archivi privati

Ambiente della verifica con Python 3.12.16, pandas 2.2.3 e NumPy 2.3.5. Occorrono inoltre le dipendenze del codice F29. Usare soltanto sorgenti e pickle locali verificati. Gli ZIP M4, F7, W09 e W13 sono identificati dalle impronte complete in [versioni.py](versioni.py). `RISTIMA` è la radice della ristima W09 di F03, `BASE` è la copia di confronto dei 31 ingressi W13. `ORIG` contiene `Perseo_F29/frozen` e `ARCHIVI` contiene le fonti macro. `D2` deve contenere `et12/dati/D2` e `tmp` con la griglia rigenerata senza innesti. Le cartelle di uscita `nuovi` e `prova` devono essere nuove.

```sh
python3 -B versioni.py "$M4" "$F7" "$W09" "$W13" "$RISTIMA" "$BASE" nuovi
python3 -B conferma.py nuovi "$ORIG" "$ARCHIVI" "$D2" "$W09" "$W13" prova
python3 -B diagnosi.py prova "$D2"
```

[Conferma delle uscite](conferma.py) · [Diagnostica dei campi di rischio](diagnosi.py). Per la verifica completa usare una copia separata della base W13 con i due file `nuovi/W09/ridge_full.csv.gz` e `nuovi/rebuild/full/pairs.pkl` nelle rispettive posizioni. Confrontarla con `nuovi/tabelle/sostitutivi.sha256`, conservando anche il confronto con il manifesto storico. I contenitori ricostruiti dipendono dall'ambiente di serializzazione. In ambienti diversi vanno verificati anzitutto i confronti sui dati e le uscite.
