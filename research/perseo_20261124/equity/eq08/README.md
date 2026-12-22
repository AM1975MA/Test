# EQ08 · Pesi e selezione delle coppie su azioni ed ETF

22 dicembre 2026 · [Piano antecedente alle simulazioni](https://github.com/AM1975MA/Test/blob/9d54684d3a7c2d76025dcc0cf711dcf5c1284f51/research/perseo_20261124/equity/eq08/PIANO.md) · [Correzione tecnica](CORREZIONE.md) · [Rapporto interattivo](Perseo_EQ08.html) · [Sintesi dei 112 confronti e controlli](sintesi.csv) · [Verifiche](verifiche.csv)

**B supera i criteri di ricerca sulle azioni e sugli ETF USA.** Nessuna variante li supera in Europa o su TR. Mantenere B per una conferma su periodi nuovi negli Stati Uniti e A come confronto difensivo su TR. Nessun cambio operativo. La prova riguarda le coppie mensili e non riproduce gli stop o gli altri interventi di UNICA.

## 1. Sulle azioni aiuta assegnare un ruolo specifico al rischio individuale?

B conserva la coppia e la quota complessiva di D3. Cambia la ripartizione in 23 piani su 34, con 127 ordini, quota media investita del 71,71% per entrambi e costi cumulati di 2.685 USD contro 2.276. Su 10.000 USD chiude a 47.631 contro 40.046. Nel 2026 fino al 2 novembre perde il 13,21% contro il 17,85%. In 19/20 sottopanieri migliora sia il conteggio relativo allo Sharpe sia quello relativo al Sortino, misurati separatamente. Il vantaggio di capitale sul catalogo resta positivo in tutte le 34 esclusioni di un mese senza rifare le scelte.

Le sostituzioni C–E non superano i criteri. C migliora il CAGR del catalogo, ma vince solo in 7/20 sottopanieri e peggiora il calo. A contiene meglio le perdite in tutti i 20, sacrificando rendimento.

## 2. Il risultato si trasferisce?

In TR B vince sul CAGR in 2/90 panieri e peggiora il calo mediano. A diminuisce il calo in 78/90 e lo porta dal 24,90% al 17,04% come mediana. Sul catalogo il 50/50 senza tagli rende il 53,79%, con calo 32,12%, contro 37,43% e 16,88% per D3. Il controllo privo di difese supera D3 per CAGR in tutti i 90 panieri di ciascun universo ETF. La scelta della protezione ha un costo rilevante.

Negli ETF USA B migliora il CAGR rispetto a D3 in 67/90 e il calo in 64/90. In Europa A offre un calo minore in 79/90, ma migliora il CAGR in 45/90. La regola richiedeva una maggioranza stretta. I benchmark, la composizione e la dimensione degli universi differiscono. Questi dati non isolano la causa delle differenze fra mercati.

## 3. Confronti in base

Le prime quattro metriche riguardano il catalogo completo. Le mediane e le vittorie si riferiscono ai soli sottopanieri fissi sovrapposti. Il Δ appaiato è la mediana delle differenze di CAGR contro D3 sul medesimo paniere, in punti percentuali. I cali sono perdite in valore assoluto, minore è meglio.

### Azioni USA

| Regola | CAGR | Calo | Sharpe | Sortino | CAGR mediano | Calo mediano | Δ appaiato | Vittorie CAGR | Calo inferiore |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D3 | 63,17% | 31,57% | 1,27 | 3,65 | 32,20% | 37,88% | — | — | — |
| A | 43,80% | 26,87% | 1,21 | 3,29 | 23,86% | 31,11% | −10,66 | 0/20 | 20/20 |
| B | 73,47% | 29,90% | 1,34 | 4,31 | 51,42% | 37,64% | 14,21 | 18/20 | 12/20 |
| C | 66,93% | 39,68% | 1,28 | 3,42 | 36,03% | 40,44% | −4,07 | 7/20 | 6/20 |
| D | 51,89% | 36,46% | 1,11 | 2,88 | 25,36% | 42,33% | −4,55 | 3/20 | 2/20 |
| E | 53,35% | 32,97% | 1,18 | 3,14 | 33,08% | 38,19% | 2,67 | 10/20 | 9/20 |
| 50/50 | 57,19% | 54,71% | 1,07 | 2,11 | 29,20% | 55,23% | −2,57 | 8/20 | 0/20 |

### ETF Trade Republic

| Regola | CAGR | Calo | Sharpe | Sortino | CAGR mediano | Calo mediano | Δ appaiato | Vittorie CAGR | Calo inferiore |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D3 | 37,43% | 16,88% | 1,38 | 4,49 | 23,90% | 24,90% | — | — | — |
| A | 33,43% | 15,57% | 1,26 | 4,10 | 22,63% | 17,04% | −1,31 | 33/90 | 78/90 |
| B | 31,72% | 24,29% | 1,13 | 2,95 | 18,63% | 26,21% | −5,00 | 2/90 | 13/90 |
| C | 28,40% | 20,62% | 0,98 | 3,15 | 16,78% | 25,89% | −6,62 | 14/90 | 19/90 |
| D | 33,06% | 25,13% | 1,15 | 2,71 | 18,44% | 26,20% | −4,28 | 14/90 | 6/90 |
| E | 36,11% | 15,63% | 1,36 | 4,38 | 23,17% | 22,10% | −1,03 | 29/90 | 43/90 |
| 50/50 | 53,79% | 32,12% | 1,46 | 3,79 | 37,43% | 30,02% | 13,01 | 90/90 | 12/90 |

### ETF Europa

| Regola | CAGR | Calo | Sharpe | Sortino | CAGR mediano | Calo mediano | Δ appaiato | Vittorie CAGR | Calo inferiore |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D3 | 18,70% | 11,25% | 1,77 | 4,33 | 14,88% | 13,10% | — | — | — |
| A | 19,00% | 8,99% | 1,71 | 4,66 | 15,33% | 10,44% | 0,01 | 45/90 | 79/90 |
| B | 17,00% | 11,13% | 1,72 | 4,10 | 14,11% | 13,16% | −1,02 | 17/90 | 47/90 |
| C | 19,09% | 11,25% | 1,86 | 4,24 | 13,86% | 13,30% | −0,71 | 25/90 | 25/90 |
| D | 17,40% | 11,59% | 1,62 | 3,67 | 14,80% | 13,01% | −0,25 | 42/90 | 27/90 |
| E | 14,77% | 11,25% | 1,47 | 3,27 | 13,77% | 13,10% | −0,99 | 28/90 | 23/90 |
| 50/50 | 25,69% | 18,50% | 1,81 | 4,07 | 21,40% | 20,56% | 6,43 | 90/90 | 0/90 |

### ETF USA

| Regola | CAGR | Calo | Sharpe | Sortino | CAGR mediano | Calo mediano | Δ appaiato | Vittorie CAGR | Calo inferiore |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D3 | 36,41% | 20,32% | 1,49 | 3,41 | 25,03% | 21,42% | — | — | — |
| A | 19,69% | 20,32% | 1,09 | 2,25 | 13,48% | 20,32% | −12,20 | 0/90 | 59/90 |
| B | 37,81% | 18,62% | 1,63 | 3,61 | 26,70% | 21,20% | 1,88 | 67/90 | 64/90 |
| C | 24,63% | 19,85% | 1,14 | 2,33 | 21,35% | 21,47% | −4,49 | 21/90 | 35/90 |
| D | 20,96% | 25,04% | 0,97 | 1,55 | 13,56% | 23,97% | −9,59 | 6/90 | 27/90 |
| E | 24,94% | 20,32% | 1,38 | 2,59 | 22,11% | 22,37% | −2,49 | 21/90 | 8/90 |
| 50/50 | 55,66% | 22,63% | 1,68 | 4,61 | 37,20% | 24,20% | 10,81 | 90/90 | 23/90 |

## Stress · differenza mediana appaiata di CAGR di B rispetto a D3

| Area | Base | 30 pb | Ritardo | Entrambi |
|---|---:|---:|---:|---:|
| AZ | 14,21 | 13,89 | 13,35 | 13,05 |
| TR | −5,00 | −4,92 | −5,77 | −5,65 |
| EU | −1,02 | −1,03 | −1,60 | −1,56 |
| USA | 1,88 | 1,76 | 2,68 | 2,54 |

Tutti gli scarti della tabella di stress sono in punti percentuali. Gli scenari includono una commissione fissa di 1 per ordine oltre al costo variabile. Il criterio richiede CAGR mediano sopra D3, una maggioranza di miglioramenti appaiati, calo mediano peggiore di al massimo un punto e mediana degli scarti positiva in ogni stress. Le due candidature restano esplorative. Sul catalogo l’intervallo simultaneo del Δ CAGR di B include zero sia sulle azioni (da −30,63 a +106,67 punti) sia sugli ETF USA (da −8,79 a +8,11). 10.000 ricampionamenti mensili appaiati a blocchi circolari di tre, correzione Bonferroni sui cinque confronti per area, livello familiare nominale 95%. La correzione non copre gli studi precedenti.

## 4. Regole, dati e sequenza temporale

- D3 riduce la quota totale del 75% del massimo rischio segnalato di mercato e cluster mediati. Su tre letture serve aumento positivo, accelerazione almeno 0,20 e livello almeno 0,50. A usa prima il limite di mercato, poi la riduzione di gruppo. B ripartisce la quota D3 da 25/75 a 75/25 in base alla differenza fra rischi individuali segnalati. C spareggia il secondo titolare con la prima riserva, D penalizza divergenze negative, E premia quelle positive. Le regole precise sono nel piano. Il 50/50 (EQ) usa le due scelte originali senza riduzioni.
- Dal 2 gennaio 2024 al 2 novembre 2026, 34 piani e 142 chiusure settimanali per area più la chiusura prima di ogni piano. Nessun ordine settimanale. Per le azioni U94 in espansione con esiti maturati, F7, 4 repliche troncate e verifica di D3 contro EQ07 su tutti gli 84 conti di riferimento. Per gli ETF riuso delle coppie e delle priorità storiche datate ET201, verificate contro gli archivi. Non è stato rifatto l’addestramento dei modelli a monte degli ETF. Le nuove regole di rischio sono fisse.
- ETF TR 1.848 strumenti, benchmark IE00B5BMR087. EU 159, EXSA.DE. USA 76, SPY. Gruppi Ward su 126 sedute, 40 gruppi per le letture di rischio su tutto il catalogo. Il gruppo esclude il titolo nella media dei pari e usa rendimento dei pari zero se isolato. Con storia insufficiente il punteggio di titolo e gruppo è 0,50. Tra le 32.032 osservazioni di titolari per area ETF risultano 1.274 casi neutri su TR, 386 EU e nessuno USA. La natura dei gruppi può cambiare molto fra cataloghi di taglia diversa.
- Ordini alla seconda apertura mensile o alla data della prima proposta se successiva (TR settembre 2024 e 2025). Le revisioni successive sono ignorate. Quote frazionarie, liquidità infruttifera, capitale 10.000 EUR per TR ed EU e 10.000 USD negli USA. Base 15 pb per lato, stress 30 pb e/o ritardo di una seduta. 1.238 rinvii aggiuntivi per aperture non osservate fra tutti i conti TR, massimo 13 sedute, nessun annullamento. Prezzi rettificati, senza cambio, imposte e vendita conclusiva. Calo sulle aperture, Sharpe e Sortino annualizzati dai mesi a riferimento zero.
- [8.232 conti e 960.104 ordini simulati](audit.csv). Le prime elaborazioni TR/EU sono invalidate. Separare le chiusure osservate per i segnali e le aperture per gli ordini cambia alcuni risultati. In EU A passa da 52 a 45 vittorie di CAGR su 90 e perde la qualifica. Azioni e USA invariati. [Traccia](prima_non_valida.csv) riservata al controllo. Tutte le tabelle finali usano il ricalcolo.
- Walk forward condizionato agli universi retrospettivi, alle serie rettificate rivedibili e agli ingressi ETF archiviati. Possibile assenza di strumenti usciti. Sottopanieri correlati, mesi già studiati, nessun eseguito reale TR. Riesaminare su composizioni dell’epoca e date nuove.

## Replica

Nella radice degli archivi privati EQ02–EQ07 aggiungere EQ08. Eseguire i comandi seguenti con le dipendenze congelate EQ02. I tre file privati *_input.npz bastano per i soli ETF. Per rigenerarli da zero servono le fonti originali ET201, ET182 e F29 elencate in input.sha256 e il comando python -B eq08/fonti.py. Il codice salva i saldi mensili in nav. Gli ordini in fills seguono le righe conti_AREA.csv, separati dal vettore lengths. Il confronto con la prima elaborazione USA legge solo i risultati già salvati dopo il calcolo.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c eq08/privato.sha256
python -B eq08/replica.py
python -B eq08/azioni.py
python -B eq08/conti08.py AZ
for area in TR EU USA
do
  python -B eq08/etf.py "$area"
  python -B eq08/conti08.py "$area"
done
for step in misure verifica rapporto
do
  python -B eq08/$step.py
done
```
