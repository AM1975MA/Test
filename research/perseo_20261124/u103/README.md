# Perseo U103 · Prevedere il miglior decile del mese successivo

Il solo cambio di obiettivo porta la quota di vincitori intercettati negli USA dal 14,63% al 23,63%, mentre il CAGR netto del portafoglio scende dal 10,74% all'8,17%. L'Europa migliora su entrambe le misure nel periodo completo. Su Trade Republic la quota di vincitori varia di 0,04 punti. La soglia fissata prima della prova richiedeva almeno cinque punti percentuali di vincitori intercettati in più e un rendimento netto superiore in ogni paniere. U103 rimane un esperimento di ricerca.

## Confronto su 82 mesi

Ogni cella indica U100 → U103. La quota di vincitori è la frazione del futuro miglior decile individuata dal primo decile del modello, calcolata prima per mese e poi mediata. Il rendimento è quello del primo decile equiponderato dopo i costi del simulatore, con ordini alle aperture mensili e una commissione dello 0,15% per lato. Il confronto copre il 2 gennaio 2020–2 novembre 2026.

| Paniere | Vincitori intercettati | CAGR netto | Rendimento netto cumulato |
|---|---:|---:|---:|
| Europa | 14,78% → 16,60% | 4,66% → 5,98% | 36,51% → 48,75% |
| USA | 14,63% → 23,63% | 10,74% → 8,17% | 100,80% → 71,00% |
| Trade Republic | 18,93% → 18,97% | 6,24% → 6,67% | 51,26% → 55,46% |

Negli USA ciascun modello seleziona 656 posizioni ETF-mese. I titoli nel decile migliore salgono da 96 a 155 e quelli nel decile peggiore da 84 a 151. Il nuovo obiettivo assegna lo stesso esito a tutti gli ETF che terminano fuori dal primo decile, indipendentemente dall'entità della perdita. In questo campione, a parità di pesi, il contributo lordo medio mensile dei titoli in rialzo passa da +3,19% a +3,78% del capitale e quello dei titoli in perdita da −2,08% a −2,82%. Negli USA tutte le aperture richieste sono osservabili.

## Escludendo l'anno migliore

Per ogni paniere si esclude dai due portafogli lo stesso anno, quello con il rendimento cumulato netto U103 più alto. Il rendimento dei mesi rimanenti è composto e annualizzato per i soli giorni inclusi. Le previsioni e gli ordini sono quelli già prodotti in walk-forward. L'esclusione misura la concentrazione dei risultati e conserva la storia che era disponibile al momento del riaddestramento.

| Paniere | Anno escluso | Vincitori U100 → U103 | CAGR netto U100 → U103 |
|---|---:|---:|---:|
| Europa | 2021 | 14,02% → 15,87% | 2,33% → 3,75% |
| USA | 2026 | 13,54% → 22,92% | 10,17% → 4,27% |
| Trade Republic | 2020 | 18,48% → 18,44% | 5,42% → 4,87% |

Un secondo controllo elimina l'anno che ha contribuito di più al vantaggio di rendimento U103 rispetto a U100, misurato come crescita relativa logaritmica. In Europa, togliendo il 2023, rimangono +1,34 punti di vincitori e +0,30 punti di CAGR. Negli USA, togliendo il 2022, rimangono +7,32 punti di vincitori e −8,82 punti di CAGR. Su TR l'anno resta il 2020, con −0,05 punti di vincitori e −0,55 punti di CAGR. Il file delle esclusioni riporta tutti e sette i casi per ciascun mercato.

## Verifica 2024–2026

| Paniere | Vincitori U100 → U103 | CAGR netto U100 → U103 |
|---|---:|---:|
| Europa | 17,34% → 17,13% | 9,39% → 7,32% |
| USA | 18,75% → 26,47% | 18,17% → 16,63% |
| Trade Republic | 19,82% → 18,99% | 11,44% → 9,49% |

Il CAGR netto scende in tutti e tre i panieri in questi 34 mesi. Sull'intero periodo solo l'aumento della quota di vincitori USA ha un intervallo descrittivo al 95% interamente positivo, da +3,66 a +14,18 punti. Gli intervalli delle differenze di CAGR comprendono zero per tutti i mercati. Il calcolo usa 10.000 ricampionamenti appaiati per blocchi di tre mesi. Il progetto aveva già utilizzato questi anni.

## Riproduzione e controlli

- Entrambi i modelli richiamano direttamente la ridge e gli ingressi individuali U100. Il segnale storico del ticker, i tre momentum, la volatilità neutralizzata, la regolarizzazione 0,10, il peso mensile dell'addestramento, la soglia iniziale e il comportamento nei mesi con pochi esiti sono identici. Le due regressioni ricevono esattamente le stesse righe. Cambia la variabile obiettivo: rango relativo centrato in U100, appartenenza al primo decile in U103. La ridge fornisce un punteggio usato per ordinare gli ETF. Il test non stima una calibrazione delle probabilità.
- Ogni mese i vincitori sono il 10% degli ETF con rendimento successivo osservabile, arrotondato per eccesso. Se un rendimento è a pari merito sul confine, i posti disponibili si dividono fra i pari. Nessun esito futuro decide l'ammissione all'universo. Gli esiti mancanti sono esclusi dall'addestramento e dal conteggio dei vincitori. Il decile previsto è calcolato su tutti i candidati, con pareggi risolti per ticker.
- Il modello si riaddestra soltanto con intervalli che terminano a un'apertura strettamente precedente a quella di decisione. Usa anche lo storico iniziale precedente al 2020, identico a quello di U100. Nel portafoglio ogni ETF selezionato ha peso-obiettivo 1/N. Si mantiene lo stesso simulatore U100 per posizioni pregresse, liquidità, aperture mancanti e commissioni. Nel 2026 sono valutate le dieci decisioni da gennaio a ottobre. L'anno di attribuzione è quello di inizio dell'intervallo.
- I dati giornalieri U92 sono stati ricostruiti dai quattro archivi originali controllati con SHA-256. Sono stati ricostruiti indipendentemente 76.082 punteggi originali, comprese le origini terminali, e tutte le selezioni prima del confronto. Corrispondono anche le quote di vincitori U100 per ciascuno dei 21 paniere-anni e i 246 rendimenti mensili netti U100 (scarto assoluto massimo inferiore a 5 × 10⁻¹⁴). La replica su barre fisicamente troncate al 30 giugno 2025 riproduce esattamente i punteggi e il numero di mesi di addestramento delle due varianti fino al taglio.

Dalla radice del repository, con le barre U92 nella cartella CACHE e una cartella temporanea WORK, eseguire i seguenti comandi.

```bash
P=research/perseo_20261124/u103
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in EU USA TR
do
  python "$P/riaddestra.py" "$m" "$CACHE" "$WORK" "$P/risultati"
done
python "$P/confronta.py" "$P/risultati"
```

[Sintesi](risultati/sintesi.csv) · [Confronti annuali](risultati/annuali.csv) · [Tutte le esclusioni](risultati/esclusioni.csv) · [Punteggi per ticker e risultati mensili](risultati/)
