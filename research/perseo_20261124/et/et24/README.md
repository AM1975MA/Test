# Perseo ET24 · Fase e ottanti sul singolo ETF

**14 dicembre 2026. Nessun vantaggio predittivo robusto a 21 sedute.** Il modello completo peggiora la previsione del segno e del rendimento nei tre panieri. Su 1.134 serie con almeno 36 mesi, 271 migliorano nel Brier, 240 nell'errore sul rendimento e 174 in entrambi. Nessuna supera la correzione congiunta. È un risultato sulle trasformazioni e sui modelli provati, senza conclusioni su ogni possibile descrizione della fase. UNICA, Q2, Q3, E14, D e V01 restano invariati.

[Indice delle 2.083 serie](risultati/indice21.csv) · [Bande per mercato](risultati/bande.csv) · [Risultati completi per serie](risultati/strumenti21.csv.gz) · [Controlli e altri orizzonti](risultati/sintesi.csv) · [Transizioni](risultati/transizioni.csv) · [phase1](../../../../docs/perseo/phase1.md)

## Perimetro e controllo

La linea precedente si chiama **phase1** e si ferma a ET23D. La verifica 7→8 rispetto al compagno riguardava i due titolari. Altri studi riguardavano la rosa dei dieci e i gruppi esterni. Qui l'unica chiave è mercato per strumento, senza dipendenze dai piani, dalla rosa o dalla posizione di UNICA. Ogni modello primario apprende solo dalla storia di quel titolo. Il controllo comune usa la storia aggregata del rispettivo mercato.

| Mercato | Archivio | Indicatori disponibili almeno una volta | Esiti a 21 con modello comune, serie | Esiti a 21 individuali, serie | Almeno 36 mesi | Previsioni individuali emesse / valutate |
|---|---:|---:|---:|---:|---:|---:|
| USA | 76 | 76 | 76 | 76 | 76 | 92.112 / 90.592 |
| Europa | 159 | 157 | 157 | 155 | 135 | 165.818 / 160.094 |
| Trade Republic | 1.848 | 1.720 | 1.710 | 1.428 | 923 | 1.211.667 / 1.152.836 |

Le 424 serie senza esito individuale restano nell'indice. Di queste, 130 non hanno indicatori completi e 294 non hanno un confronto individuale valutabile dopo i requisiti temporali. Altre 525 serie hanno da 1 a 35 mesi utili. I 1.403.522 esiti osservati sono sovrapposti, spesso su esposizioni simili. Il campione di analisi copre 58 mesi, gennaio 2022–ottobre 2026. La disponibilità iniziale delle serie, la sopravvivenza e le rettifiche storiche D2 non sono certificate. È una prova retrospettiva. Ultima apertura il 2 novembre 2026. Nessun ordine, costo o conto simulato.

Per ogni origine usiamo solo le barre osservate fino alla vigilia, incluse quella della vigilia e almeno 105 delle ultime 126 sedute di mercato, con volumi e prezzi positivi. Indicatori sul tempo delle barre valide, nessun riempimento. Si richiedono assi utilizzabili e dieci stati consecutivi calcolabili per la misura della permanenza. Escluse le volatilità al limite numerico. I rendimenti realizzati sono semplici lordi tra aperture di mercato, nelle unità dell'archivio. A 1, 5, 10 e 21 sedute il termine segue il calendario locale senza comprimere i buchi. M usa la previsione a 21 tra le prime aperture di mesi successivi. La verifica principale considera l'esito di rialzo strettamente positivo e il rendimento con segno.

La ridge si aggiorna ogni trimestre con esiti terminati prima dell'inizio del trimestre e almeno 252 origini mature, anche sovrapposte. Intercetta libera, penalità 1 sul rischio medio, variabili continue standardizzate sul passato con minimo numerico per la deviazione pari a 0,000001. Le indicatrici sono centrate senza riscalatura. Probabilità limitate tra 1% e 99%. Si misurano probabilità, rendimento e valore assoluto, quest'ultimo come diagnosi.

| Codice | Dati impiegati |
|---|---|
| H, Z | Media storica per bersaglio, oppure rendimento zero e probabilità 50%. |
| B | Rendimenti log a 1, 3, 5, 10, 21, 63 barre divisi per volatilità a 63 e radice della durata, log volatilità, distanza log dal massimo a 63, V R A normalizzati ET18 attuali e tre barre prima. |
| O | B più le otto indicatrici di stato. V è la pendenza delle 21 log chiusure, R lo squilibrio dei quadrati degli scarti rispetto alla pendenza precedente, A la variazione della pendenza in cinque barre divisa per cinque. |
| T | O più 64 indicatrici di coppia di stati distanti tre barre, numero di cambi e permanenza corrente su dieci barre. Le etichette numeriche degli ottanti non sono distanze. |
| P | B più fase relativa R/V con periodo 21 su 63 letture, qualità, ultimo passo, media circolare, stabilità, persistenza, irregolarità e rotazione cumulata su sette passi di tre barre. Qui R è il residuo quadratico con segno depurato dalla proiezione sui segni di ET20–21 e V è la tendenza esponenziale. D della coppia resta fuori. |
| C | T più gli undici campi di fase di P. |

## Risultato delle previsioni

Una riduzione positiva dell'errore è favorevole. Brier è la media del quadrato dell'errore sulla probabilità di rialzo. MSE indica la stessa misura sul rendimento realizzato. Una variazione percentuale di errore non è un rendimento. Prima si mediano le perdite delle origini per strumento e mese. Poi ciascuna serie del mese ha un voto e infine ciascun mese ha un voto. I mesi del singolo ETF hanno tutti lo stesso peso.

| Errore ridotto a 21 sedute | USA | Europa | TR |
|---|---:|---:|---:|
| Stato O contro B, Brier | −0,001% | +0,014% | −0,013% |
| Moto T contro O, Brier | −0,045% | −0,177% | −0,312% |
| Fase P contro B, Brier | −0,412% | −0,644% | −1,703% |
| Fase dopo il moto C contro T, Brier | −0,425% | −0,600% | −1,637% |
| Insieme C contro B, Brier | −0,472% | −0,764% | −1,968% |
| Insieme C contro B, MSE | −0,637% | −2,112% | −4,832% |
| Insieme C contro B, Brier a M | −0,248% | −0,368% | −1,372% |
| Insieme C contro B, MSE a M | −0,902% | −2,473% | −4,311% |

Su 30 confronti primari di mercato nessun limite inferiore simultaneo è positivo e 11 bande indicano un peggioramento. Per C contro B, guadagno di Brier in millesimi con banda simultanea al 95% di −1,14 [−3,23 / +0,94] USA, −1,91 [−4,22 / +0,39] Europa e −4,99 [−8,03 / −1,95] TR. L'MSE sul rendimento peggiora significativamente in Europa e TR. I risultati restano sfavorevoli nei due periodi, con 105 sedute consecutive e anche a 1, 5 e 10. Con coefficienti comuni al paniere, le perdite relative sul Brier a 21 si riducono a 0,029%, 0,065% e 0,129%, su una copertura più ampia. Con i soli stati aggiunti e stima comune si osservano piccoli miglioramenti di Brier fra 0,002% e 0,019%, con MSE sul rendimento peggiore ovunque.

[Per singola linea](risultati/strumenti21.csv.gz), su 1.134 confrontabili il modello C migliora nel Brier in 28/76, 46/135 e 197/923. La fase P da sola migliora in 28, 50 e 215. Il moto T rispetto a O migliora in 28, 32 e 200. Dei 1.054 strumenti con almeno 12 mesi in ciascun periodo oltre ai 36 totali, soltanto 101 migliorano con C in entrambi i periodi. Nessuno degli 11.340 confronti individuali ha limite inferiore simultaneo positivo. Esempio a posteriori, MTUM migliora di 8,98 millesimi nel Brier ma la banda va da −27,99 a +45,94. Il vantaggio passa da 16,62 a 3,58 millesimi dal primo al secondo periodo. EM1015.MI migliora contro B ma perde contro la media storica.

## Anticipazione e 7→8

La prima cifra della transizione è lo stato tre barre osservate prima e la seconda è quello alla chiusura più recente. Nessun vincolo sull'ordine intermedio. I segni di V,R,A per gli stati 1–8 sono +++, ++−, +−+, +−−, −−−, −−+, −+−, −++. Esistono 64 celle teoriche. Negli USA non compare 6→2. Il calcolo per singolo ETF contiene 66.509 celle osservate a 21 sedute. Le celle vuote sono assenze di dati.

| 7→8 a 21 | Casi | Tre barre precedenti positive | Rendimento medio passato | Rialzi futuri | Rendimento medio futuro | Δ futuro contro 8→8 per data | Δ futuro contro 8→8 entro ETF |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 2.748 | 61,0% | +0,48% | 56,9% | +1,12% | −0,64 pp | +0,04 pp |
| Europa | 5.120 | 59,4% | +0,39% | 61,5% | +1,26% | +0,11 pp | −0,04 pp |
| TR | 35.283 | 60,5% | +0,39% | 58,2% | +0,92% | −0,15 pp | −0,07 pp |

Le medie precedenti e future pesano ogni episodio allo stesso modo. Il confronto per data dà uguale peso alle 498, 444 e 1.000 date con entrambi i gruppi. Il confronto entro ETF sottrae le medie delle due sequenze nello stesso strumento e poi media su 75, 153 e 1.331 strumenti. Dopo il 7→8 il rendimento medio futuro contro 7→7 nello stesso ETF è inferiore di 1,38, 0,40 e 0,28 punti. La ripresa era spesso cominciata. I numeri grezzi futuri positivi non sono sufficienti a dimostrare un anticipo aggiuntivo. [Controlli](risultati/controlli78.csv) · [Episodi](risultati/episodi78.csv.gz) · [Per strumento e transizione](risultati/transizioni_etf.csv.gz).

## ET24B · Quanto incide la dimensione della correzione?

Con b previsione di base, d modifica e y esito, l'errore risparmiato è 2d(y−b) − d². Il primo termine misura se la correzione si orienta verso l'errore residuo, dando più peso alle variazioni grandi. Il secondo misura l'effetto della sua ampiezza. Su C contro B per la direzione, il primo termine vale +0,33, +1,59 e +2,10 millesimi, ma il secondo ne sottrae 1,47, 3,50 e 7,09. Le bande del primo comprendono zero. Se cambia la previsione secca, C indovina circa il 49% delle volte nei tre panieri con la ponderazione della ricerca. Le quote grezze sono 2.605/5.389, 8.824/17.712 e 75.253/156.392.

A 21 la fase nel modello comune migliora l'errore sul **modulo** del rendimento di 0,024%, 0,339% e 0,166%. L'effetto USA cambia segno eliminando il mese migliore. I tre intervalli includono zero. Nessuno dei 39 controlli di mercato o 6.804 individuali di ET24B ha un limite inferiore positivo. Prova aggiunta dopo la prima lettura. Nessuna selezione di un nuovo coefficiente. [Mercati](risultati/B_mercati.csv) · [Singole serie](risultati/B_serie.csv.gz) · [Cambi di previsione](risultati/B_cambi.csv).

## Inferenza, controlli e riproduzione

- [Protocollo ET24](https://github.com/AM1975MA/Test/blob/5d63e18d6bfb06cd3313619b4c258aa43b66d69e/docs/perseo/esperimenti/ET24_20261214_v1.md) e [controllo ET24B](https://github.com/AM1975MA/Test/blob/37c49631502c5deea121f673b419c4c2fff98547/docs/perseo/esperimenti/ET24B_20261214_v1.md). Previsioni storiche simulate senza esiti futuri nel fit. Nessun dato prospettico e nessun revisore esterno.
- Massimo assoluto standardizzato su 12.000 bootstrap circolari comuni di blocchi di sei mesi, con sensibilità a tre e dodici per le 30 differenze primarie di mercato. Seme 20261214. Per le singole linee si ricampionano differenze centrate, pesate sulla disponibilità fissa del campione, con almeno 36 mesi. Inferenza condizionata ai modelli e ai mesi presenti. Il numero elevato di confronti e poche decine di mesi limitano la capacità di rilevare effetti deboli.
- Due ricostruzioni identiche di 18 archivi intermedi e 27 risultati. Verifiche su 320 prefissi e altri 60 nei trimestri di test. Ricalcolati gli esiti e la scadenza dei fit. Una seconda soluzione matriciale ha riprodotto 4.320 valori individuali con errore inferiore a 0,00000003, coerente con float32. [Verifiche](risultati/verifiche.csv) · [Prefissi](risultati/prefissi.csv).
- [Previsioni mensili](risultati/previsioni) divise per semestre, con controllo di identità delle righe rispetto al file unico rigenerato. I prefissi s e c denotano stima singola e comune. Seguono il modello e il bersaglio p, r o abs. [Dettaglio](risultati/dettaglio.csv.gz) include gli altri orizzonti e la prova comune. Dichiarazioni di disponibilità e prezzi non sono certificati. Originali e matrici giornaliere estese restano nei pacchetti privati.
- Per la replica, usare Linux, g++ 14.2, Python 3.12.16 e [queste versioni](requirements.txt). Conservare la cartella sorella et21/codice del repository. Occorrono i tre input del pacchetto privato Perseo_ET20_Ricerca.zip nella struttura radice/et20/dati. Usare una copia di lavoro, impostare RADICE alla directory che contiene et20 e DEST a una directory nuova. Dalla cartella et24 eseguire i comandi seguenti.

~~~sh
sh replica.sh "$RADICE" "$DEST"
sha256sum --quiet -c CALCOLI.sha256
MANIFESTO=$(realpath PRIVATI.sha256)
(cd "$DEST" && sha256sum --quiet -c "$MANIFESTO")
STEPS="rapporto archivio" sh replica.sh "$RADICE" "$DEST"
node codice/controllo.js "$(dirname "$DEST")/Perseo_ET24_Atlante.html"
~~~

Il rapporto e i due ZIP privati vengono creati nella cartella che contiene DEST. [Impronte delle consegne](CONSEGNE.sha256). Il controllo JS usa un DOM simulato, senza validazione grafica su telefono. I rapporti HTML e i titoli riportano i riepiloghi di questa versione storica e non vanno riutilizzati su una diversa finestra senza aggiornare le didascalie.
