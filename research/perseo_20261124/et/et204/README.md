# ET204 · Quanto costa ridurre il rischio di X+C?

22 dicembre 2026 · [Piano antecedente](https://github.com/AM1975MA/Test/blob/b6e8a648400cde3c759ef82656c0b3dd64af5f81/research/perseo_20261124/et/et204/PIANO.md) · [Pesi](RISCHIO.md) · [Revisione dei conti](REVISIONE.md) · [Replica](RIPRISTINO.md)

**Decisione.** Non adottare V o F. Sul conto prudente P, ridurre l’esposizione taglia il calo massimo di circa tre punti ma costa quasi 24 punti di crescita annua. Entrambe perdono contro C su tutti i 90 panieri. X resta il controllo e X+C la variante da osservare. UNICA rimane il riferimento del progetto, fuori da questo confronto. Nessuna promozione o esecuzione reale.

## 1. Controlli e campione

TR, 2 gennaio 2024 – 2 novembre 2026, 34 mesi già osservati. Stesso calendario, costi, dati e segnali di ET203. A è X originale. C sceglie dalla lista dinamica B solo quando X deve sostituire un ETF. A e C replicano esattamente ET203. Le stime usano l’intero universo. Le due modifiche operano sui pesi lordi di C ai piani esistenti, con protezioni invariate.

## 2. Volatilità

V riduce i pesi in proporzione quando la volatilità stimata supera il 20% annuo, usando le ultime 63 sedute fino alla vigilia del piano. Su TR il limite interviene all’apertura di 23 piani su 43 del catalogo. Nessun caso sotto 45 osservazioni valide nelle tre aree. Sul conto P l’esposizione effettiva media scende dal 73,52% di C al 61,28%. [Piani](out/dimensionamento.csv) · [Attività](out/attivita.csv)

## 3. Affidabilità

F corregge prima i pesi relativi con il rango storico ET202B, fattore da 0,8 a 1,2 e normalizzazione. Stesso limite di volatilità. F batte V su 43/90 panieri P e perde 0,06 punti di CAGR sul catalogo. Nessuna conferma di valore aggiunto. [Confronti](out/diretti.csv)

## 4. Conti simulati

P, 10.000 euro a quote intere, acquisti fino all’1% del volume mediano precedente, maggiorazione su vendite grandi. Valori di catalogo con mediana dei 90 panieri separata. Il calo massimo è espresso come perdita positiva. Volatilità giornaliera annualizzata. Sharpe e Sortino ET191 mensili annualizzati a soglia zero.

| Variante | CAGR | Calo max | Volatilità | Sharpe | Sortino | CAGR mediano | Migliori di A |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 57,63% | 17,13% | 20,96% | 1,738 | 5,561 | 43,12% | — |
| C | 64,43% | 17,14% | 22,80% | 1,811 | 5,865 | 50,44% | 76 |
| V | 40,76% | 14,23% | 16,20% | 1,735 | 5,444 | 32,16% | 3 |
| F | 40,70% | 14,32% | 16,36% | 1,717 | 5,371 | 32,39% | 3 |

Su L con limite al 5% i CAGR sono 72,99%, 72,02%, 43,93% e 43,35%. Anche qui V e F perdono su 90/90 contro C. Nei controlli frazionari D2 le due varianti battono C in 0 e 0 panieri TR, 0 e 0 EU, 6 e 10 USA. [Metriche](out/metriche.csv) · [Stress](out/audit_soglie.csv)

## 5. Concentrazione e rischio

Il saldo relativo cumulato di C contro A su P passa da +12,71% a −9,09% togliendo novembre 2025, gennaio e aprile 2026 a decisioni fissate. Togliendo a V e F i loro tre mesi più favorevoli contro A restano −35,42% e −35,48%. V e F perdono anche nei tre stress. Nessuna prova supera tutte le soglie. Tutte le bande simultanee al 95% con blocchi di sei mesi includono zero. Per C contro A sul catalogo P l’intervallo è da −21,30 a +34,90 punti di CAGR. I panieri condividono strumenti e date. [Omissioni](out/mesi_comuni.csv) · [Bande](out/bande.csv)

**Diagnosi successiva.** Nei 23 mesi positivi di C il rendimento mensile medio passa da +8,71% a +5,94% con V. Negli 11 negativi passa da −4,06% a −2,96%. A esposizione giornaliera resa comparabile lo scarto V contro C su P si riduce da −23,68 a −0,81 punti di CAGR. A rischio stimato comparabile resta −4,10 punti su 700 sedute. Riscalature diagnostiche distinte al minimo comune senza leva o costi aggiuntivi. Le attivazioni di shock ponderato scendono da 413 a 55 sui 90 panieri. Non è isolato l’effetto economico del cambiamento. [Fasi](out/fasi.csv) · [Parità](out/panieri_parita.csv) · [Shock](out/audit_shock.csv)

**Lacune.** Xetra è un riferimento per la simulazione. Su P, in 15 panieri con A, lo scambiato simulato per titolo supera almeno una volta il volume giornaliero. C, V e F raggiungono il 75%. Universo retrospettivo, nessuna verifica storica puntuale della negoziabilità o degli eseguiti Trade Republic. [Volumi](out/audit_volumi_panieri.csv)

**Ripresa proposta.** Separare la rilevazione dello shock dal dimensionamento. A parità di pesi V, calcolare la soglia anche sui pesi originari di C. Mantenere fissi calendario e costi. Verificare su date nuove il vantaggio di C e la fattibilità delle uscite. Nessun avvio automatico.
