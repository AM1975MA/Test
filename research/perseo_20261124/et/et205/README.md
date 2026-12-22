# ET205 · Allarmi e dimensionamento di X+C

22 dicembre 2026 · [Piano antecedente](https://github.com/AM1975MA/Test/blob/27453acd2dadada38f2d29ebc856319479577388/research/perseo_20261124/et/et205/PIANO.md) · [Verifica dei segnali](SHOCK.md) · [Conti](REVISIONE.md) · [Replica](RIPRISTINO.md)

**Decisione.** Non adottare la riduzione di esposizione al 20% neppure con gli allarmi originali. Nel conto prudente TR, solo lo 0,455% del divario di CAGR fra C e V si recupera ripristinando gli allarmi. La protezione ha un effetto locale favorevole sul calo massimo, concentrato in pochi episodi. Conservare X+C in osservazione, X come controllo e UNICA come riferimento di progetto. Nessuna promozione o esecuzione reale.

## 1. Riferimenti

A è X, C è X+C, V applica il limite di volatilità sui pesi lordi di C ai piani ordinari. A, C e V replicano ET204. Tutto l’universo resta disponibile per le stime. C consulta la lista dinamica B solo per sostituire i titolari quando X decide un cambio. Stessi titolari, date, pesi obiettivo e segnali O_7 fra S e V, e fra T e C. Nessuna riottimizzazione.

## 2. Cosa recupera il rilevatore originale?

Conto P, catalogo intero TR. 2 gennaio 2024 – 2 novembre 2026, 34 mesi già osservati. Capitale iniziale 10.000 euro. Calo massimo in valore assoluto, Sharpe e Sortino ET191.

| Variante | Pesi | Allarmi | CAGR | Calo max | Sharpe | Sortino | Finale € |
|---|---|---|---:|---:|---:|---:|---:|
| A | X | X | 57,63% | 17,13% | 1,738 | 5,561 | 36.314,49 |
| C | C | C | 64,43% | 17,14% | 1,811 | 5,865 | 40.931,72 |
| V | V | V | 40,76% | 14,23% | 1,735 | 5,444 | 26.347,13 |
| S | V | C | 40,87% | 14,13% | 1,736 | 5,452 | 26.404,35 |
| T | C | V | 64,42% | 17,21% | 1,810 | 5,864 | 40.920,94 |

Il catalogo P cambia per un solo allarme, l’8 aprile 2025. I 358 allarmi aggiuntivi nei panieri TR si distribuiscono su 12 date. Su P cambiano gli eseguiti in 86 panieri. S migliora il CAGR contro V in 48, lo peggiora in 38 e pareggia in 4. Riduce il calo in 70 e migliora entrambe le misure in 44. Scarto mediano appaiato di CAGR +0,319 punti, calo −0,827 punti. Le mediane dei singoli CAGR, S 31,62% e V 32,16%, non sono lo scarto mediano appaiato. [Segnali](out/check_shock.csv) · [Rischio](out/rischio.csv) · [Metriche](out/metriche.csv)

## 3. Attribuzione

Sul catalogo P il divario V meno C è −23,676 punti annui. A rilevatore C fermo S meno C vale −23,568 punti. A pesi V fermi V meno S vale −0,108 punti. Con pesi pieni C meno T vale +0,015 punti. La differenza fra gli effetti S meno V e C meno T è +0,093 punti. Questi sono effetti dell’intero percorso, inclusi ordini e protezioni successive. Nessun paniere P recupera almeno la metà del divario e S resta sotto C in tutti i 90. [Fattori](out/fattori.csv) · [Recupero](out/recupero.csv)

**Diagnosi successiva.** Il 4, 8 e 10 aprile 2025 si concentrano 207 allarmi aggiuntivi. Ricalcolando le operazioni con il rilevatore originale solo nelle tre date, 71 panieri P migliorano il CAGR rispetto a V e 64 il calo massimo. Ripristinandolo solo fuori dalle tre date, il catalogo resta identico a V, le mediane appaiate di entrambi gli scarti sono zero e migliorano entrambe le misure in 14 panieri. Date selezionate a posteriori. Non è una regola predittiva. [Disegno aggiuntivo](https://github.com/AM1975MA/Test/blob/91131da732e27eb1a04957b1eb568842f85e1417/research/perseo_20261124/et/et205/APRILE.md) · [Risultati](out/aprile.csv)

## 4. Altri conti e attriti

L e P utilizzano quote intere Xetra, distribuzioni lorde separate, acquisti fino al 5% e all’1% del volume mediano precedente, maggiorazione P sulle vendite grandi. 1 euro e 15/30 pb, con e senza ritardo di una seduta, slittamento sugli stop. Su L S guadagna 0,104 punti di CAGR contro V sul catalogo e migliora 50 panieri. Nei controlli frazionari D2 ne migliora 54 TR, zero EU e 19 USA. In EU non cambiano gli allarmi. Negli USA cambiano in 82 panieri e gli eseguiti cambiano in 54. [Confronti](out/diretti.csv) · [Volumi](out/audit_volumi_panieri.csv)

## 5. Robustezza

S recupera meno dell’1% del divario in tutti gli scenari P. Le bande simultanee al 95% a blocchi di sei mesi dello scarto di CAGR S contro V includono zero, da −0,091 a +0,306 punti sul catalogo P e da −0,719 a +1,356 sulla mediana. Confronti correlati. Senza i tre mesi più favorevoli contro A il saldo relativo cumulato di C è −9,09%, quello di S −35,26%. Nessuna variante supera i filtri. [Bande](out/bande_sv.csv) · [Criteri](out/audit_soglie.csv)

Universo retrospettivo. Su P i volumi simulati per titolo superano il volume giornaliero Xetra in 15 panieri con A e arrivano al 75% con C, S, V e T. Nessun eseguito reale TR. Riesaminare su nuove date C contro A con uscite verificabili. Evitare di scegliere le sedute utili in base agli esiti già osservati.
