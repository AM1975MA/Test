# Perseo U96 · Prima ricostruzione verificata sui tre panieri

5 dicembre 2026. La gestione a crescita logaritmica torna a investire in Europa, con esposizione media del 95,32%. Dal 2 gennaio 2020 al 2 novembre 2026 perde 12,67 punti di CAGR rispetto a U94. Negli Stati Uniti mantiene la stessa posizione in SLV dal 12 luglio 2024 alla chiusura del test. Su Trade Republic il capitale perde il 69,22% fra il proprio massimo e il minimo successivo. Questa implementazione resta sperimentale.

## Conti sulle stesse aperture

Capitale iniziale di 10.000 nella valuta del conto, USD per gli Stati Uniti ed EUR per gli altri due mercati. Liquidità a rendimento zero, quantità frazionarie, costo dello 0,15% sul controvalore più 1 per ordine. La NAV è misurata a ogni apertura prima delle transazioni. Il costo di un ordine entra nella NAV successiva. Le posizioni finali sono valutate all'apertura del 2 novembre senza liquidazione forzata.

| Paniere | U96 personale CAGR / MaxDD | Riferimento CAGR / MaxDD | U96 dal 2024 CAGR / MaxDD | Riferimento dal 2024 CAGR / MaxDD |
|---|---:|---:|---:|---:|
| Europa | 1,66% / −32,12% | 14,33% / −25,76% | 7,53% / −13,85% | 16,41% / −15,95% |
| USA | 3,79% / −58,92% | 20,39% / −36,33% | 25,95% / −58,92% | 22,73% / −28,68% |
| Trade Republic | 1,32% / −69,22% | 18,43% / −36,92% | 2,52% / −56,57% | 31,13% / −27,94% |

I riferimenti sono U94 con gestione U93 per EU e le selezioni geografiche U91 con gestione di controllo U93 per USA e TR. I calendari coincidono seduta per seduta. Il sottoperiodo mantiene le posizioni iniziali già in essere e azzera il massimo precedente per il suo drawdown. L'esposizione media completa è 95,32% in EU, 99,83% in USA e 64,68% su TR. Il primo ordine TR arriva nell'agosto 2021 dopo il periodo di formazione. Nel periodo completo il conto personale esegue 145 ordini in EU, 33 in USA e 284 su TR. In Europa le esecuzioni sono concentrate in 36 sedute. In USA le due esecuzioni dal 2024 corrispondono alla vendita BNO e all'acquisto SLV nella stessa seduta. Fra il 29 gennaio e il 30 ottobre 2026 il conto USA scende del 58,92% con la posizione SLV. Il controllo con esecuzione ritardata di una seduta porta il CAGR USA completo a −13,25%.

[Conti, benchmark e stress](risultati/portafogli.csv) · [Pesi al massimo precedente il peggior drawdown](risultati/drawdown_posizioni.csv)

## Quanto si riconoscono le fasi

Le previsioni sono registrate ogni dieci sedute alle origini di valutazione. Per ogni esempio si richiedono le undici aperture osservate dall'ingresso all'esito. L'AUC misura quanto spesso il modello ordina una coppia evento/non-evento nel verso corretto; 0,50 è il riferimento casuale. Il controllo storico per ticker usa solo le frequenze di eventi maturi nelle medesime condizioni, con dodici pseudo-osservazioni dalla distribuzione di paniere. I punteggi sotto sono aggregati su ticker e date. La tabella completa comprende precisione media, Brier e il divario tra quintili entro la medesima data.

| EU, gennaio 2024 – novembre 2026 | Eventi / casi | AUC personale | AUC del solo storico condizionale | AUC senza curvatura, qualità del fit e cuspide | AUC del modello comune completo |
|---|---:|---:|---:|---:|---:|
| Crollo durante una flessione | 217 / 3.590 | 0,680 | 0,685 | 0,675 | 0,620 |
| Rimbalzo dopo un cedimento | 276 / 689 | 0,626 | 0,568 | 0,638 | 0,650 |
| Respiro durante una flessione | 1.704 / 3.590 | 0,551 | 0,597 | 0,548 | 0,507 |

In EU, tra ETF già reduci da un cedimento, il quinto con probabilità di rimbalzo più alta registra 12,58 punti percentuali di rimbalzi in più del quinto più basso. Si possono formare entrambi i gruppi in 24 date con almeno dieci titoli. L'intervallo marginale del 95% da blocchi di sei origini è +0,42 a +23,36 punti. È una differenza nella frequenza dell'evento, distinta dal rendimento. L'errore Brier del modello personale per il rimbalzo europeo è 0,261 contro 0,242 della frequenza condizionale. La discriminazione migliora e la calibrazione complessiva peggiora. Anche togliendo il blocco geometrico la AUC europea resta 0,638, quindi i numeri non attribuiscono il segnale alle sole parabole o cuspidi. Nelle flessioni la frequenza personale è già un confronto competitivo per il rischio di crollo.

Limitando il confronto europeo del 2024–2026 alle flessioni poi sfociate in crollo o respiro, si contano 217 crolli e 1.704 respiri. Il punteggio P(crollo) / [P(crollo) + P(respiro)] ottiene AUC 0,715, contro 0,723 per lo storico condizionale e 0,716 per il modello personale ridotto. La selezione ex post delle due sole classi rende questa una diagnosi di discriminazione. Al momento dell'ordine può verificarsi anche uno degli altri tre esiti. [Confronto diretto nelle tre sedi](risultati/crollo_vs_respiro.csv)

La correlazione media di rango fra rendimento previsto e realizzato a dieci aperture, dal 2024, è 0,040 in EU, 0,032 negli USA e 0,014 su TR. Il rendimento lordo medio del quinto superiore meno quello inferiore è rispettivamente +0,23, +0,21 e +0,01 punti percentuali. Questo confronto pesa ogni data allo stesso modo e prescinde dalle decisioni di portafoglio. [Diagnostica delle fasi](risultati/fasi.csv) · [Ranking dei rendimenti](risultati/ranking.csv)

## Implementazione e verifiche

I quattro [protocolli U96](../PROTOCOLLO.md) precedevano le prove di oggi. Il codice in questa cartella ricostruisce il modello dai documenti salvati. I primi due allocatori della sessione precedente servono come contesto storico. I conti pubblicati qui usano la [funzione di crescita](../CRESCITA.md) e i nuovi fit walk-forward.

- Le feature usano l'ultima chiusura disponibile prima dell'ordine. Comprendono regressioni quadratiche a 21 e 63 sedute, distanza dal massimo, perdita dal picco precedente al minimo, velocità del recupero, rapporto dei range veri, volume con segno, benchmark e pari del cluster escludendo la famiglia del titolo. I cluster e la linea rappresentante sono rinnovati mensilmente usando la storia disponibile, con l'algoritmo U46. Un ticker richiede almeno 24 esempi propri maturi.
- La ridge locale è regolarizzata verso il modello di mercato. Le cinque risposte agli eventi sono stimate con regressione lineare, limitate a valori positivi e rinormalizzate. Il confronto comune applica il fit di mercato alle stesse linee eleggibili. Il controllo geometrico riaddestra il modello personale togliendo i due coefficienti quadratici, i due indici di adattamento e le due variabili di forma del minimo. Una flessione è una perdita dal massimo a 63 sedute di almeno mezza volatilità a dieci sedute. La definizione completa di respiro, soglie e precedenze è nel codice. La testa specializzata sulla conferma di ripartenza durante la compressione descritta in [CONSOLIDAMENTO](../CONSOLIDAMENTO.md) rimane da verificare.
- Il secondo modello osserva portafogli costruiti da previsioni già disponibili all'epoca. I quattro obiettivi sono i logaritmi della crescita a dieci aperture investendo il 25/50/75/100%. Il modello rivaluta portafogli da uno a venti cluster, liquidità e mantenimento. Il peso di un ETF dentro un candidato è inversamente proporzionale alla volatilità. I candidati successivi penalizzano la correlazione con quelli già scelti. La scelta adotta il costo di transizione del protocollo su capitale convenzionale 10.000. L'esecuzione contabilizza il costo sul controvalore effettivo. Il mantenimento viene valutato anche quando la composizione corrente è diversa dai nuovi candidati.
- Un'origine di training si usa dalla prima seduta successiva alla maturazione dell'intero esito. Le stime sono aggiornate ogni mese. Il minimo di 24 origini per il secondo livello si verifica alla data dell'ultimo fit. I prezzi mancanti impediscono l'esecuzione della linea. Le quantità restano in portafoglio, con valorizzazione all'ultimo prezzo disponibile; un nuovo target può sostituire un ordine in attesa. Gli stress applicano 30 punti base per lato oppure una seduta di ritardo, separatamente. Nel test ritardato le decisioni successive riflettono il portafoglio effettivamente detenuto.
- Il ricalcolo interrompendo tutti gli array al 14 giugno 2024 riproduce le NAV, gli ordini fino alla seduta precedente la valutazione terminale, i fit, le decisioni e le previsioni mature del prefisso. Il ricalcolo indipendente di ciascuna NAV da quantità, prezzi e costi differisce di meno di 0,000001 unità monetarie. Gli strumenti sono condizionati ai cataloghi disponibili a posteriori. Una strategia priva di prezzi di liquidazione per strumenti cessati può sottostimare le perdite. La verifica 2024–2026 riutilizza un periodo già studiato. [Controlli](risultati/verifiche.csv)

Per riprodurre le barre, usare i quattro archivi con hash SHA-256 nel costruttore U92. Dalla radice del repository, con le variabili INPUTS, CACHE e WORK impostate su directory locali e Python con NumPy, pandas, SciPy e scikit-learn:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
P=research/perseo_20261124
python "$P/u92/bars.py" "$INPUTS" "$CACHE"
for m in EU USA TR; do
  python "$P/u96/prime_prove/replay.py" "$m" "$CACHE" "$WORK/completo"
  python "$P/u96/prime_prove/replay.py" "$m" "$CACHE" "$WORK/prefisso" --end 2024-06-14
done
python "$P/u96/prime_prove/verifica.py" "$CACHE" "$WORK/completo" "$WORK/prefisso" "$WORK/risultati" EU USA TR
```

Le cartelle di ciascun paniere contengono fit mensili, decisioni giornaliere, ordini, NAV e previsioni campionate. Nel repository le previsioni sono suddivise per anno in file da al massimo 2.500 righe. Nel file delle previsioni, p/c/r identificano modello personale, modello comune e modello senza il blocco geometrico. La colonna 0 di ciascuno contiene il rendimento atteso, le colonne 1–5 contengono crollo, rialzo, rimbalzo, respiro e altro. I prefissi b/d/v contengono le frequenze storiche, rispettivamente incondizionate, durante flessione e dopo cedimento, con classi numerate da 0 a 4.
