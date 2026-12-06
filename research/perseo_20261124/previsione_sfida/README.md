# Perseo · Quanto riusciamo a prevedere sui prossimi vincitori?

**6 dicembre 2026.** Nelle 180 decisioni storiche valutabili, la nuova rosa ha intercettato più spesso della rosa MULTISCALA almeno un ETF del miglior decile al piano successivo. Il vantaggio nel prevedere le probabilità supera anche quello di un modello basato sulla sola volatilità in Europa e su Trade Republic. Rimane aperta la scelta del singolo ETF che batterà il titolare. Il riferimento operativo resta U109.

## Tre alternative per piano

Su ogni data U109 abbiamo congelato l’universo delle famiglie ETF idonee prima dell’ordine. Il risultato è misurato fra l’apertura del piano e quella del piano U109 successivo, a un orizzonte variabile. Il miglior decile contiene i primi ⌈N/10⌉ rendimenti fra le N famiglie valutabili. Per confrontare le rose, abbiamo escluso il titolare da entrambe le selezioni e mantenuto identiche date, dimensione della lista e definizione del vincitore.

| Paniere | Piani | Rosa multiscala con un vincitore | Nuova rosa con un vincitore | Aumento | IC simultaneo 95%, punti percentuali |
|---|---:|---:|---:|---:|---:|
| USA | 56 | 17 (30,4%) | 29 (51,8%) | +21,4 punti | +1,8 / +41,1 |
| Europa | 54 | 14 (25,9%) | 28 (51,9%) | +25,9 punti | +2,5 / +49,4 |
| Trade Republic | 70 | 28 (40,0%) | 46 (65,7%) | +25,7 punti | +9,7 / +41,7 |

La copertura della rosa è una diagnostica. Il confronto appaiato con MULTISCALA è stato aggiunto dopo il test sulle probabilità. Gli intervalli coprono le sei letture di questa diagnostica (tre mercati, con o senza titolare eleggibile). Aprendo la selezione anche al titolare, i successi della nuova rosa diventano 29, 27 e 46. La precedente stima TR di 37/90 si riferiva a un calendario più ampio. I 28/70 sopra sono stati ricalcolati sullo stesso campione della nuova previsione.

## Quanto migliora la probabilità assegnata al singolo ETF

Il criterio prespecificato usa il Brier binario, la media di (p−y)². Nel raro caso di pari merito alla frontiera si usa la perdita attesa fra gli esiti binari corrispondenti. Abbiamo dato lo stesso peso a ciascun piano dopo la media sui suoi ETF. Il riferimento uniforme assegna a tutti k/N, quello di volatilità impara la frequenza osservata per mercato e fascia di volatilità. La riduzione relativa è 1−Brier nuovo/Brier di riferimento. Le differenze negli intervalli seguenti sono invece espresse nella scala assoluta del Brier.

| Paniere | Uniforme | Solo volatilità | Nuovo (DIREZIONE) | Riduzione vs uniforme | Riduzione vs volatilità | IC 95% della differenza vs volatilità |
|---|---:|---:|---:|---:|---:|---:|
| USA | 0,09756 | 0,09340 | 0,09170 | 6,01% | 1,82% | −0,00365 / +0,00025 |
| Europa | 0,09396 | 0,09026 | 0,08639 | 8,07% | 4,29% | −0,00559 / −0,00216 |
| Trade Republic | 0,09056 | 0,08713 | 0,08400 | 7,24% | 3,59% | −0,00509 / −0,00117 |

La riduzione supera la soglia prespecificata del 2% contro l’uniforme nei tre panieri, con intervalli favorevoli. Dal 2024 le riduzioni rispetto all’uniforme sono 6,74%, 9,02% e 7,81%. Escludendo il 2025 rimangono 5,29%, 7,23% e 6,46%. Il vantaggio dei sottoperiodi è una stima puntuale. Il confronto americano contro la sola volatilità resta incerto.

Abbiamo stimato la volatilità dei rendimenti relativi al benchmark regionale e le correlazioni fra ETF usando le precedenti 126 sedute. A ogni data, 2.048 simulazioni gaussiane e le loro opposte stimano la frequenza con cui ciascuno arriva fra i primi k. Questa simulazione a media zero è un'approssimazione della graduatoria, non una descrizione completa delle code dei rendimenti. Il modello simmetrico DISPERSIONE ottiene già riduzioni del Brier di 6,17%, 7,65% e 7,02% contro l’uniforme. DIREZIONE usa anche la probabilità condizionale di arrivare nella coda superiore, data l’appartenenza a una delle due code.

Fra gli estremi osservati, il Brier sulla direzione vale 0,25002 USA, 0,24747 Europa e 0,24824 TR contro 0,25 per la previsione 50/50. Tutti e tre gli intervalli includono zero per la differenza. Ordinando l’intero paniere per probabilità di decile superiore, il nome al primo posto finisce effettivamente nel miglior/peggior decile **14/27 volte su 56** negli USA, **17/11 su 54** in Europa e **29/29 su 70** su TR. L’alta probabilità di un forte scostamento spiega gran parte del potere predittivo osservato.

## La sostituzione del titolare

Il quesito primario era prevedere se ciascuno dei tre sfidanti batterà l’ETF già nella gamba leggera U109. Nei 180 piani, tutti e tre vincono o tutti e tre perdono in 36/56 casi negli USA, 42/54 in Europa e 51/70 su TR. Per il piano, il Brier si scompone esattamente nella somma dell’errore quadratico sulla probabilità media dei tre e dell’errore quadratico medio sui loro scarti dalla media. Questo ha motivato una prova separata su probabilità comune e graduatoria interna.

La prima prova ha usato rendimenti su finestre disgiunte, semivolatilità negativa, componente intraday e overnight, graduatorie settoriali e native. Poi abbiamo provato centratura, frequenze storiche e periodi analoghi. In ultima istanza abbiamo aggiunto le esposizioni stimate su 52 settimane ad azioni USA, Treasury intermedi, oro e materie prime, insieme ai rispettivi trend. La regressione usa settimane terminate prima della decisione europea o americana. Tutti i coefficienti predittivi sono stimati solo su esiti già maturati prima del mese della decisione.

| Paniere | Brier storico per rango | Brier su intero pannello | Brier con quattro fattori | CAGR netto U109 | CAGR netto regola con fattori |
|---|---:|---:|---:|---:|---:|
| USA | 0,25354 | 0,25374 | 0,25193 | 44,53% | 41,03% |
| Europa | 0,25366 | 0,24988 | 0,25164 | 19,85% | 19,85% |
| Trade Republic | 0,25218 | 0,25845 | 0,25862 | 25,57% | 25,57% |

Nei 36 confronti sul Brier candidato/titolare nessun modello ha un intervallo simultaneo interamente favorevole rispetto al rispettivo riferimento. Per il segno degli estremi i quattro fattori peggiorano il Brier rispetto a DIREZIONE di 0,00072, 0,00148 e 0,00066; l’incertezza include zero. Con la soglia economica congelata, il CAGR USA cala di 3,50 punti. La comparazione economica sopra usa la regola di sostituzione candidato/titolare. La rosa del decile è valutata come lista previsionale e non ha un CAGR attribuito. I tre panieri conservano i pesi, le regole di riserva, gli stop e la contabilizzazione di U109.

## Controlli e limiti

- Previsioni valutate dal gennaio 2022, dopo almeno 24 mesi storici di formazione. Le ultime aperture di chiusura degli esiti sono il 2 ottobre 2026 per USA e TR e il 2 novembre per Europa. Conto nativo dal 2 gennaio 2020 all’apertura del 2 novembre 2026, 82 intervalli, capitale iniziale 10.000, 15 punti base per lato più 1 per ordine, prima delle imposte. Controlli a 30 punti base e con un’apertura di ritardo.
- Nei piani con esito di decile valutabile, prezzi finali disponibili per 3.732/3.732 osservazioni ETF-piano USA, 5.163/5.164 europee e 51.447/52.049 TR. Per assegnare i decili serviva copertura di almeno il 90% alla singola data. Restano aperti tre piani finali e due date TR con copertura insufficiente. Lo stesso ETF in date diverse contribuisce più volte.
- Ogni fit è congelato all’inizio del mese. Abbiamo ricostruito caratteristiche, previsioni, ordini e NAV eseguibili anche troncando le fonti al 14 giugno 2024. Nel caso U109, riconciliati 618 ordini USA, 446 EU e 623 TR. Lo scarto patrimoniale massimo assoluto rispetto all’archivio è sotto 0,000000051 unità.
- 12.000 bootstrap temporali con blocchi circolari di sei mesi, estratti sincronicamente per i mercati. Intervalli al 95% corretti per il massimo scarto standardizzato nella rispettiva famiglia di confronti. Gli intervalli riflettono questo schema, non tutte le strategie investigate nella storia di Perseo. Europa e TR condividono esposizioni. I protocolli delle estensioni sono successivi all’ispezione delle prove precedenti. L’archivio è stato usato in più cicli di ricerca. Una verifica su dati raccolti successivamente resta da fare.

## Materiali e riproduzione

- [Rapporto PDF](Perseo_capacita_predittiva.pdf) · [Dati e risultati dei conti](risultati.zip) · [Probabilità ETF per ETF](probabilita_decili.zip).
- [Sfide contro il titolare](PROTOCOLLO.md) · [Componente comune](PROTOCOLLO_COMPONENTI.md) · [Decili](PROTOCOLLO_CODE.md) · [Quattro fattori](PROTOCOLLO_FATTORI.md).
- [Fonti dei prezzi e impronte degli archivi](../econofisica/FONTI.sha256) · [Preparazione dei dati e convenzioni di esecuzione](../econofisica/README.md) · [Rosa multiscala e serie di confronto](../selezione_perdite/README.md).
- Per l’interpretazione probabilistica del Brier, Gneiting e Raftery, *Strictly Proper Scoring Rules, Prediction, and Estimation* ([articolo](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf)). Per il contesto empirico sulla dinamica della volatilità, R. Cont, *Empirical properties of asset returns* ([articolo](https://doi.org/10.1080/713665670)). Le percentuali nelle tabelle sono calcoli di questo progetto.

Preparare barre, stati full/prefix e archivi dei due lavori genitori, estraendo i risultati di selezione_perdite nella sua directory risultati. Impostare PERSEO_WORK e INPUT_PERSEO come nel genitore. I pannelli intermedi sono ricostruibili dagli script sottostanti. Nei due archivi sono conservati tutti i pronostici integrali, gli esiti, i confronti, le azioni, gli ordini e le NAV. L’archivio dei decili presenta le tre colonne di probabilità aggiuntive dei fattori abbinabili mediante mercato, data e ticker.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in USA EU TR; do python dati.py "$m" risultati; done
python modelli.py risultati
python componenti.py risultati
for m in USA EU TR; do
  python code_decile.py "$m" risultati
  python fattori.py "$m" risultati
  python conto.py "$m" "$INPUT_PERSEO" risultati
  python conto.py "$m" "$INPUT_PERSEO" risultati --componenti
done
python code_decile.py fit risultati
python verifica_code.py risultati
python analisi_sfida.py risultati tutto
python verifica_estesa.py risultati tutto
python modelli.py risultati --fattori
python code_decile.py fit risultati --fattori
for m in USA EU TR; do python conto.py "$m" "$INPUT_PERSEO" risultati --fattori; done
for part in rose previsione conto; do python chiusura.py "$part" risultati; done
```
