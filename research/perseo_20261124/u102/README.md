# Perseo U102 · Rimbalzo temporaneo e inversione duratura

Aggiungere al punteggio individuale U100 la probabilità di una ripresa duratura cambia la precisione del ranking di circa zero in tutti e tre i panieri. Negli USA il classificatore distingue meglio le due categorie sul periodo completo, ma il segnale si avvicina al caso nei 34 mesi di verifica dal 2024. La prova riguarda le traiettorie dei singoli ETF e il ranking mensile. I pesi di portafoglio non entrano nel calcolo.

## Risultati sui tre panieri

La precisione del ranking è la percentuale di coppie di ETF dello stesso mese per le quali il modello prevede correttamente chi renderà di più fra l'apertura attuale e quella del mese seguente. Ogni mese ha lo stesso peso. Lo scarto è calcolato prima dell'arrotondamento.

| Paniere | U100 | Con traiettoria | Variazione in punti | Intervallo 95% della variazione | Variazione 2024–2026 |
|---|---:|---:|---:|---|---:|
| EU | 52,10% | 52,10% | −0,001 | da −0,003 a 0,000 | 0,000 |
| USA | 51,20% | 51,22% | +0,018 | da −0,086 a +0,105 | −0,011 |
| TR | 50,60% | 50,60% | −0,003 | da −0,007 a +0,000 | −0,001 |

## Esiti del rimbalzo

Il confronto tra una ripresa duratura e una temporanea usa l'AUC calcolata sui mesi che contengono entrambi gli esiti. È la probabilità di assegnare un punteggio maggiore alla ripresa duratura in una coppia dello stesso mese. Il riferimento usa la frequenza storica del singolo ETF, regolarizzata verso la frequenza del paniere.

| Paniere | Episodi ETF-mese | Duraturi | Temporanei | Tardivi | Esito mancante | AUC riferimento | AUC con forma | AUC con forma 2024–26 | Mesi con entrambi gli esiti, intero periodo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EU | 728 | 310 | 271 | 82 | 65 | 42,7% | 43,7% | 47,3% | 25 |
| USA | 747 | 381 | 287 | 77 | 2 | 54,7% | 55,9% | 51,4% | 42 |
| TR | 2308 | 851 | 1187 | 240 | 30 | 51,8% | 49,7% | 46,0% | 43 |

L'aggiunta della forma alla frequenza storica del ticker non migliora l'errore di Brier sull'intero periodo in nessun paniere. Gli intervalli al 95% del vantaggio AUC rispetto alla frequenza storica comprendono zero in tutti e tre. Gli episodi possono ripetersi sullo stesso ticker in mesi consecutivi. I casi tardivi entrano nella verifica del ranking a un mese ma restano separati dal confronto binario dell'inversione.

## Ranking anno per anno

Differenza in punti percentuali fra U100 con il segnale di inversione e U100 originale.

| Anno | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| 2020 | 0,000 | 0,000 | 0,000 |
| 2021 | −0,006 | +0,084 | −0,015 |
| 2022 | 0,000 | +0,262 | 0,000 |
| 2023 | 0,000 | −0,191 | 0,000 |
| 2024 | 0,000 | −0,037 | 0,000 |
| 2025 | 0,000 | 0,000 | ≈0,000 |
| 2026 | 0,000 | +0,008 | −0,003 |

## Protocollo

1. **Evento osservabile.** Per ciascun ETF ricostruisco sette livelli di prezzo relativi da sei rendimenti apertura–apertura consecutivi di dieci sedute. L'ultimo prezzo usato precede l'apertura della decisione mensile di un periodo compreso fra una e dieci sedute. Il minimo delle ultime quattro osservazioni deve trovarsi una o due osservazioni prima dell'ultima. Rispetto al massimo precedente il minimo deve essere sceso almeno del 5%. L'ultimo livello deve avere recuperato almeno il 2% dal minimo. Le soglie sono uguali per ticker, paniere e anno.
2. **Esiti futuri.** Una ripresa è classificata duratura se, a entrambe le due aperture mensili successive, il prezzo è superiore all'apertura della decisione. È temporanea se, alla seconda apertura, il prezzo è pari o inferiore a quello di partenza. Se la prima apertura è pari o inferiore e la seconda superiore, la ripresa è tardiva. È una definizione a due mesi e a scadenze discrete. Le oscillazioni fra le osservazioni non sono misurate. I rendimenti dei due mesi devono appartenere allo stesso ticker con aperture disponibili. L'assenza del ticker dal roster successivo produce un esito mancante. Il ranking a un mese resta valutabile anche quando manca il secondo.
3. **Previsione.** Ogni mercato apprende esclusivamente da esiti già maturi prima dell'apertura di decisione. La frequenza del ticker è regolarizzata con 12 pseudo-osservazioni verso quella del paniere. La correzione di forma usa la frazione di perdita recuperata in scala logaritmica, l'età del minimo, l'accelerazione più recente e il trend nelle prime 20 sedute della finestra. Per le ultime due misure la scala è la deviazione standard centrata dei sei rendimenti logaritmici, con minimo 0,5%. Regressione ridge lineare con penalità fissa, probabilità finale limitata a 1–99%. Il fit dà pari peso ai mesi con esiti. I mesi del 2020 includono l'avvio del modello, inizialmente con previsioni neutrali.
4. **Effetto incrementale sul ranking.** Il riferimento è il punteggio individuale U100 con volatilità neutralizzata rispetto al momentum. Nel solo caso di rimbalzo osservabile si stima quanto la probabilità di tendenza duratura corregge l'errore di previsione del rango a un mese. Per ciascun caso storico si usa la probabilità effettivamente ottenuta prima del suo esito. Il coefficiente regolarizzato è appreso separatamente per paniere, obbligando una probabilità più alta a mantenere o aumentare il punteggio rispetto a una probabilità più bassa. La probabilità è centrata sulla media degli episodi storici. Restano inclusi anche i ticker con dati insufficienti e gli ETF senza rimbalzo, con il punteggio individuale originale. Per tutte le varianti l'universo e i rendimenti di confronto coincidono.
5. **Verifiche.** L'intervallo principale va dal 2 gennaio 2020 al 2 novembre 2026, con 82 intervalli mensili e ultima decisione valutata in ottobre 2026. La finestra 2024–2026 contiene 34 mesi già studiati dal progetto. I 5.000 ricampionamenti appaiati per intervalli al 95% usano blocchi circolari di tre mesi. Il replay con dati fisicamente troncati al 28 giugno 2024 riproduce le probabilità e i punteggi per ogni ticker nelle prime 54 date di ciascun paniere.
6. **Copertura.** Le finestre di dieci sedute sono ricostruite dai rendimenti osservati registrati da U96 per le linee coperte. Si usano solo ticker, date e rendimenti già conclusi. Tutte le caratteristiche del nuovo segnale provengono dal prezzo dello stesso ticker. Per la sensibilità sul ranking completo il codice consente anche un coefficiente di segno libero. Il CSV riporta inoltre la prova che include un indicatore generico di rimbalzo, i confronti nel decile U100 e quelli fra soli ETF in rimbalzo.

| Paniere | Traiettorie utilizzabili / candidati-mese | Copertura | Mesi con rimbalzi valutabili e coefficiente positivo / 82 | Differenza punti con coefficiente di segno libero | Differenza punti sul ranking fra soli rimbalzi usando direttamente la probabilità invece di U100 |
|---|---:|---:|---:|---:|---:|
| EU | 5185 / 8327 | 62,3% | 2 | +0,007 | −8,10 |
| USA | 5601 / 5858 | 95,6% | 39 | +0,018 | +2,17 |
| TR | 23118 / 60607 | 38,1% | 17 | −0,004 | +3,24 |

Il confronto fra soli ETF in rimbalzo usa un solo orizzonte mensile per il rendimento. La classificazione delle inversioni usa due orizzonti mensili. La minore disponibilità di traiettorie consecutive su TR limita l'estensione delle conclusioni alle linee prive di storico osservabile.

## Riproduzione

Dalla radice del repository eseguire `node research/perseo_20261124/u102/verifica.mjs` con Node 20 o successivo. Lo script controlla l'identità di 68 file Git e rigenera i tre CSV. I dati U100 forniscono esclusivamente il punteggio individuale, i ticker, le date e i rendimenti successivi. Il confronto non usa i punteggi di cluster.

[Confronti annuali e intervalli](risultati/confronti.csv) · [Misure per mese](risultati/mensili.csv) · [Episodi per ticker](risultati/episodi.csv) · [Codice](verifica.mjs)
