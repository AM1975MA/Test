# Perseo U61 · Una regola di selezione valida in tutti i panieri

30 novembre 2026. **U44 resta il riferimento.** La prova mensile ordina l'intero catalogo con una sola formula. La prova sui comunicati Fed cerca una risposta prevedibile a uno shock datato. Nessuna delle due migliora la scelta della coppia di ETF in tutti e tre i panieri. La conclusione si basa sui rendimenti degli strumenti scelti, prima di pesi variabili, costi, stop e rientri.

Per ogni decisione si pongono metà del medesimo capitale in A e metà in B, a un'apertura osservabile, e si chiudono entrambe le posizioni alla stessa scadenza del controllo. Si misura la differenza fra i logaritmi dei due patrimoni finali. I numeri nelle tabelle sono punti percentuali logaritmici per decisione, non annualizzati. I periodi con prezzi mancanti sono contati. Il contrasto simula l'effetto di cambiare scelta assumendo ordini abbastanza piccoli da non modificare i prezzi. La fonte del segnale e il suo momento di acquisizione richiedono verifiche ulteriori per attribuire una causa economica.

## 1. Forza del singolo ETF dopo aver sottratto il movimento generale

Ogni mese il metodo stima la sensibilità di ciascun ETF al movimento mediano giornaliero degli altri ETF del suo paniere. La stima usa 126 rendimenti passati e si ferma prima delle 63 sedute che formano il segnale. Nelle ultime 63 sedute si sottrae dal rendimento dell'ETF la componente attribuita al paniere. Il punteggio rapporta la media del residuo alla sua volatilità storica. I due punteggi più alti scelgono A e B. La formula è la stessa su USA149, EU165 e TR1846. Il punteggio del ranking nativo interviene solo nei controlli. L'ipotesi si ispira alla letteratura sul momentum residuo delle azioni. Questo è un test distinto su ETF con un singolo fattore locale. [Protocollo congelato](PROTOCOLLO.md) · [Blitz, Huij e Martens, 2011](https://repub.eur.nl/pub/22252/)

| Storico gennaio 2020–giugno 2026 | Mesi misurabili su 78 | Δ vs momentum totale | Δ vs Top 2 nativo | Con una seduta di ritardo vs nativo | Senza i 3 mesi migliori vs nativo | Δ vs i due titolari U44¹ |
|---|---:|---:|---:|---:|---:|---:|
| USA | 78 | +0,71 pp | **−2,32 pp** | −2,76 pp | −3,20 pp | −2,12 pp (71 mesi) |
| Europa | 76 | +0,39 pp | **−1,06 pp** | −1,30 pp | −1,47 pp | −1,90 pp (44 mesi) |
| Trade Republic | 68 | +0,70 pp | **−0,41 pp** | −0,47 pp | −1,63 pp | −0,13 pp (58 mesi) |

¹ La coppia nativa sono i primi due classificati nelle graduatorie originali, mentre i due titolari U44 sono le scelte reali del piano storico quando erano presenti due ETF rischiosi ammissibili. Il confronto con U44 riporta i rendimenti lordi dei suoi titoli a pesi uguali. Il numero della seconda colonna riguarda il controllo nativo. Contro il momentum totale sono misurabili 78 mesi negli USA e in TR, 76 in Europa.

Nello storico la sottrazione del fattore migliora il momentum semplice in tutti i panieri. La correlazione media di Spearman tra graduatoria residua e rendimenti successivi è +0,018 negli USA, +0,065 in Europa e +0,021 su TR. La qualità media dell'ordine su centinaia di titoli e quella dei primissimi posti hanno esiti diversi. Tra le due prime scelte, il differenziale contro il nativo per A/B è −2,95/−1,39 pp negli USA, −0,99/−1,04 in Europa e +1,62/−2,00 su TR. Nei soli 66 mesi misurabili in tutti i mercati la coppia perde ancora −2,40, −0,98 e −0,38 pp rispettivamente. Riordinando soltanto la rosa nativa di dieci, i differenziali di coppia sono −0,46, −0,42 e −0,53 pp.

Sui quattro cicli completi luglio–ottobre il differenziale mensile medio sul nativo è **−6,32 pp USA, −5,42 pp Europa, −2,71 pp TR**. Contro il momentum totale è −3,63, +0,25 e −4,11 pp. La correzione storicamente favorevole contro il controllo semplice perde quindi uniformità nell'estensione. I quattro cicli erano già stati esplorati in altri studi. Gli intervalli storici simultanei al 95% del differenziale primario comprendono zero in tutti i mercati. [Sintesi mensile](results/SINTESI_MESI.csv) · [Mesi comuni](results/MESI_COMUNI.csv) · [Qualità di rango](results/CORRELAZIONI_DI_RANGO.csv) · [Intervalli](results/INTERVALLI.csv)

## 2. Uno shock monetario osservabile e il rendimento ancora acquistabile

Per distinguere un fattore statistico da una notizia economica con un orario, è stata fissata una seconda prova sui comunicati FOMC. La San Francisco Fed misura i movimenti di tassi e azioni nella finestra di 30 minuti del comunicato. Il test usa la variazione del Treasury a due anni negli incontri programmati in cui tassi e S&P 500 si muovono in direzione opposta. Per ogni ETF, almeno 12 eventi precedenti stimano la sensibilità della reazione relativa. Dopo il comunicato si scelgono, dentro gli ultimi dieci candidati nativi già noti, i due più favoriti dal segno della sorpresa. Quella sensibilità è ristimata con la medesima procedura su ciascuno strumento. Il confronto avviene con i primi due nativi alle stesse aperture. [Protocollo fissato prima di leggere gli esiti ETF degli eventi](PROTOCOLLO_EVENTI.md) · [Database e metodologia della San Francisco Fed](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/)

| Eventi storici misurabili dopo l'apertura | Eventi | Cinque sedute prima² | Finestra che contiene il comunicato³ | Cinque sedute acquistabili | Ingresso ritardato | Esclusi i 3 eventi migliori, acquistabili |
|---|---:|---:|---:|---:|---:|---:|
| USA | 25 | −1,16 pp | +0,04 pp | **−1,77 pp** | −0,72 pp | −2,58 pp |
| Europa | 25 | +0,02 pp | +0,04 pp | **−0,50 pp** | −0,58 pp | −1,20 pp |
| Trade Republic | 17 | −0,94 pp | −0,01 pp | **+0,35 pp** | −0,57 pp | −0,61 pp |

² Il controllo precedente rilegge le stesse scelte sui cinque intervalli terminati all'ultima apertura prima del comunicato. Le informazioni che determinano il segno della sorpresa diventano note successivamente. È un placebo temporale.

³ La sorpresa è misurata nei 30 minuti del comunicato. I dati ETF hanno frequenza giornaliera, quindi la loro reazione è misurata dall'apertura precedente alla prima apertura locale di data successiva al comunicato. Questo rendimento comprende altre notizie e movimenti della stessa giornata. Entra nel risultato di trading soltanto il rendimento successivo alla prima apertura realmente acquistabile. Il filtro di segno attenua alcune ambiguità legate all'informazione comunicata dalla Fed, ma l'identificazione di uno shock monetario puro resta incerta.

Nel periodo storico il primo segnale utilizzabile è il 17 marzo 2021, l'ultimo il 17 giugno 2026. Su TR ci sono 24 segnali ma solo 17 confronti completi dopo l'apertura. La finestra di reazione ha 19 confronti e la prova ritardata ne ha 19. Sui 17 eventi storici confrontabili contemporaneamente il differenziale a cinque sedute è −0,86 pp USA, +0,48 pp Europa e +0,35 pp TR. Il cambio di segno europeo su questa selezione rende visibile l'effetto della copertura. Sostituendo il controllo nativo con i primi due titoli nativi dotati di una stima, il risultato è −1,77, −0,38 e +0,60 pp. Gli intervalli simultanei al 95% degli esiti post-apertura includono zero.

Dopo giugno il filtro ammette solo il 29 luglio e il 28 ottobre. Su questi due episodi il vantaggio medio è −10,26 pp USA, +6,04 pp Europa e −2,92 pp TR. Il movimento a due anni è osservabile durante la finestra. Il file storico ufficiale è la fotografia reperita il 30 novembre 2026, senza copie storiche di ciascun rilascio che consentano di escludere revisioni. L'esercizio resta retrospettivo. [Eventi e copertura](results/EVENTI.csv) · [Scelte per evento](results/SCELTE_EVENTI.csv) · [Esiti e placebo](results/SINTESI_EVENTI.csv)

## Decisione

Il requisito di migliorare la selezione in tutti e tre i panieri fallisce già sui rendimenti lordi. Non ci sono basi per promuovere U61, ritarare i livelli operativi o trasferire la sola variante B USA di U60 agli altri mercati. Il criterio resta una regola comune che migliori A e B rispetto alle scelte di riferimento, misurata sul rendimento disponibile dopo la decisione. Un effetto economico durante l'annuncio è un oggetto diverso da una previsione sfruttabile.

Sono stati riprodotti tutti i 246 ranking mensili troncando il futuro, alterando i prezzi del giorno della decisione e permutando le colonne. È stato verificato separatamente il calcolo delle esposizioni e degli esiti sulle 80 decisioni mercato–evento utilizzabili. L'universo TR contiene strumenti sovrapposti a quello europeo e la misura di prezzo usa proxy Xetra. I panieri ereditano i limiti dei cataloghi storici archiviati. [Verifiche](results/QA.json) · [Riproduzione e dati](README.md)
