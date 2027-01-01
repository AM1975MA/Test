# Perseo ETF · OP1 · Opportunità e stallo

1 gennaio 2027 · Ricerca retrospettiva. [Piano iniziale](PIANO.md), [copertura](COPERTURA.md), [perimetro aggiuntivo](ESTENSIONE.md) e [controllo di vigilia](VIGILIA.md). Il riferimento è F13 Z, con I150 come confronto. Nessuna modifica operativa.

## Risposta alla domanda

Su TR il problema principale è concentrato nelle perdite del 2022. Nei 22 mesi ordinari del 2022–23 il rendimento composto di Z è −5,25%, gli altri due mesi rendono insieme +61,37% e il biennio +52,90%. Nel 2022–24 i 32 mesi ordinari salgono già a +16,35%, i quattro picchi a +111,34% e il totale a +145,90%. Le date sono definite a posteriori sulla base di Z c1. I due fattori di crescita si moltiplicano. Il risultato dei soli mesi ordinari non è un rendimento consecutivo.

| TR, apertura iniziale fino alla prima del periodo successivo | Z | ETF positivi su esiti misurabili | Coppia fissa migliore a posteriori |
|---|---:|---:|---:|
| 2022 | −5,66% | 33/322 | +83,87% |
| 2023 | +62,08% | 334/386 | +54,40% |
| 2024 | +60,82% | 426/468 | +52,57% |
| 2022–23 | +52,90% | 162/395 | +57,21% |
| 2022–24 | +145,90% | 280/405 | +104,34% |

Ogni riga sceglie i due rendimenti maggiori di quella finestra nel [catalogo esteso](out/fissi_estesi.csv). Due linee da 5.000 euro con liquidità residua, nessuna rotazione, nessuno stop. Nel triennio restano fuori 14 acquisti mancati e 45 uscite non integralmente misurabili su 464 candidati iniziali. Le migliori coppie annuali non si concatenano. Nel [sottoinsieme liquido](out/periodi.csv) il massimo misurabile è molto diverso. Nel 2022 scende al +24,94%. Il catalogo esteso è stato aggiunto dopo aver rilevato che il filtro più stretto copriva poco delle posizioni di Z.

- [Opportunità per mese](out/universi.csv) e [sintesi](out/universi_sintesi.csv). Nei 22 ordinari del biennio il catalogo esteso con un ETF per gruppo ha 467 candidati medi e copre l’85,07% del capitale investito da Z sommato sulle sedute. In tutti i 22 mesi almeno due titoli superano il 2% netto, in sette almeno un quarto lo supera. Negli 11 mesi negativi in media il 4,95% della lista supera il 2%, il 5,57% sui soli esiti misurabili. [Attribuendo un successo a ogni uscita incompleta](out/limiti.csv), nessuno degli 11 raggiunge il 25%. La coincidenza con il catalogo di inizio mese può cambiare per gli ingressi successivi.
- [Filtro liquido](out/ampiezza.csv). Stessi 22 mesi, 70 candidati medi, 25,71% del capitale investito coperto e 18 mesi con almeno due oltre +2%. La [prova nelle 90 metà](out/panieri.csv) è di sola diffusione sul filtro liquido. Per le 30 metà TR nel biennio, mediana 16 mesi con due oltre +2% e 7 con almeno un quarto sopra soglia. Le metà sono sovrapposte. EU nel 2024 è spesso ridotta a uno o due titoli. [Filtro meno rigido](out/mesi.csv) con 240 rendimenti validi e soglie in COPERTURA.md.
- [Conto](out/conti.csv) e [mesi](out/mensili_conti.csv). Su TR nessuna delle otto regole mensili liquide con sole informazioni di vigilia migliora il triennio. L2 +136,20% contro +145,90%, nonostante +18,87% contro +16,35% sugli ordinari. USA +83,54% di Z, nessuna delle otto lo supera. EU +37,09%, M +38,46% ma peggiora entrambi i picchi. [Bande esplorative](out/intervalli.csv) simultanee per otto regole in ciascuna area sul rendimento relativo al riferimento, 4.999 ricampionamenti circolari di 3 e 6 mesi. Nessun limite inferiore positivo su TR. Le differenze di calendario, i filtri posteriori e la selezione storica di Z limitano le conclusioni.
- [Cambi singoli](out/isolati.csv) e [difesa](out/difesa.csv). Solo 6 delle 176 prove isolate con segnali di vigilia portano i 22 ordinari sopra zero. La continuità a giugno 2022 li porta al +5,17%, la cassa al +4,78% e migliora anche il triennio al +172,66%. La data è scelta conoscendo le perdite. L’obiettivo di cassa non garantisce esecuzione integrale. Restano commissioni e talvolta posizioni in attesa di vendita. A luglio invece la cassa riduce il biennio al +37,73%. Gli effetti includono tutte le operazioni successive e non sono additivi.
- [Segnale](out/segnale.csv), [esiti](out/prima.csv) e [dettaglio](out/prima_mesi.csv). Scarsa partecipazione ai rialzi prima di giugno e luglio 2022. Obiettivo di cassa sotto soglia +89,68% nel triennio, 14 attivazioni inclusi 6 mesi negativi e 2 picchi. Metà esposizione +126,57%, calo massimo −13,10% contro −17,77% di Z. L’uscita generalizzata perde parte dei rimbalzi. Il risultato indica di separare l’uscita dal successivo rientro, da verificare su dati nuovi.

## Legenda

- M ordina per rendimento da 252 a 21 sedute prima, F per frequenza dei rialzi sullo stesso intervallo, T per rendimento a 63 sedute, L per liquidità media a 21 sedute. Il suffisso 2 mantiene la prima posizione di Z e usa la prima scelta distinta per la seconda. I150 aumenta la quota indice entro il totale disponibile. O e R usano informazione futura, rispettivamente sui liquidi o sui dieci più forti per M. I nomi sono ordinati per prova mensile fissa e poi simulati nel motore. Non sono massimi matematici.
- Nelle tabelle prima, C mira alla cassa, B dimezza, D ritarda C di un mese, T e T2 scelgono sui 63 giorni solo se il segnale scatta. R2 sceglie a posteriori il sostituto della seconda posizione fra dieci candidati a 63 sedute del campione esteso. In TR arriva al +177,22%, in USA al +79,95%, in EU al +51,32%. Si tratta di una misura retrospettiva. Le disponibilità nel catalogo a inizio mese sono stimate. OP1E usa il cambio del giorno di apertura per dimensionare il confronto descrittivo in USA, OP1G il cambio di vigilia per la selezione.
- In universi i codici cap, gruppi e liquidi indicano rispettivamente capienza senza raggruppare, capienza con un rappresentante per gruppo, requisiti OP1B. La colonna due conta singoli ETF acquistati con uscita misurabile oltre +2%. Una coppia può contenere due ETF esposti allo stesso settore. Per la prova fissa si usa il 95% della linea sulla chiusura precedente, con limite di acquisto al 102%, capacità su entrambi i lati, commissioni e residuo in valuta locale. Una mancata entrata rimane in cassa nei quantili mensili, una vendita non coperta dal volume viene esclusa dai quantili e segnalata. La quota oltre soglia conserva l'intera lista al denominatore.
- Tutti i rendimenti in percentuale salvo tc.csv in frazioni e Sharpe adimensionale. Un investimento iniziale equivalente a 10.000 euro nel 2020 per i conti, con conversione USA TC09, senza riavvio a gennaio 2022. Valutazione giornaliera alle aperture locali. Costi e ritardi nel piano. Imposte, conversioni a pagamento, remunerazione della cassa ed esecuzioni intraday reali non simulate. Dati ricostruiti, possibili distorsioni da sopravvivenza e classificazione. Mancano gli elenchi storici giornalieri del broker e il volume esatto d'asta. La liquidità osservata sull’intera seduta serve da limite di esecuzione simulata, non da dato per scegliere.
- [Controllo contabile](out/controlli.csv) per i 1.032 percorsi iniziali, poi 180 simulazioni supplementari di cui 9 repliche c1 e 72 percorsi di vigilia. Ordini e valori sono riconciliati nel codice di TC09. [Controllo esterno](out/tc.csv) su rendimenti anonimi di Z per tre aree con TradingCalc 2.17.0, due scarti di scala da evitare sono frazioni/percentuali e mensile/giornaliero. Dodici metriche replicate entro 10⁻⁹. Questo riscontro riguarda l'aritmetica dei rendimenti giornalieri.

## Replica locale

In una cartella vuota con op1 e gli otto archivi di [fonti.sha256](fonti.sha256) disponibili in una directory autorizzata, usare Bash, Python 3.12 con NumPy, pandas e SciPy, Node, sha256sum e unzip. Il codice impiega il simulatore E/J di X8 senza modificarlo. Per il controllo TC copiare da priv i tre res_*.json storici prima di avviare run.sh. Il codice non effettua invii a servizi esterni.

```bash
bash op1/run.sh /percorso/archivi
```

Per verificare le tabelle usare il manifesto in op1. Nell'archivio privato sono inclusi il rapporto, le tabelle di dettaglio, le decisioni, gli ordini e le risposte numeriche. Gli otto archivi preesistenti restano separati. Conferme su nuove date e riesame indipendente restano aperti.
