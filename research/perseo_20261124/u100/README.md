# Perseo U100 · Volatilità al netto del momentum e selezione nei cluster

U99 è salvata al commit `2cfd2dbf355f9b58c1c77ccae13b774a5c1b536e`. U100 corregge la componente di trend nella misura di volatilità e verifica quanto i gruppi storici aiutino ad allocare il capitale sui singoli ETF. Negli Stati Uniti il modello congiunto migliora la graduatoria interna nel 2024–2026. Il vantaggio economico dipende quasi interamente dalla possibilità di cambiare i gruppi acquistati. Su Europa e Trade Republic il risultato economico peggiora. Il criterio stabilito per la promozione generale rimane insoddisfatto.

## Primo test · Separare drift e rischio

La misura RMS di U99 contiene anche la media dei rendimenti giornalieri. Prima del pavimento comune dello 0,2% al giorno vale l'identità RMS² = varianza + media². Ora calcolo, su ogni finestra, la radice della media degli scarti quadratici dalla media dei rendimenti log giornalieri. Uso il divisore N così da isolare esattamente il drift. Lo stesso criterio vale per gli ingressi del modello e per il rischio futuro realizzato. Un test sintetico aggiunge differenti drift agli stessi rendimenti e verifica l'invarianza della misura centrata. [Definizione di deviazione standard](https://numpy.org/doc/stable/reference/generated/numpy.std.html)

| Conferma settimanale 2024–2026 | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| Sovrastima della RMS a 21 sedute nel quintile di momentum a 63 sedute più alto | 3,92% | 3,44% | 3,71% |
| Sovrastima nel quintile centrale | 2,37% | 1,77% | 1,77% |
| Sovrastima nel quintile più basso | 1,78% | 1,92% | 1,79% |
| Riduzione dell'errore sul rischio futuro centrato, modello appreso 21/63 rispetto a ripetere la volatilità centrata a 21 | 4,99% | 5,11% | 2,55% |
| Riduzione dell'errore con la media geometrica centrata 21/63, stesso confronto | 7,13% | 5,43% | 7,55% |

Il confronto settimanale ricostruisce la perdita U99 originaria per ciascuna delle 144 date in ciascun mercato. Complessivamente sono 96.150 episodi famiglia–data. Il modello appreso mantiene un vantaggio sulla persistenza centrata con intervalli al 95% da +1,60% a +8,79% in Europa, da +0,63% a +9,05% negli USA e da +0,79% a +4,50% su TR. Sul medesimo target centrato, il confronto diretto fra modello appreso corretto e precedente RMS dà −0,98%, −0,27% e −0,91% di riduzione dell'errore, con tutti gli intervalli a cavallo dello zero. La correzione rimuove una componente deterministica. I dati non dimostrano che da sola riduca anche l'errore di previsione. [Misure complete](risultati/rischio.csv) · [Inflazione per quintile](risultati/inflazione_rms.csv)

### Neutralizzazione nel ranking

La centratura temporale elimina il drift costante nella finestra. Fra ETF la dispersione centrata rimane correlata con il momentum a 63 sedute. In media sulle date mensili la correlazione del log-rischio con il rango del momentum è +0,193 EU, +0,128 USA e +0,219 TR. Alla singola data proietto il log-rischio centrato sui ranghi di rendimento a 21, 63 e 126 sedute e sui loro quadrati. Uso nel ranking solo il residuo, conservando la dispersione assoluta per le previsioni di rischio. La correlazione del residuo con quelle basi è zero per costruzione e il codice lo verifica ad ogni decisione. Il risultato si riferisce ai tre orizzonti dichiarati e alla forma scelta per la regressione.

Ho controllato anche le posizioni effettivamente selezionate. Con gli altri ingressi individuali identici, sostituendo la RMS con il residuo, il peso medio assegnato al quintile di momentum più alto passa dal 55,6% al 39,9% in Europa, dal 46,2% al 38,0% negli USA e dal 44,7% al 30,2% su TR. U99 prevedeva volatilità e non imponeva un taglio di peso agli ETF volatili. Nel nuovo test il coefficiente del rischio si apprende dai mesi precedenti e può avere entrambi i segni. Neutralizzare il rischio impedisce che quel termine riconti il momentum nelle direzioni misurate. L'esposizione finale ai vincitori dipende anche dagli altri segnali e dalla scelta dei gruppi. [Esposizioni](risultati/esposizioni.csv) · [Confronti economici dei quattro controlli individuali](risultati/allocazione.csv)

## Secondo test · Che cosa aggiunge il cluster

Per ogni data ho ricostruito la composizione U94 dalle 126 sedute precedenti. Il clustering usa il metodo complete linkage con distanza di correlazione massima 0,20 e famiglie deduplicate. Il numero di cluster e i componenti cambiano. Un numero di gruppo identifica soltanto lo snapshot di quel mese. Ho confrontato incrementalmente queste previsioni.

1. Il **controllo individuale** usa la previsione U98 a 21 sedute appresa sulla storia del ticker, i tre momentum e il rischio neutralizzato.
2. Il **contesto di gruppo** aggiunge momentum medio a 21 e a 63 sedute e quota degli altri ETF in salita. Calcolo le tre quantità escludendo il ticker in esame.
3. Il **modello congiunto** aggiunge il rango di forza del singolo rispetto ai compagni. La correzione apprende dagli errori relativi entro il cluster, con uguale peso per gruppo e poi per mese. I segnali di gruppo richiedono tre famiglie utilizzabili, altrimenti si conserva la stima individuale.
4. Un **controllo con gruppi permutati** conserva a ogni data le dimensioni ma riassegna i componenti con seme deterministico. Si riaddestra lo stesso modello sui gruppi così ottenuti. Per eseguire le allocazioni si usano sempre i gruppi reali, anche per questa prova.

Le regressioni sono espansive, richiedono 12 mesi maturi e apprendono su rendimenti da apertura ad apertura. Il modello conosce la chiusura del giorno precedente l'ordine. In mancanza di storia usa il rango medio dei tre momentum. In verifica il segnale di gruppo era disponibile per il 66,9% degli episodi EU, il 56,8% USA e il 73,2% TR. Il rango interno usa i gruppi con almeno tre esiti e assegna uguale peso a ciascuno, poi a ogni mese.

| Graduatoria interna, 34 mesi di verifica | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| Correlazione di Spearman del controllo individuale | +0,001 | −0,074 | −0,021 |
| Correlazione del modello congiunto | −0,011 | +0,051 | −0,005 |
| Differenza appaiata | −0,012 | +0,125 | +0,016 |
| Intervallo al 95% della differenza | da −0,070 a +0,049 | da +0,020 a +0,219 | da −0,018 a +0,049 |
| Scelta nel quartile migliore, controllo | 31,5% | 25,0% | 30,8% |
| Scelta nel quartile migliore, modello congiunto | 32,4% | 33,2% | 31,4% |

Negli USA il confronto reale contro i cluster permutati dà un incremento di IC interno di +0,075, con intervallo da −0,045 a +0,191. L'evidenza è quindi migliore nel confronto con il ticker isolato che nel confronto con il placebo. Per il quartile uso i migliori ceil(N/4) componenti di ogni gruppo. Nei gruppi piccoli la frequenza ottenibile a caso può superare il 25%. [Misure di ranking](risultati/ranking.csv) · [Differenze appaiate e intervalli](risultati/confronti.csv)

## Terzo test · Spostare capitale fra gruppi o cambiare il ticker

Ogni mese la regola di prova sceglie il quintile superiore dei cluster per punteggio medio, almeno uno, trattiene il ticker con punteggio più alto di ciascuno e divide il capitale in parti uguali. La variante **a gruppi fissi** impone a tutti i metodi i gruppi scelti in quel mese dal controllo individuale. La variante **libera** lascia cambiare anche i gruppi. Si negoziano soltanto le differenze di posizione, all'apertura, con 15 punti base per lato. Le quantità sono frazionarie. Gli acquisti privi di apertura vengono saltati, la liquidità resta in conto e le uscite totali impossibili vengono ritentate alla successiva apertura osservata. Il NAV usa le chiusure rettificate e l'ultima quotazione disponibile in caso di lacuna. L'ultima valutazione è all'apertura del 2 novembre 2026; il conto termina valorizzato, senza costo di liquidazione finale.

| Dal 2 gennaio 2024 al 2 novembre 2026 | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| CAGR netto, controllo individuale | 10,80% | 17,16% | 12,93% |
| CAGR netto, aggiungendo solo il contesto di gruppo | 9,71% | 20,11% | 10,18% |
| CAGR netto, modello congiunto | 9,18% | 19,86% | 9,71% |
| Drawdown massimo, controllo individuale | −15,39% | −18,08% | −18,01% |
| Drawdown massimo, modello congiunto | −15,37% | −18,06% | −19,74% |
| Incremento netto medio mensile a **gruppi fissi**, congiunto rispetto al controllo | −1,34 pb | +0,75 pb | −2,37 pb |
| Incremento netto medio mensile a **scelta libera** | −12,15 pb | +18,96 pb | −26,31 pb |

Gli intervalli del rendimento mensile a gruppi fissi attraversano lo zero in tutti e tre i panieri. Negli USA il miglioramento mensile a scelta libera ha intervallo di circa +0,5 a +39 punti base. È un confronto storico fra più modelli. Nel periodo intero di 82 mesi, gennaio 2020–novembre 2026, i CAGR del controllo individuale e del modello congiunto sono 3,67% e 2,30% EU, 6,37% e 6,15% USA, 5,11% e 4,52% TR. Il vantaggio USA dell'ultimo periodo non si estende all'intera storia.

In verifica il modello congiunto ha detenuto mediamente 8,2 strumenti EU, 7,0 USA e 57,3 TR. Su TR ha saltato sette acquisti privi di apertura e ha registrato tre vendite prive di apertura al ribilanciamento. Il controllo TR ha richiesto il mantenimento dell'ultima quotazione fino a 16 sedute. L'ampia diversificazione TR deriva dall'applicazione della medesima frazione ai suoi molti cluster. Questi conti misurano il contributo dei segnali sotto un'identica regola di ricerca. Il conto completo Perseo include anche altre regole operative. [Curve del capitale](risultati/allocazione_cluster.png) · [CAGR, drawdown, turnover e costi](risultati/allocazione.csv)

## Prova esplorativa · Coefficienti diversi per ogni cluster

Dopo il primo confronto ho predefinito una prova aggiuntiva. Per il cluster corrente ho cercato, in ciascuno degli ultimi 36 mesi già maturi, il gruppo con la maggiore sovrapposizione delle famiglie, richiedendo Jaccard almeno 0,50. Con almeno 12 mesi compatibili si apprende una correzione specifica, attenuata verso zero da 24 mesi equivalenti. Si copre il 50,3% degli episodi EU, il 51,8% USA e il 38,4% TR. Rispetto al modello congiunto l'IC interno varia di −0,0024 EU, −0,0078 USA e −0,0079 TR. La variazione di rendimento netto a gruppi fissi è circa +0,04, −1,18 e −0,06 punti base al mese. Tutti gli intervalli comprendono zero. Il test aggiuntivo non sostiene una correzione specifica per cluster. [Specifica e momento della decisione](STORIA_CLUSTER.md)

## Tracciabilità

Lo sviluppo usa gli esiti 2020–2023. La verifica su anni già studiati è retrospettiva. Le date del catalogo, possibili revisioni dei dati e disponibilità storica del broker limitano l'interpretazione. Gli intervalli sono individuali, con 5.000 ricampionamenti circolari di tre mesi per le differenze mensili e 13 settimane per il rischio. La scarsa numerosità dei mesi e i confronti multipli contano anche quando un intervallo esclude zero.

La prova con i prezzi fisicamente troncati al 30 giugno 2025 riproduce 66 snapshot mensili per mercato, i pesi, le esposizioni e i punteggi (impronte a 12 decimali), le perdite settimanali già mature e i NAV comuni fino a prima della data terminale del conto corto. Le tabelle annuali punteggi riportano ogni ticker, il suo cluster mensile, il rendimento successivo osservabile e i punteggi delle otto varianti. Gli archivi scelte riportano ticker e peso di ogni allocazione. Le date di fine ed esito compaiono solo nella valutazione o dopo la maturazione nel training. [Protocollo iniziale](PROTOCOLLO.md) · [Esito delle verifiche](risultati/verifiche.csv) · [Tabelle per mercato, periodo e ticker](risultati)

Dalla radice del repository, con le barre U92 originali e Python con NumPy, pandas, SciPy e Matplotlib, eseguire:

```bash
bash research/perseo_20261124/u100/riproduci.sh "$CACHE" "$WORK"
```
