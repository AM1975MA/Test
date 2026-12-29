# F05 · Origine dei rendimenti W11

**Il 79,60% TR e il 100,77% USA appartengono alla stessa versione semplificata di W11.** Sono CAGR simulati su cataloghi diversi dal 2 gennaio 2024 all'apertura del 2 novembre 2026. La regola mensile sceglie il maggiore capitale interno fra 13 strategie. W11 graduale penalizza invece il calo eccedente quello di Ridge. La tabella usa gli ingressi storici W10 e il calendario originale.

| Area e versione | CAGR | Calo massimo | Da 10.000 a | CAGR fino a dicembre 2025 | Gen–ott 2026 | CAGR mediano nelle 30 metà |
|---|---:|---:|---:|---:|---:|---:|
| TR semplificata | 79,60% | −27,70% | 52.559 € | 55,70% | 116,67% | 21,17% |
| TR graduale | 79,25% | −26,12% | 52.271 € | 55,27% | 116,67% | 20,96% |
| USA semplificata | 100,77% | −29,17% | 72.068 $ | 96,83% | 85,84% | 27,14% |
| USA graduale | 87,74% | −29,20% | 59.591 $ | 79,20% | 85,41% | 22,54% |
| EU semplificata | 22,00% | −24,17% | 17.569 € | 10,09% | 44,92% | 10,97% |
| EU graduale | 22,93% | −20,59% | 17.949 € | 11,29% | 44,90% | 11,23% |

Il 2026 è un rendimento di dieci mesi. Il conto esterno parte liquido e misura il calo alle aperture. Quote intere sul 95% del capitale, una unità locale di commissione, 15 punti base per lato, altri 10 sugli stop. Prezzi Xetra nominali e dividendi lordi separati su TR, prezzi rettificati in USA ed EU. Nessuna imposta né vendita finale. La versione di base dimensiona ed esegue alla stessa apertura con ricavi delle vendite subito disponibili e senza limiti di volume. L'esecuzione rimane ipotetica.

## Da dove viene il risultato

- **Nomi.** In TR i tre ETF con il maggior contributo monetario fra 43 negoziati dalla semplificata generano 35.177,40 € su 42.558,68 € di utile simulato, l'82,66%. In USA sono l'80,65% e in EU il 73,93%. Il contributo include acquisti, vendite, costi, eventuali distribuzioni e valorizzazione finale. È una scomposizione del conto realizzato. Non stima quanto sarebbe rimasto rimuovendo i titoli.
- **Mesi.** Maggio, agosto e febbraio 2026 valgono insieme il 40,62% della crescita logaritmica TR della semplificata. Il denominatore è la somma dei log rendimenti dei 34 mesi, distinta dall'utile monetario. [Contributi](contributi.csv)
- **Composizione.** La semplificata su TR sceglie H_E0414 in 27 mesi su 34, contro 105 scelte su 1.020 nelle metà. Negli USA sceglie H_S11 in 32 mesi su 34, contro 344 su 1.020. Nessuna metà TR o USA supera il rispettivo catalogo intero della semplificata. Una sola supera quello EU. Le 15 divisioni W17 per area condividono periodi, titoli e ingressi. Restano retrospettive anche per l'anzianità usata nella loro costruzione. [Scelte](scelte.csv) · [Confronti](trasferimento.csv) · [Conti](conti_W17.csv)
- **Cassa.** In 43 delle 57 sedute di acquisto TR della semplificata, la spesa complessiva comprensiva dei costi supera la cassa precedente alle operazioni. Negli USA succede in 28 sedute su 51, in EU in 30 su 40. Tre dei 145 abbinamenti titolo-seduta TR superano l'intero volume osservato, fino al 580,56%. I due strumenti interessati non sono fra i primi tre per contributo. Questa distinzione non misura l'effetto sul conto degli acquisti che sarebbero stati rinviati.

## Confronti storici da tenere distinti

| Prova TR | CAGR | Aspetto verificato |
|---|---:|---|
| W10, Ridge 0,1 + UNICA | 28,33% | Riferimento sul periodo breve |
| W10, H_E0414 e H_S11 | 85,60% e 84,99% | Due politiche individuali della griglia, con i vincoli originari |
| W11, semplificata a una e due sedute | 57,76% e 44,04% | Identiche scelte mensili, altri vincoli di base invariati |
| W11, semplificata in stress | 40,00% | Una seduta, 30 punti base per lato e 50 ulteriori sugli stop, tetto all'1% della mediana sui soli acquisti |
| W12, graduale senza E0414 e S11 | 79,72% | Ricalcolata la scelta sulle restanti strategie, persistono tre superamenti di volume |
| W13, E0013 con revisioni e filtro | 72,93% | Quantità alla chiusura precedente e verifica preventiva della liquidità |
| W14, E0013 con revisioni e filtro | 72,84% | Esecuzioni parziali, tetto del 10% della mediana a 20 sedute |
| W14 e W15, sola gestione della liquidità | 85,82% | Alternativa o filtro, disegno separato da W11 |
| W14 e W15, stessa scelta in stress a due sedute | 43,18% | 30 e 50 punti base, limite del 5% della mediana. Un ordine supera il volume della giornata |
| W14 e W15, aggiungendo il 5% del volume finale | 41,00% | Acquisti finanziati anche dalle vendite della seduta in 49 giorni su 82 con acquisti |

Il 41% comprende un limite noto a consuntivo e la compensazione nella stessa seduta. Applicare la prenotazione preventiva di F04 cambia l'esperimento. Il 34° mese è ottobre 2026 in tutti i confronti. In [riferimenti.csv](riferimenti.csv) i valori di soglia zero indicano limite assente. I costi riportano commissioni e attrito per lato. Lo slittamento degli stop è già nel prezzo. Lo scoperto massimo è la maggiore spesa giornaliera di acquisto eccedente la cassa a inizio seduta, prima di compensare gli incassi. Le quantità lorde degli acquisti e delle vendite sono cumulate per titolo e seduta. I volumi non positivi o assenti sono contati a parte.

## Come sono stati verificati i risultati

Il [controllo](riscontro.py) legge otto archivi originali senza importarne i simulatori. Ricostruisce la cassa dai movimenti, valorizza le posizioni all'apertura e verifica costi e saldi. I dati dei 287 conti W11 coincidono, inclusi 206.017 saldi e 52.588 movimenti. Le 41 serie di base W16 coincidono con W11 anche per gli ordini. W17 conserva i saldi interni dal 1° aprile 2022 all'apertura del 1° settembre 2026. Dai 1.209 giornali interni il controllo ricava capitale e massimo calo a ogni scadenza, prima degli ordini della prima apertura del mese precedente, e ritrova le 6.324 decisioni dei due selettori. Di queste 204 riguardano i cataloghi interi e coincidono con W11. Negli archivi W17 le lettere G, L e M indicano graduale, semplificata e controllo sul momentum semestrale. Le scelte F05 su nuovi ingressi sono analizzate a parte.

Complessivamente, inclusi controlli interni e duplicazioni fra versioni, sono riconciliati 2.114 conti con 2.002.406 saldi e 462.924 movimenti. Scarto massimo inferiore a 5,1 × 10⁻¹¹ unità locali. W10 e W12–15 sono controllati su varianti selezionate. Per W13 restano i due ingressi alternativi documentati da F04. La verifica riguarda i conti e le scelte a valle dei dati conservati. La disponibilità degli ingressi in tempo reale, la profondità di mercato e gli eseguiti del broker restano aperti. [Riepilogo](verifiche.csv)

Con Python 3.12, NumPy 2.3.5 e pandas 2.2.3 eseguire il comando seguente con percorsi assoluti. A contiene gli [otto archivi](archivi.sha256). R è la radice dei conti ricostruita secondo [F03](https://github.com/AM1975MA/Test/blob/7c6c0c9e0508d7c0e03375b0f7036082b5ee37ac/research/perseo_20261124/et/f03/REPLICA.md) con le [sei fonti dei prezzi](prezzi.sha256). D è una directory di uscita separata.

```bash
python3 -B riscontro.py "$A" "$R" "$D"
```
