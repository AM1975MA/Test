# Perseo U89 · Selezione, pesi e informazioni esterne

**Decisione. Conservare U75 come riferimento.** Il correttivo mensile sui flussi riduce il rendimento negli USA. Il nuovo selettore internazionale, lasciato libero di scegliere entrambi i titoli, perde gran parte del rendimento di Perseo. Il risultato più interessante emerge in una prova esplorativa che mantiene la coppia scelta da Perseo e usa i segnali internazionali soltanto per ripartire il suo capitale. Negli Stati Uniti la crescita aumenta, anche omettendo il mese migliore. Sugli altri mercati il segnale non supera il criterio comune. Il controllo con il momentum a 63 sedute ridimensiona il valore aggiunto dei fattori.

## Stessi due ETF, pesi diversi

Il conto assegna due terzi della quota della coppia all’ETF con previsione più favorevole e un terzo all’altro. Negli altri casi segue U75. Il replay ricalcola stop, rientri, costi e ordini per titolo, con il calendario originario della riserva. I pesi effettivi cambiano con i prezzi fra un intervento e il successivo. Il confronto principale parte dalla prima apertura del 2022 e termina il 13 novembre 2026. Riporto CAGR e drawdown alle aperture. Il momentum semplice applica il segnale U83 allo stesso insieme di coppie coperte dai fattori.

| Paniere | U75 CAGR / MaxDD | Fattori USA CAGR / MaxDD | Momentum a pari copertura CAGR / MaxDD | Momentum su tutte le coppie idonee CAGR / MaxDD |
|---|---:|---:|---:|---:|
| USA | 56,77% / −20,76% | 62,77% / −20,45% | 61,71% / −21,11% | 61,71% / −21,11% |
| Europa | 28,34% / −25,64% | 27,73% / −26,95% | 28,51% / −24,71% | 28,50% / −24,71% |
| Trade Republic | 41,40% / −19,06% | 41,47% / −18,72% | 45,54% / −18,82% | 46,18% / −18,92% |

Negli USA il confronto nativo con U75 produce +6,00 punti di CAGR e un miglioramento del drawdown di 0,31 punti. Il metodo usa quattro fattori statistici ricavati dalle esposizioni USA e una regressione addestrata solo su rendimenti già maturati. Il semplice momentum fornisce già +4,94 punti di CAGR sulle stesse coppie. Disattivando soltanto la ponderazione del 1º agosto 2025, la rotazione più favorevole, e ricalcolando le scelte successive, il CAGR USA è 60,60% contro 56,77% di U75.

La differenza media mensile ha un intervallo al 95% di USA [−0,07 a +0,82], Europa [−0,19 a +0,09], Trade Republic [−0,34 a +0,21] punti percentuali, stimato sui 58 cicli completi. Sono confronti esplorativi eseguiti dopo il primo replay. I tre intervalli comprendono zero. In Europa e TR i dati non giustificano una sostituzione comune.

La regola semplice, applicata a tutte le coppie idonee di U75, porta il CAGR USA da 56,77% a 61,71% e quello TR da 41,40% a 46,18%. In Europa il passaggio da 28,34% a 28,50% è marginale; con una seduta di ritardo il differenziale cambia segno. Per gli USA il drawdown peggiora di 0,35 punti con il momentum semplice. In TR migliora di 0,14 punti. L’idea di pesare per momentum era già in U83. Qui ne verifichiamo il trasferimento alle coppie e agli ordini nativi di U75. Nessuna versione supera la soglia richiesta in tutti e tre i panieri.

### Confronto sul periodo integrale

I tre modelli di ponderazione partono a gennaio 2022. Dal 2 gennaio 2020 fino a quel momento i conti seguono U75.

| Paniere | CAGR U75 | CAGR fattori | CAGR momentum a pari copertura | CAGR momentum su tutte le coppie idonee |
|---|---:|---:|---:|---:|
| USA | 44,95% | 48,86% | 48,17% | 48,17% |
| Europa | 25,32% | 24,90% | 25,43% | 25,43% |
| Trade Republic | 28,63% | 28,67% | 31,28% | 31,69% |

### Differenza di CAGR fattori meno U75 dal 2022, in punti

| Paniere | 15 pb | 30 pb | 15 pb, ritardo 1 | 30 pb, ritardo 1 |
|---|---:|---:|---:|---:|
| USA | 6,00 | 5,32 | 7,08 | 6,38 |
| Europa | −0,61 | −0,66 | −1,09 | −1,13 |
| Trade Republic | 0,07 | −0,15 | 0,78 | 0,51 |

## Flussi ETF

Dal 2 gennaio 2020 al 13 novembre 2026 il correttivo al 5% applicato alla seconda posizione cambia 11 rotazioni USA. Il CAGR scende da 44,95% a 43,71%, il MaxDD da −22,35% a −22,56%. A 30 punti base il differenziale resta negativo, anche ritardando l’ordine di una seduta. Nelle esposizioni coperte la correlazione media di rango a tre mesi sale solo da 0,0764 a 0,0774. I dati degli emittenti sono archivi retrospettivi, con un mese intero di margine sulla pubblicazione. [Conti](risultati/SINTESI_FLUSSI.csv) · [Decisioni](risultati/DECISIONI_FLUSSI.csv)

Per la scelta di novembre il correttivo avrebbe acquistato EIDO al posto di ICLN. La parte successiva al vecchio archivio, dall’apertura del 13 novembre a quella del 1º dicembre, restituisce +3,49% per EIDO e −4,40% per ICLN. Si tratta del rendimento di prezzo della singola gamba, prima dei costi e degli stop. È un solo episodio, già concluso quando abbiamo fissato il coefficiente il 3 dicembre. Le osservazioni veramente prospettiche iniziano dopo questa data. [Aperture rilevate](risultati/ULTIMO_CICLO_USA.csv)

## Selezione costruita da zero

Rapach, Strauss e Zhou documentano anticipazione dei rendimenti esteri da parte del mercato statunitense. Pitkäjärvi, Suominen e Vaittinen documentano relazioni fra rendimenti obbligazionari e azionari in venti paesi. Perseo ha messo alla prova una propria traduzione di questa idea. I quattro fattori USA, costruiti senza ticker imposti, provano a prevedere le quattro settimane successive di ciascun ETF locale. Il modello sceglie i due candidati di cluster distinti col punteggio maggiore e può tenere ogni metà in liquidità. Le due regole di controllo conservano la graduatoria locale con o senza la stessa opzione di liquidità. [Studio sulla trasmissione internazionale](https://doi.org/10.1111/jofi.12041) · [Studio su obbligazioni e azioni](https://research.aalto.fi/en/publications/cross-asset-signals-and-time-series-momentum/)

| Paniere | U75 | Graduatoria locale senza stop | Selettore internazionale con cassa | Stesso selettore che stima il rendimento percentuale |
|---|---:|---:|---:|---:|
| USA | 56,77% | 52,33% | 0,12% | −0,20% |
| Europa | 28,34% | 18,19% | −0,60% | 4,80% |
| Trade Republic | 41,40% | 16,22% | −3,32% | 3,62% |

Nei tre panieri le prime due previsioni del selettore principale erano sempre positive. La facoltà di andare in liquidità non è mai scattata nella sua coppia. Negli USA 92 delle 118 mezze posizioni mensili sono andate a BIL e SHV. Favorire il rendimento rispetto alla volatilità ha premiato i Treasury bill. In una diagnosi successiva abbiamo rimosso la normalizzazione e stimato direttamente il rendimento percentuale. Anche questo controllo è rimasto lontano da U75.

## Informazione esterna ai prezzi

Abbiamo aggiunto la variazione a quattro settimane e quella anno su anno delle scorte commerciali USA di greggio. Ogni decisione vede solo l’ultimo bollettino EIA già diffuso. Il controllo usa esattamente gli stessi ETF e le stesse settimane di stima. Il lavoro di Gorton, Hayashi e Rouwenhorst motiva la prova sulle scorte; i risultati originali riguardano i futures su materie prime. [Studio sulle scorte](https://www.nber.org/papers/w13249) · [Bollettini EIA](https://www.eia.gov/petroleum/supply/weekly/archive/)

| Paniere | CAGR soli prezzi | CAGR prezzi più scorte | CAGR U75 nello stesso periodo |
|---|---:|---:|---:|
| USA | 0,84% | 4,36% | 53,04% |
| Europa | 6,89% | 12,07% | 38,26% |
| Trade Republic | 1,33% | 1,66% | 56,12% |

Periodo gennaio 2023–13 novembre 2026. Gli incrementi vanno interpretati rispetto a un selettore debole. Il calendario delle scorte non consente di attribuire automaticamente il differenziale a una previsione stabile su tutti gli ETF.

## Dove si concentra il margine teorico

Nei cicli mensili completi con due prezzi osservati, dalla stessa coppia equiponderata confrontiamo due esercizi con informazione futura: concentrare tutto sul migliore tra i due ETF oppure mettere la coppia in liquidità solo nei mesi negativi. I valori sono incrementi medi lordi per ciclo, non sommabili o realizzabili come tali.

| Paniere | Cicli dal 2020 | Scegliere sempre il migliore | Evitare tutti i mesi negativi della coppia |
|---|---:|---:|---:|
| Europa | 48 | 2,03 punti | 1,25 punti |
| Trade Republic | 63 | 4,28 punti | 2,72 punti |
| USA | 75 | 4,41 punti | 1,88 punti |

Tutti i risultati di portafoglio sono storici e al netto dei costi simulati, prima della fiscalità. Valuta USD per gli USA ed EUR per gli altri conti. Copertura dei cataloghi e revisioni dei dati storici limitano la validità prospettica. La diagnosi della coppia è stata aggiunta dopo aver già osservato i risultati del primo modello. Il controllo nativo USA, Europa e TR conserva la riserva di U75 e ricalcola le operazioni del nucleo; è il riferimento per la tabella iniziale. Il controllo intermedio a calendario completamente fisso è archiviato in PESI_ESEGUITI.csv.

[Protocollo iniziale](PROTOCOLLO.md) · [Protocollo scorte](PROTOCOLLO_SCORTE.md) · [Diagnosi dell’obiettivo](PROTOCOLLO_OBIETTIVO.md) · [Istruzioni e verifiche](RIPRODUZIONE.md) · [Risultati dettagliati](risultati/)
