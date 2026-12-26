# W10 · Quali ETF erano osservabili alla vigilia?

La ricostruzione dei cataloghi e delle serie di W09 senza Q riesce sui tre mercati. **L’elenco italiano di Trade Republic utilizzato in U91 fu consultato il 3 dicembre 2026**, dopo l'ultima valorizzazione del 2 novembre. Il confronto delle serie non permette di stabilire se ciascuno strumento fosse già acquistabile sul conto. Restano fuori gli eventuali ETF cessati o rimossi prima del censimento.

## 1 · Dai registri al catalogo

Il codice U64 ricava la famiglia dall’indice, dai nomi, dalla copertura valutaria, dalla strategia e dallo stato Xetra. Lo stato viene riletto da OLC108. Per tutti i 3.005 record TR, inclusi quelli esclusi, coincidono famiglia, copertura e categoria di ammissione. Si conservano i metadati descrittivi del registro e la sua composizione di fine periodo. Per USA ed EU si conservano le famiglie U69.

Ricalcolo delle ammissioni geografiche U91 con classificazione USA e tassonomia UE di EU_Original39, anagrafica TR di U19 riscontrata su U40, catalogo U64 e aggiunte U91. Come documentato in U91/FONTI.md si usa l’insieme degli ISIN U64 per la lista italiana. Il PDF datato del broker non è stato riletto. Coincidono tutte le 2.083 chiavi attive per mercato, ticker, simbolo, ISIN e origine. Le 1.848 linee TR coincidono per ISIN, simbolo e data iniziale di negoziazione con il catalogo Xetra OLC108. Nessuna chiusura TR osservata precede la rispettiva data di prima negoziazione.

| Area | Candidati | Attivi U91 | Famiglie | Con almeno una chiusura nel pannello |
|---|---:|---:|---:|---:|
| TR | 1.850 | 1.848 | 1.344 | 1.846 |
| USA | 151 | 76 | 73 | 76 |
| EU | 169 | 159 | 116 | 157 |

Due strumenti sulle materie prime comuni a TR ed EU non hanno chiusure nel pannello. Sono inclusi tra gli attivi formali.

## 2 · Dalle fonti alle barre

Ricostruzione U92 su quattro archivi con controllo delle impronte, aggiunte USA da U91 e confronto col pannello F29 usato da W09 senza Q. Coincidono TR ed EU. Negli USA le differenze interessano solo XSD e KIE. Applicando il precedente archivio consolidato U109 coincidono date, identificativi e tutte le 23.877.880 celle delle cinque matrici apertura, massimo, minimo, chiusura e volume, incluse le assenze, con tolleranza assoluta 10⁻¹⁰. U109 rimane un dato consolidato. Le serie retrospettive possono contenere revisioni e aggiustamenti. Gli scambi su Xetra non misurano il denaro e la lettera sulla sede del broker.

## 3 · Disponibilità alla data

Si osserva la chiusura positiva finita della seduta locale immediatamente precedente. Per TR è richiesto anche volume positivo. Lo stress richiede inoltre almeno 50 presenze nelle ultime 63 sedute e prima chiusura disponibile al più tardi alla seduta t−126. Controllo con troncamento alla vigilia di ogni piano sui tre mercati. Le prime aperture mensili seguenti coprono 82 mesi da gennaio 2020 a ottobre 2026.

| Area | Vigilia iniziale → finale | Stress iniziale → finale | Titoli-mese ammessi | Titoli-mese in stress |
|---|---:|---:|---:|---:|
| TR | 790 → 1.773 | 587 → 1.605 | 103.380 | 89.509 |
| USA | 76 → 76 | 76 → 76 | 6.232 | 6.232 |
| EU | 134 → 156 | 123 → 154 | 11.736 | 11.350 |

Sui piani D di W09 senza Q, compresi quelli inframensili, viene esclusa una sola delle 210 linee TR, il 3 maggio 2023. Nessuna esclusione sulle 164 linee USA e sulle 164 EU. Controllando separatamente gli acquisti simulati di E0414 e S11 nel caso base senza Q, incluse le riaperture, lo stress intercetta 2 acquisti su 387 in TR, 0 su 355 negli USA e 5 su 341 in EU. I due acquisti TR sono lo stesso strumento il 7 dicembre 2023 nei due modelli. Tutti gli scarti precedono il 2024. Questo controllo sugli ordini avviene a posteriori ed è separato dallo stress sui soli piani.

La disponibilità rilevata nei prezzi riduce il rischio di usare serie non ancora iniziate. La verifica della composizione storica richiede elenchi datati con cessazioni, abilitazioni e orari di disponibilità delle fonti. Lo stress non ricostruisce le alternative che avrebbero potuto entrare in graduatoria in assenza delle esclusioni retrospettive.

## Riproduzione

Dopo la replica W09, dalla directory contenente W09, W10 e private, eseguire `python -B W10/universi.py`. Le fonti corrispondono a W09/fonti.sha256. I controlli aggregati sono in universi.csv, universi_mesi.csv e universi_barre.csv. Le maschere giornaliere per il conto e i dettagli per strumento, piano e anomalie d’acquisto rimangono nel pacchetto privato. Le ultime due colonne di ciascuna maschera rappresentano liquidità e sono sempre false.
