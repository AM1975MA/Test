[Indice](README.md)

# Quali segnali aiutano Perseo a scegliere due ETF?

**La priorità è misurare il vantaggio di un ETF sull’altro nelle date in cui Perseo cambierebbe scelta.** Una previsione può migliorare per l’intero paniere e lasciare invariata la graduatoria. I test su curvatura e sentiment mostrano quanto conti questa distinzione.

Le prove T e H usano U109 e AFFINI come controlli storici. Il [riepilogo F29–F36](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/F29_F41/README.md) indica F7 come riferimento, UNICA come candidata di ricerca e ACCORDO in verifica parallela. Per quantificare l’effetto dei segnali sulle regole attuali serve un confronto diretto.

## Come leggere le misure

Il punteggio di Brier misura l’errore delle probabilità e l’errore quadratico medio (MSE) misura quello delle previsioni numeriche. Le riduzioni relative sono positive quando l’errore diminuisce. Il CAGR misura la crescita annua composta del conto simulato.

Gli intervalli simultanei al 95% tengono conto dei confronti della rispettiva famiglia. Un intervallo che comprende zero lascia incerto il segno del vantaggio. Le numerose ricerche sullo stesso periodo richiedono una verifica con osservazioni successive al congelamento delle regole.

## Prezzi, regimi e trasmissione tra mercati

| Esperimento | Evidenza | Indicazione per Perseo |
|---|---|---|
| [T1](https://github.com/AM1975MA/Test/blob/e03b2b498591347cc9f57915dcfba7920ef98bcf/research/perseo_20261124/bocpd_t1/CHECKPOINT_20261209.md) e [T2](https://github.com/AM1975MA/Test/blob/9841b53a9eeefdd984fc919c0d6fcecc84b474ea/research/perseo_20261124/semimarkov_t2/CHECKPOINT_20261209.md) | I 9 confronti sui cambi di regime e i 15 sulla durata degli stati hanno tutti intervalli che comprendono zero. | Separare gli shock di volatilità dai cambi di tendenza prima di usarli per scegliere la direzione. |
| [T3](https://github.com/AM1975MA/Test/blob/4529f027852d29a0d84e84c8d3269585a9362fdf/research/perseo_20261124/multiscala_t3/CHECKPOINT_20261209.md) | Sottrarre la stessa intercetta stimata da segnale ed esito può aumentare la correlazione per costruzione. I 24 intervalli comprendono zero. | Calcolare l’esito dal prezzo di ingresso, correggere per il beta di mercato e tenere l’intercetta tra i controlli. |
| [T4](https://github.com/AM1975MA/Test/blob/87184c056f637bdd0d1316ac1434e4b2aa4e2c1e/research/perseo_20261124/leadlag_t4/CHECKPOINT_20261209.md) | In Europa il miglioramento del Brier rispetto ad AFFINI passa da +0,96% a −0,09% escludendo il 2025. Il solo ritardo aggiunge +0,025% al modello con i fattori esteri. | Controllare separatamente esposizione estera, valuta e orario effettivo di chiusura. |
| [Spettro, curtosi e asimmetria](https://github.com/AM1975MA/Test/blob/fda4ec1ca515d088934a02884452216741b36324/research/perseo_20261124/spettro_momenti/risultati/intervalli_72.csv) | Tutti i 72 intervalli comprendono zero. Su Trade Republic il CAGR del modello combinato scende dal 29,26% al 24,76% annullando [tre scelte condivise con DIREZIONE](https://github.com/AM1975MA/Test/blob/d772cd8a221882d2b566b08a9768b6b2e08a97f6/research/perseo_20261124/condizioni_combinato/README.md), contro il 25,57% di U109. | Attribuire l’effetto alle singole decisioni. Le tre scelte sono state individuate dopo il test. |

## Quali fonti aggiungono informazioni?

### Composizione dei fondi e dati societari

[H1](https://github.com/AM1975MA/Test/blob/7bc255f93a493d8b3845b4dc0a17f5fa7a1c6a45/research/perseo_20261124/constituents_h1/CHECKPOINT_20261209.md) ha recuperato composizioni storiche, con tempi di prima pubblicazione incerti. Dopo la correzione dei titoli svedesi, [H2.1](https://github.com/AM1975MA/Test/blob/505a8a626e6cfedad7ede5c8bd9c3857ab9eac22/research/perseo_20261124/bottomup_h3/CHECKPOINT_H21.md) copre 18 ETF europei. Le misure di partecipazione al rialzo con pesi uguali migliorano il Brier ad alto rischio rispetto al controllo ETF_ONLY dell’1,10% con un ritardo di 7 giorni e lo peggiorano dello 0,38% con 63 giorni.

A 7 giorni, il vantaggio rispetto ad AFFINI passa dal +3,36% al −1,13% escludendo il 2025. In [H3](https://github.com/AM1975MA/Test/blob/505a8a626e6cfedad7ede5c8bd9c3857ab9eac22/research/perseo_20261124/bottomup_h3/CHECKPOINT_COMPLETATO.md) aggregare le previsioni dei singoli titoli peggiora il Brier del 10,81% rispetto ad AFFINI su appena 14 date.

**Resta aperta l’ipotesi sui bilanci societari.** [H4](https://github.com/AM1975MA/Test/blob/efc89d83a26c06cacc24373c6890289a7162aa4e/research/perseo_20261124/fondamentali_h4/CHECKPOINT_COMPLETATO.md) si è fermato alla verifica delle fonti. Il test macroeconomico su profitti e PIL usa 12 trimestri distinti e tutti i 24 intervalli comprendono zero. Il [protocollo societario](https://github.com/AM1975MA/Test/blob/efc89d83a26c06cacc24373c6890289a7162aa4e/research/perseo_20261124/fondamentali_h4/PROTOCOLLO.md) riguarda gli utili e i ricavi pubblicati originariamente. Una sorpresa sugli utili richiederebbe anche la stima di consenso registrata prima dell’annuncio.

### Flussi e opzioni

- [U88](https://github.com/AM1975MA/Test/blob/1008136f7e16cb5dcb211678a5d100ecdd3382cc/research/perseo_20261124/u88/flussi/RAPPORTO.md) rileva una debole relazione inversa tra afflussi USA e rendimento relativo a tre mesi. Il correttivo mensile di [U89](https://github.com/AM1975MA/Test/blob/2c9ad34d06d8708e2e3853f00baa73301c2f6949/research/perseo_20261124/u89/RAPPORTO.md) porta il CAGR USA dal 44,95% al 43,71% sul riferimento U75.
- [H5 mensile](https://github.com/AM1975MA/Test/blob/2e87ba491b60d7ffd0b8160e3efe559380121996/research/perseo_20261124/flussi_h5/CHECKPOINT_COMPLETATO.md) analizza 48 fondi USA. [H5 sulle quote in circolazione](https://github.com/AM1975MA/Test/blob/ef5098615702f4c3ab40f4e734538457ca9ef79e/research/perseo_20261124/flussi_h5/CHECKPOINT_COMPLETATO.md) usa 65 serie degli emittenti. Tutti i 16 intervalli del primo test e i 48 del secondo comprendono zero.
- [H6](https://github.com/AM1975MA/Test/blob/1a04a0dd1f3834658c61e316e099bc4d2a9d073b/research/perseo_20261124/flussi_h6/CHECKPOINT_COMPLETATO.md) dispone di 13 date per la diagnosi sui flussi in dollari. Per verificare flussi inattesi servono masse iniziali o quote riconciliate, frazionamenti verificati e orari di disponibilità.
- [H7](https://github.com/AM1975MA/Test/blob/72c7c2eb489da0c513ce15cd46a497406517c074/research/perseo_20261124/opzioni_h7/CHECKPOINT_COMPLETATO.md) usa indici di volatilità implicita per prevedere la direzione. [H8](https://github.com/AM1975MA/Test/blob/8524824aac96e9aa9dba48f5a83620e2bcda7ab8/research/perseo_20261124/rischio_momentum/CHECKPOINT_COMPLETATO.md) considera anche il rischio di movimenti estremi e la varianza futura. Comprendono zero tutti i 120 intervalli di H7 e i 60 di H8.

## Curvatura e Longbridge

Due verifiche esterne al repository, datate 12 dicembre 2026, usano dati fino al 2 novembre 2026. Seguono solo risultati aggregati. Le prove sulla selezione delle coppie escludono costi, stop e gestione dei pesi di Perseo.

### Finestre da 21 a 42 sedute

L’archivio A confronta due misure di curvatura, 22 finestre, cinque orizzonti e quattro aggregazioni. Tutti gli 880 intervalli simultanei con blocchi di sei mesi comprendono zero. I controlli incorporano le caratteristiche di prezzo della finestra esaminata e possono quindi cambiare tra finestre.

A cinque sedute la misura quadratica su 29 giorni di borsa riduce il MSE aggregato dell’1,56%. Il contributo del livello medio del paniere è +1,82 punti percentuali e quello delle differenze fra ETF è −0,26. Spostando l’ingresso di cinque sedute, il risultato complessivo diventa −2,40%.

### Quanto vale il sentiment nella scelta della coppia?

Nell’archivio A, su 57 mesi comuni, sentiment e valutazione USA osservati due sedute prima riducono il MSE a 21 sedute del 2,3065%. L’intervallo simultaneo va da −3,96% a +8,57%. Il livello medio contribuisce per +2,3315 punti percentuali e le differenze fra strumenti per −0,0250.

L’interazione fra curvatura e questi due segnali è stata confrontata con il modello di base privo di Longbridge. La tabella mostra il differenziale medio lordo a 21 sedute su 53 mesi comuni, con uguale peso per ciascun paniere.

| Universo di scelta | Tutti i mesi | Escluso aprile 2026 | Esclusi i tre mesi più favorevoli |
|---|---|---|---|
| Tutti gli ETF idonei | +22,45 pb | −24,14 pb | −56,92 pb |
| Primi dieci della graduatoria | −40,22 pb | −71,03 pb | −95,62 pb |

Un punto base (pb) equivale a 0,01 punti percentuali. Le finestre possono sovrapporsi. L’effetto cambia segno restringendo l’universo o rimuovendo un solo mese.

Nell’archivio B, le quote delle opzioni put sui volumi e sui contratti aperti dei singoli ETF USA peggiorano il MSE in tutti e quattro i confronti. La verifica copre da 7 a 10 mesi. La disponibilità delle versioni storiche dei dati del fornitore resta da certificare.

### Archivi esterni e impronte SHA-256

- **A** · `Perseo_Curvatura_Longbridge.zip` · `3e70d7f18eeb648b72179d78dc379b17d10cf0515206b944326f6c26e4d85c0a`
- **B** · `Perseo_Longbridge_Ricerca.zip` · `0f8be0721c33401a4750300ffbafc401e4e618936bc54d6e6333c3d3ed9e939c`

## Prossima verifica proposta

1. Congelare prima degli esiti la coppia di riferimento, il segnale da aggiungere, i costi e il criterio di successo. Registrare per ogni decisione la prima disponibilità documentabile delle fonti su entrambi gli ETF.
2. Misurare separatamente la previsione del livello del paniere e quella del differenziale tra i due strumenti. Contare le decisioni che cambiano e verificare quanto dipendono da pochi episodi.
3. Ricalcolare il conto completo a parità di calendario, incluse le date senza cambi e quelle con dati mancanti. Confrontare crescita netta e perdita massima anche con costi maggiori e un’apertura di ritardo.
4. Valutare il risultato su nuove date. Le classi con lo stesso ISIN in Europa e su Trade Republic condividono esposizioni e non costituiscono conferme indipendenti.
