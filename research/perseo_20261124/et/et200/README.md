# ET200 · Il punteggio storico aiuta a decidere?

22 dicembre 2026 · Chat ETF «Verifica a che punto è arrivato l'ultimo test». [Piano depositato prima degli esiti](https://github.com/AM1975MA/Test/blob/08b21fece1e465aea1c6e7d1fadc51b8e453d544/research/perseo_20261124/et/et200/PIANO.md) · [Revisione](REVISIONE.md) · [Conti](out/metriche.csv) · [Confronti](out/confronti.csv)

**Tenere A, solo monitoraggio.** Sul catalogo TR nessuno dei 12 confronti porta un guadagno. Lo spareggio B e la penalità C lasciano intatte le decisioni. Ridurre i pesi con D oppure attendere una conferma con E abbassa sia il rendimento sia i due indici corretti per il rischio. La strategia con il CAGR più elevato in questo periodo è X. La scelta operativa resta aperta.

| Modello | CAGR A, B, C | CAGR D | CAGR E | Calo A / D / E | Sharpe A / D / E | Sortino A / D / E |
|---|---:|---:|---:|---:|---:|---:|
| UNICA | 64,52% | 64,02% | 53,25% | 20,17 / 20,03 / 20,16% | 1,848 / 1,836 / 1,611 | 5,646 / 5,601 / 4,696 |
| UO | 68,00% | 67,58% | 56,55% | 20,17 / 20,03 / 20,16% | 1,861 / 1,851 / 1,632 | 5,940 / 5,894 / 4,980 |
| X | 72,99% | 69,77% | 57,46% | 19,26 / 19,96 / 19,62% | 1,954 / 1,896 / 1,673 | 6,122 / 5,814 / 4,833 |

Il CAGR è il rendimento annuo composto dopo i costi simulati e prima delle imposte. Il calo è la massima perdita dal picco alle aperture, espressa come grandezza positiva. Sharpe e Sortino annualizzati usano rendimenti mensili e soglia zero, con tutti i mesi nel denominatore della semideviazione. Il periodo va dal 2 gennaio 2024 al 2 novembre 2026. Si tratta di 34 mesi già studiati.

## Dalla graduatoria alle decisioni

### 1. Che cosa misura A?

Si osserva quanto la posizione di ciascuna famiglia nella graduatoria ORIG si sia accordata con i rendimenti successivi a 20 sedute. Il punteggio ET199 usa solo esiti conclusi prima della decisione, con emivita di 12 mesi, attenuazione iniziale e almeno 12 esiti. Si calcola il percentile fra le famiglie mature. Chi ha poca storia resta neutrale. A registra il punteggio e replica esattamente il conto L di ET198, inclusi gli eseguiti.

### 2. B e C migliorano la graduatoria e le coppie?

B scambia vicini a favore di chi ha maggiore affidabilità storica. La fonte offre posizioni ordinali e la vicinanza è quindi di un posto. C aggiunge fino a cinque posizioni di penalità sotto la mediana. Sul catalogo TR cambia la composizione dei primi dieci in 9 mesi con B e 12 con C. Il vantaggio medio dei primi dieci sulla mediana a 20 sedute passa da 1,91 punti a 1,79 e 2,02. Per C la differenza di +0,106 punti ha un intervallo al 95% da −0,108 a +0,350. Il rapporto fra correlazione media dei ranghi e sua deviazione scende da 0,34537 a 0,34525 e 0,34507. [Analisi del segnale](SEGNALE.md).

**Perché zero cambi su 43 piani?** I titolari U109 e le proposte interne F7 restano congelati. ORIG interviene per completare coppie e verificare la presenza fra i primi dieci. Sul catalogo le modifiche a monte non raggiungono il portafoglio. Sui 3.870 piani dei panieri ridotti, B e C cambiano rispettivamente 572 e 672 coppie per UNICA e UO, 542 e 629 per X. Il test copre questo uso della graduatoria. Una nuova costruzione dei titolari sarebbe una prova diversa. [Coppie per area](out/coppie.csv).

### 3. Quanto protegge ridurre il peso?

D riduce fino al 25% il peso iniziale sotto la mediana di affidabilità e lascia il residuo in liquidità. Cambia i pesi in 365 sedute su 719. Per UO la cassa media effettiva sale dal 17,86% al 19,98% e il calo massimo migliora di 0,14 punti a fronte di 0,42 punti di CAGR persi. Per X il calo peggiora di 0,70 punti e il CAGR perde 3,22 punti. [Cassa, volumi e capitale finale](out/volume.csv).

### 4. Quanto costa attendere?

E richiede un rendimento positivo nelle 21 sedute concluse prima di un nuovo obiettivo nel quinto meno prevedibile. Si rivaluta al piano o al riesame settimanale. Anche l’uscita dalla fascia al nuovo piano sblocca il titolo. Le posizioni già attive restano soggette alle regole ordinarie. Dei 14 nuovi obiettivi interessati per modello, 4 passano subito, 6 in seguito e 4 restano senza ingresso durante l’episodio. I pesi cambiano in 142 sedute. [Attese](out/attese.csv).

**Settembre 2024 è il mese decisivo.** Per UO due ingressi previsti il 4 e l’11 settembre slittano al 30 e al 23. Il mese chiude a −4,00% contro +11,30% con A. Anche senza settembre E finisce con il 5,08% di patrimonio relativo in meno su UO. Togliendo a posteriori i tre mesi peggiori di E, lo scarto cumulato resta −1,70% su UNICA, −1,42% su UO e −3,94% su X. È una diagnosi di sensibilità. [Mesi](out/mesi.csv) · [Dipendenza](out/dipendenza.csv).

## Robustezza e limiti

### 5. Che cosa succede nei 90 panieri TR?

Ogni cella indica il numero di panieri con CAGR migliore rispetto ad A sullo stesso modello e lo scarto mediano appaiato in punti percentuali annui. L’ultima colonna conta i panieri che superano tutte le soglie economiche individuali nell’ordine UNICA, UO e X.

| Variante | UNICA | UO | X | Tutte le soglie su 90 |
|---|---:|---:|---:|---:|
| B · Spareggio | 29 · −1,07 | 30 · −1,41 | 27 · −1,35 | 3 / 4 / 2 |
| C · Penalità | 39 · −0,48 | 39 · −1,10 | 39 · −0,71 | 4 / 4 / 3 |
| D · Peso | 20 · −0,56 | 18 · −0,62 | 14 · −1,33 | 0 / 0 / 1 |
| E · Conferma | 4 · −5,35 | 4 · −5,33 | 4 · −9,73 | 0 / 0 / 0 |

Il conto L parte da 10.000 euro liquidi. Quote intere, prezzi nominali, distribuzioni lorde separate, cassa infruttifera, margine temporaneo del 5%. Ogni acquisto è limitato al 5% della mediana dei volumi delle 20 sedute precedenti. Vendite libere. Un euro per eseguito, 15 punti base per lato e 10 aggiuntivi sugli stop. Le altre simulazioni usano 30 punti base per lato, ritardo di una seduta o entrambi con 20 punti aggiuntivi sugli stop.

Nel conto TR senza limite e nei tre conti D2 frazionari di controllo, D ed E perdono sul catalogo in tutti i modelli. D2 conserva il percorso precedente al 2024. Misura la trasferibilità della regola con lo stesso intervallo finale. USA, EU e TR sono separati. Nel CSV la colonna conto distingue L, A senza limite e D2 per area. La colonna variante identifica la regola da A a E.

### 6. Quale variante supera i criteri?

Il piano richiede almeno un punto di CAGR aggiuntivo, al massimo un punto di calo ulteriore in ciascuno scenario, nessuna perdita di CAGR nei tre stress e saldo relativo positivo tolti fino a tre mesi più favorevoli. Occorre anche migliorare in almeno 46 panieri. Nessuna variante passa.

Le [bande simultanee al 95%](out/bande.csv) coprono 24 scarti di CAGR con 4.000 calendari comuni a blocchi circolari di sei mesi. Sei scarti sono identicamente nulli. Gli altri 18 intervalli comprendono zero anche a tre mesi. Con blocchi di dodici mesi cinque sono interamente negativi. I panieri condividono le date e molti ETF. La numerosità delle simulazioni non equivale ad altrettante storie indipendenti.

**Decisione per TR.** Conservare il catalogo completo e UNICA come riferimento. Seguire UO per prima su date nuove e X in parallelo. In ET196 il vantaggio di X su UNICA dipendeva da febbraio 2026. Prima di ogni promozione verificare negoziabilità, dismissioni, differenziale denaro-lettera e quantità disponibili al momento della decisione. Con A, per ogni modello resta un caso in cui gli scambi simulati sullo stesso strumento nella seduta superano l’intero volume Xetra osservato, vendite comprese. Il catalogo e le famiglie sono ricostruiti a posteriori e mancano eseguiti storici TR. Nessun ordine reale.
