# F22 · Quanto conviene cambiare ETF quando il mercato si muove poco

30 dicembre 2026 · Chat Perseo «il modello deve poter gestire meglio il periodo tra 2022 e 2024 … mantieni sempre l'analisi su tutto il periodo intero» · [F21](../f21/README.md) · [Piano prima dei risultati](https://github.com/AM1975MA/Test/blob/a0a844628ef8e69360a68a43e18157aea1ccf023/research/perseo_20261124/et/f22/PIANO.md) · [Replica e file](REPLICA.md)

**P migliora il rendimento dei mesi deboli, ma fallisce l'obiettivo di accorciare lo stallo.** Non sostituiamo il riferimento Z. A parità di situazione, il vantaggio medio di modulare il cambio in calma è di 11,12 punti base nel triennio, si inverte nel resto dello storico e si riduce a 0,02 punti base nel complesso. Nessuna prova indipendente su nuove date. Per tutte le prossime prove mostrare sempre lo storico completo disponibile, in scala logaritmica, insieme al dettaglio 2022–24 e ai mesi ordinari.

## Risultati netti dei costi simulati, prima delle imposte

Catalogo Trade Republic, c1, capitale iniziale 10.000 €, gennaio 2020 – ottobre 2026. Saldo di chiusura del 2 novembre. Il modello non riceve le date della finestra critica. Z è il controllo F13, g il filtro costi F17 da cui partono le nuove varianti. La lettera p indica il controllo P di F20. P è l'unica prova principale di F22. T è una delle alternative pianificate, scelta per il confronto dopo averne visto il risultato. D e I sono approfondimenti successivi.

| Regola | 22 ordinari | 23 continui | 2022–24 | Stallo 36 | Stallo 82 | CAGR 82 | Calo max 82 | Mesi forti ≥10% | Criteri su 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Z | −5,25% | +4,99% | +145,90% | 319 | 492 | 39,41% | −23,80% | 13 | 7 |
| g | −5,17% | +5,07% | +146,00% | 318 | 491 | 39,54% | −23,78% | 13 | 7 |
| p F20 | −1,33% | +9,32% | +150,98% | 354 | 573 | 37,55% | −23,68% | 13 | 6 |
| M | −3,26% | +7,19% | +138,02% | 367 | 550 | 39,59% | −24,56% | 13 | 2 |
| B | +0,57% | +11,41% | +147,29% | 350 | 554 | 40,64% | −23,57% | 11 | 5 |
| N | +3,10% | +14,22% | +162,82% | 430 | 609 | 39,01% | −26,35% | 12 | 2 |
| F | +3,10% | +14,22% | +156,29% | 430 | 609 | 38,56% | −26,34% | 12 | 2 |
| R | +5,19% | +16,54% | +168,87% | 366 | 543 | 40,80% | −26,27% | 13 | 5 |
| T | +8,08% | +19,73% | +176,14% | 362 | 539 | 41,17% | −26,19% | 13 | 6 |
| Q | +2,58% | +13,67% | +161,73% | 344 | 521 | 40,06% | −26,23% | 13 | 6 |
| **P** | **+2,48%** | **+13,56%** | **+161,54%** | **344** | **521** | **40,04%** | **−26,24%** | **13** | **6** |
| D | +2,48% | +13,56% | +160,10% | 344 | 521 | 39,93% | −26,24% | 13 | 6 |
| I | −1,54% | +9,10% | +155,95% | 315 | 492 | 39,63% | −26,31% | 13 | 7 |

[Stallo e calendari](risultati/stallo.csv) · [Conto intero](risultati/quadro.csv) · [I](contrasto/quadro.csv) · [Anni](risultati/annuali.csv) · [Mesi base](risultati/mensili_c1.csv)

Le 23 mensilità continue vanno da gennaio 2022 a novembre 2023. Su TR i 22 ordinari escludono a consuntivo luglio 2022, quando H ha raggiunto il 10%. Le esclusioni misurano la concentrazione e non sono una regola operativa. I mesi forti sono i 13 individuati da H sugli 82. Nei 13 mesi il rendimento composto di Z è +803,19%, quello di P +812,73%, quello di T +806,16%. Nei 44 ordinari fino a novembre 2023 Z rende +6,08% e P +14,49%. Nei 32 ordinari del triennio Z rende +16,35% e P +23,44%. Togliendo solo dicembre 2023 dal triennio restano +68,84% e +79,19%.

## Dove si allunga l'attesa

| TR base | Z | P | T | I |
|---|---:|---:|---:|---:|
| 2022 | −5,66% | −3,62% | +1,61% | −4,98% |
| 2023 | +62,08% | +71,96% | +72,04% | +67,15% |
| 2024 | +60,82% | +57,79% | +57,96% | +61,15% |
| Sedute in stallo nel 2022 / 2023 / 2024 | 119 / 173 / 27 | 119 / 147 / 78 | 119 / 165 / 78 | 119 / 169 / 27 |
| Sedute sotto il capitale di inizio 2022 nei 36 mesi | 358 | 268 | 93 | 330 |
| Saldo finale su 82 mesi | 96.850 € | 99.898 € | 105.495 € | 97.900 € |
| Eseguiti su 82 mesi | 1.082 | 1.001 | 1.014 | 985 |
| Oneri su 82 mesi | 8.339 € | 8.336 € | 8.800 € | 8.198 € |

Lo stallo conta ogni seduta dal 63° giorno di borsa sotto il massimo storico del singolo conto. Si può essere sopra il livello del gennaio 2022 e a lungo sotto un picco successivo. P recupera il massimo del 21 aprile 2022 il 31 luglio 2023, un mese prima di Z. Il calo massimo del triennio scende dal 17,77% al 16,58%. Le 26 sedute risparmiate nel 2023 sono però più che annullate da 51 sedute aggiuntive nel 2024.

I 7,73 punti di miglioramento negli ordinari brevi di P si scompongono in 5,66 punti da posizioni e proventi, 0,81 dall'esecuzione e 1,27 dalle commissioni, con arrotondamenti. Gli eseguiti passano da 320 a 255 e le spese da 1.234 a 1.056 €. Sul conto lungo la spesa normalizzata scende dal 28,81% al 27,41% come somma di incidenze mensili. In euro il risparmio lungo è appena 2,89 €. [Attribuzione](risultati/attribuzione.csv) · [Costi e uscite](risultati/diagnosi.csv)

## Cinque verifiche sulla rotazione

1. **Calma.** Indice entro ±3% in 21 sedute oppure distanza fra i due rendimenti a cinque sedute entro 2 punti. Dimezzare sempre in calma (M) perde parte dei grandi rialzi. Usare il solo differenziale passato al netto di un costo stimato (B) salva 11 mesi forti su 13.
2. **Valore del cambio.** A ogni proposta idonea del controllo g si riparte dalla stessa situazione per simulare il cambio intero, la metà e l'attesa. Il limite vale al massimo cinque aste con interruzione per stop o cambio di piano. Il confronto dopo dieci aperture include cassa, costi e vincoli. N sceglie fra 0 e 100%, F ammette anche 50%. Entrambe arrivano a 430 sedute di stallo nel triennio.
3. **Rialzi persi.** R penalizza il massimo svantaggio iniziale alle aperture 1, 3 e 5. Recupera tutti i 13 mesi forti e migliora gli ordinari brevi rispetto a F, ma rimane a 366 sedute in stallo.
4. **Rientro.** T ripristina il cambio intero se il candidato accelera. È il miglior risultato sugli ordinari brevi e riduce a 93 le sedute sotto la base iniziale, al costo di 47 sedute in più di stallo sullo storico. Q circoscrive l'intervento alla calma.
5. **Stagnazione.** P esige calma oppure stallo di g e introduce un costo per ogni seduta aggiuntiva in stallo. Entro dieci aperture soltanto 1 dei 78 episodi interni TR base modifica il conteggio e nessuno dei 42 nel triennio. Il segnale che si vuole apprendere è troppo raro. [D](https://github.com/AM1975MA/Test/blob/003852d2540768eaacc0bb40429a8ccfd64747ae/research/perseo_20261124/et/f22/DISTANZA.md) usa la profondità media del calo, che varia in tutti i 78 episodi. Cambia una sola decisione interna e lascia invariato il conteggio esterno. [Etichette](risultati/etichette.csv)

### Restare, dimezzare o cambiare

Sul proprio conto P registra 60 proposte in calma sugli 82 mesi. Ne lascia ferme 20 e ne applica 40 per intero. Nel triennio sono 14 ferme e 20 intere. D usa la metà una volta su 60. Si tratta di quote della variazione proposta sugli ETF attivi, non di percentuali dell'intero capitale. Il benchmark e le difese restano autonomi.

Una seconda misura usa gli stessi eventi di g con esito a dieci aperture disponibile per tutti. Le decisioni possono differire perché il portafoglio di partenza è diverso. Il vantaggio è in punti base di capitale rispetto al cambio intero. I confronti si sovrappongono e non vanno sommati.

| Calma su g | Casi | P rispetto al cambio intero | A posteriori vince 0% / 50% / 100% |
|---|---:|---:|---:|
| 2022–24 | 32 | +11,12 pb | 15 / 5 / 12 |
| Resto dello storico | 26 | −13,63 pb | 14 / 0 / 12 |
| Tutto | 58 | +0,02 pb | 29 / 5 / 24 |

Su 58 episodi il risparmio medio di 1,14 pb è quasi interamente assorbito dal risultato prima dei costi, −1,12 pb. Assegnando le stesse frazioni a caso all'interno degli anni la media è +2,79 pb. P non dimostra di saper scegliere le date (p empirico 0,68). [Decisioni effettive](risultati/frazioni_TR.csv) · [Situazioni comuni](risultati/comuni_TR.csv) · [Esiti del conto](risultati/conti_TR.csv)

### Marzo 2024 e la durata delle conseguenze

[Analisi successiva](https://github.com/AM1975MA/Test/blob/ec0b8ebff4b028002409f65efd062fde8ad835f4/research/perseo_20261124/et/f22/PROPAGAZIONE.md) su 98 alternative lungo tutto lo storico di P e T. A marzo l'indice non era calmo, ma la coppia era vicina. Dopo tre sedute l'attesa rendeva +2,99% contro +0,70% del cambio intero. Dopo dieci i risultati erano −2,79% per l'attesa, −1,82% a metà e −0,85% per il cambio intero. Modificando solo la prima scelta e lasciando poi P reagire allo stato del conto si scenderebbe da 344 a 293 sedute di stallo e da 521 a 470 sullo storico. È un caso identificato col senno di poi. [Tutte le alternative](risultati/propagazione.csv)

[Verifica I](https://github.com/AM1975MA/Test/blob/e0a3897c6eb5303f0c93708a2a9c5484e855f049/research/perseo_20261124/et/f22/INDICE.md) mantiene le stime di P, ma fuori dallo stallo richiede la calma dell'indice. L'analogia tra due ETF non basta più. Senza eccezioni per data, le sedute scendono a 315 nel triennio e 492 sulla storia completa. Restano negativi i 22 ordinari e peggiora il calo massimo. [Omissioni I](contrasto/omissioni.csv)

## Trasferibilità e decisione

Su USA il rendimento triennale di P passa dal +66,32% di Z a +53,33%, il CAGR storico da 40,38% a 38,69%. In EU si passa da +37,09% a +33,43% e da 14,63% a 12,41%. Solo 4 panieri su 90 superano i nove requisiti con P nello scenario base, uno TR, tre EU, zero USA. T e I ne superano tre ciascuna. Le metà condividono periodi e strumenti. Con ritardo di due sedute i panieri idonei per P sono zero e il vantaggio nei 22 ordinari di TR scende a 0,05 punti. Negli stress s1 e s2 passano rispettivamente due e un paniere. [Panieri](risultati/stallo_panieri.csv) · [Panieri I](contrasto/panieri.csv)

Eliminando per ciascuna finestra i tre mesi più favorevoli del differenziale P contro Z restano +2,23 punti nei 22 ordinari e +1,80 nel triennio. Sugli 82 mesi il vantaggio cumulato di 30,48 punti diventa −20,93 punti. Gli intervalli simultanei al 95% includono zero sia sui 36 sia sugli 82 mesi. Lo storico è già stato riesaminato molte volte. [Omissioni](risultati/omissioni.csv) · [Bande](risultati/bande_c1_catalogo.csv)

La verifica contabile e quella delle scelte hanno confermato i calcoli sui 4.608 conti distinti. Il walk-forward annidato rispetta la maturazione degli esiti. Questo non costituisce una nuova prova fuori campione. [Contabilità](audit/README.md) · [Stime](revisione/README.md) · [Controllo I](contrasto/scelte_i.csv)

**Direzione successiva.** Confrontare prima della decisione il beneficio netto del nuovo ETF contro quello detenuto a più orizzonti, distinguendo il vantaggio temporaneo da quello persistente. Stimare anche l'incertezza e il costo di uscire e rientrare. Tenere separati recupero del capitale iniziale e recupero dei massimi. Congelare prima una sola regola e rinviare la conferma a nuovi conti completi. Nessuna modifica operativa.
