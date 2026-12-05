# U101 · La conferma del cluster e il ranking annuale

Nel decile USA, togliendo il 2025 dalla verifica 2024–2026, l'accuratezza passa dal 56,71% al 59,06%. Il guadagno di 2,35 punti ha un intervallo al 95% da −3,05 a +7,98 punti su 20 mesi valutabili. Sull'intero paniere USA il confronto sugli stessi anni dà −0,76 punti. Sul periodo 2020–2026 l'effetto sul ranking degli interi panieri è −0,24 punti in Europa, −0,34 negli USA e −0,07 su Trade Republic.

## Interi panieri

Ogni cella indica la percentuale di coppie di ETF ordinate correttamente prima e dopo l'aggiunta del cluster. Tra parentesi compare la differenza in punti percentuali, calcolata prima dell'arrotondamento. Ogni mese valutabile contribuisce una volta alla media.

| Anno | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| 2020 | 49,40 → 48,91 (−0,49) | 50,38 → 49,73 (−0,65) | 41,55 → 41,13 (−0,42) |
| 2021 | 50,97 → 50,24 (−0,72) | 46,65 → 47,89 (+1,24) | 46,20 → 46,80 (+0,59) |
| 2022 | 47,58 → 47,58 (+0,01) | 50,65 → 49,24 (−1,41) | 49,02 → 48,43 (−0,59) |
| 2023 | 47,69 → 46,96 (−0,73) | 51,99 → 52,12 (+0,13) | 50,65 → 50,61 (−0,04) |
| 2024 | 52,59 → 53,69 (+1,10) | 47,07 → 46,42 (−0,65) | 49,19 → 49,37 (+0,18) |
| 2025 | 55,39 → 54,69 (−0,71) | 52,19 → 51,98 (−0,21) | 55,87 → 55,14 (−0,73) |
| 2026 | 52,09 → 52,02 (−0,07) | 53,95 → 53,06 (−0,89) | 51,19 → 51,53 (+0,34) |
| Intero periodo | 50,78 → 50,55 (−0,24) | 50,33 → 49,99 (−0,34) | 49,97 → 49,90 (−0,07) |
| Intero periodo escluso il 2025 | 49,99 → 49,84 (−0,15) | 50,01 → 49,65 (−0,36) | 48,81 → 48,87 (+0,06) |

## Miglior decile del punteggio individuale U100

Questa tabella conserva esattamente il campione del test originale. Per ciascun mese si valuta il confronto fra i candidati con dati di cluster sufficienti.

| Anno | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| 2020 | 57,46 → 55,87 (−1,59) | 57,22 → 55,24 (−1,98) | 35,36 → 38,85 (+3,49) |
| 2021 | 46,62 → 47,23 (+0,61) | 40,28 → 46,11 (+5,83) | 43,06 → 46,08 (+3,02) |
| 2022 | 48,12 → 43,12 (−4,99) | 62,34 → 48,37 (−13,97) | 51,08 → 48,53 (−2,55) |
| 2023 | 55,28 → 62,89 (+7,60) | 36,83 → 49,68 (+12,86) | 54,40 → 52,92 (−1,49) |
| 2024 | 37,50 → 49,29 (+11,79) | 47,30 → 50,65 (+3,35) | 49,34 → 50,44 (+1,10) |
| 2025 | 61,99 → 60,46 (−1,53) | 40,67 → 58,46 (+17,79) | 55,83 → 54,53 (−1,31) |
| 2026 | 49,89 → 44,68 (−5,21) | 70,83 → 71,67 (+0,83) | 48,74 → 47,61 (−1,13) |
| Intero periodo | 51,21 → 52,11 (+0,89) | 49,89 → 53,38 (+3,49) | 49,76 → 49,54 (−0,22) |
| Intero periodo escluso il 2025 | 49,16 → 50,52 (+1,36) | 51,39 → 52,56 (+1,17) | 48,65 → 48,63 (−0,02) |

## Esclusione del 2025 negli USA

La prima coppia di righe conserva le previsioni originali. Nel controllo successivo si riaddestrano sia il modello base sia il modello con cluster escludendo dal loro addestramento ogni esito aperto o chiuso nel 2025. I segnali storici U100 e le quotazioni osservabili alla data della previsione seguono il protocollo originale. La prova più restrittiva esclude anche dicembre 2024 dalla valutazione perché il suo rendimento termina a gennaio 2025.

| Campione | Esclusione | Mesi valutabili | Base | Con cluster | Differenza | Intervallo 95% |
|---|---|---:|---:|---:|---:|---|
| Decile | Solo mesi di origine 2025 nella verifica | 20 | 56,71% | 59,06% | +2,35 | da −3,05 a +7,98 |
| Intero paniere | Solo mesi di origine 2025 nella verifica | 22 | 50,20% | 49,44% | −0,76 | da −1,59 a +0,19 |
| Decile | Anche esiti 2025 nell'addestramento | 20 | 57,38% | 57,56% | +0,18 | da −8,24 a +8,46 |
| Intero paniere | Anche esiti 2025 nell'addestramento | 22 | 50,06% | 49,39% | −0,68 | da −1,50 a +0,28 |
| Decile | Anche dicembre 2024 nella verifica | 19 | 59,70% | 58,83% | −0,86 | da −9,96 a +8,23 |
| Intero paniere | Anche dicembre 2024 nella verifica | 21 | 50,90% | 50,14% | −0,76 | da −1,77 a +0,34 |

## Metodo e copertura

- Lo stesso confronto usa il punteggio U100 e le misure di trend e accelerazione del ticker e del resto del mercato. Il modello esteso incorpora trend a 21 sedute, variazione della velocità tra le prime 16 e le ultime 5 sedute e concordanza di direzione e accelerazione fra ETF e cluster. Si esclude la famiglia dello stesso ETF. Parametri, penalizzazione ridge di 0,10, trattamento dei pareggi e peso uguale per mese seguono la prova originale.
- Per estendere il test dal decile all'intero paniere si riaddestrano i due modelli sul gruppo più ampio di ETF coperti, usando sempre gli stessi esempi nei due fit. Nel ranking esteso ogni ETF con segnale di cluster mancante mantiene il punteggio base. Un controllo mancante del modello base assume la propria media calcolata sullo storico di addestramento. Gli ETF con rendimento successivo mancante restano candidati e vengono esclusi solo dal calcolo dell'esito. Il CSV riporta anche il risultato sui soli ETF coperti dell'intero paniere.
- Il rendimento osservato va dall'apertura di un mese all'apertura del mese successivo. L'anno è quello dell'apertura iniziale. Il 2026 contiene le decisioni da gennaio a ottobre, con l'ultimo esito il 2 novembre. Il modello richiede 12 mesi con ranghi osservabili e usa esclusivamente esiti già maturi prima dell'apertura di decisione. Per iniziare dal 2020 si aggiunge il numero minimo di mesi anteriori necessario a questa soglia. Su Trade Republic lo storico consente di iniziare in ottobre 2020, quindi il dato 2020 copre tre mesi.
- Il precedente confronto 2024–2026 del decile è stato riprodotto per ogni mese e paniere. I punteggi individuali ricostruiti per l'inizializzazione combaciano con gli archivi nel tratto sovrapposto di inizio 2020. L'andamento dei ticker, le caratteristiche dei cluster e gli esiti ricalcolati sull'universo completo combaciano con i candidati archiviati. La verifica su dati troncati a luglio 2022 riproduce le misure mensili anteriori nei tre panieri.
- Gli intervalli al 95% ricampionano mesi appaiati in blocchi circolari di tre, con 10.000 repliche. Il 2024 e il 2026 sono ricampionati separatamente quando il 2025 è escluso. Gli intervalli sono descrittivi e la finestra è retrospettiva. I pesi di portafoglio non entrano nella prova.

## Riproduzione

Dalla radice del repository, con le barre U92 nella cartella CACHE e una cartella di lavoro WORK, eseguire i comandi seguenti.

```bash
P=research/perseo_20261124
A="$P/u101/informazione/annuale"
export OPENBLAS_NUM_THREADS=1
for m in EU USA TR
do
  python "$A/storico.py" "$P" "$CACHE" "$WORK/$m" "$m"
done
python "$A/ranking.py" "$P" "$CACHE" "$WORK" "$A"
```

[Risultati e intervalli](risultati.csv) · [Misure mensili e copertura](mesi.csv)
