# W10 · Il rendimento che si poteva selezionare

Perseo ETF · 26 dicembre 2026 · Simulazioni dal 2 gennaio 2024 all’apertura del 2 novembre 2026 · 34 mesi

**Su TR il selettore esteso porta 10.000 € a 21.252 €, contro 20.274 € di Ridge 0,1 + UNICA.** Il vantaggio di 2,15 punti di CAGR ha una banda indicativa al 95% da −28,55 a +32,86 punti. Con una seduta di ritardo il selettore scende al 26,06% e il riferimento sale al 33,85%. Conservo Ridge 0,1 + UNICA come riferimento di ricerca. La classifica dei modelli cambia con le condizioni di esecuzione.

## 1 · Il confronto a capitale iniziale identico

Ogni conto esterno parte liquido. I modelli conservano le informazioni precedenti e lo stato virtuale dei segnali. Le posizioni e i blocchi di esecuzione del conto vengono azzerati. Le scelte avvengono alla prima apertura mensile. Il segnale vigente può quindi riguardare ancora il piano del mese precedente. Il calo massimo è misurato tra aperture e può sottostimare le perdite durante la giornata.

| Percorso TR | CAGR | Calo massimo | Saldo finale | Ordini | Stop |
|---|---:|---:|---:|---:|---:|
| Ridge 0,1 + UNICA | 28,33% | −30,18% | 20.274 € | 291 | 50 |
| Selettore locale | 25,37% | −30,16% | 18.979 € | 295 | 48 |
| Selettore esteso | 30,48% | −30,07% | 21.252 € | 247 | 33 |
| UNICA con selezione storica | 59,94% | −25,09% | 37.844 € | 230 | 27 |
| E0414 storica | 85,60% | −26,12% | 57.685 € | 150 | 12 |
| S11 storica | 84,99% | −26,41% | 57.148 € | 116 | 9 |

**Da dove arriva il divario.** E0414 e S11 erano già state studiate su queste date. Mantenendole per tutti i 34 mesi si ottengono risultati elevati. Per capire quale strategia sarebbe stata selezionata mese per mese, ho applicato un vincolo già usato in W06. Una candidata è ammessa solo se il suo massimo calo interno è al più quello del riferimento. Tra le ammesse vince il capitale maggiore.

Da giugno 2025 a luglio 2026 il limite esclude tutte e quattro le strategie storiche per **14 mesi consecutivi** su TR. Per decidere a luglio 2026, E0414 ha già raggiunto 81.548 € nel conto interno al 1° giugno, ma il suo calo è 23,55% contro il limite di 21,22%. Il selettore sceglie Ridge. Nei 34 mesi prende UNICA storica 16 volte, Ridge 0,1 + UNICA 14, Ridge 1 + UNICA una, E0013, E0414 e S11 una volta ciascuna. Cambiare oggi la soglia per includerle introdurrebbe una nuova scelta sullo stesso campione.

## 2 · Esecuzione e liquidità su TR

| CAGR simulato | Ridge + UNICA | Esteso | E0414 storica | S11 storica |
|---|---:|---:|---:|---:|
| Frazioni e prezzi rettificati W09, ripartenza | 30,83% | 32,59% | 92,79% | 91,98% |
| Frazioni e prezzi nominali | 30,38% | 32,29% | 91,42% | 90,57% |
| Base, quote intere | 28,33% | 30,48% | 85,60% | 84,99% |
| Quantità fissate alla vigilia | 28,33% | 30,71% | 85,47% | 84,70% |
| Una seduta di ritardo | 33,85% | 26,06% | 63,85% | 66,75% |
| Due sedute di ritardo | 22,00% | 15,25% | 48,39% | 52,97% |
| Attrito di 30 pb per lato | 23,27% | 24,85% | 77,91% | 77,60% |
| Slittamento di 50 pb sugli stop | 25,86% | 28,44% | 83,72% | 83,02% |
| Tetto dell’1% sugli acquisti | 13,07% | 10,45% | 67,74% | 69,18% |
| Stress combinato | 8,60% | 0,82% | 43,32% | 47,19% |

**Condizioni.** La base TR usa prezzi nominali Xetra, dividendi lordi separati senza reinvestimento, quote intere arrotondate per difetto, capitale obiettivo al 95% prima delle spese, 1 € per eseguito, 15 punti base per lato comprensivi dello spread ipotizzato e altri 10 pb sugli stop. Il costo variabile è un’ipotesi. Le frazioni usano tutto il capitale e nessuno slittamento supplementare. Il confronto con W09 risente anche della partenza liquida. Nessuna imposta simulata. Saldo a prezzi di apertura, senza liquidazione finale.

La prova aggiuntiva fissa le quantità all’ultima chiusura valida. Nessun ribilanciamento dei dieci conti supplementari è stato rinviato. L’ipotesi di essere serviti all’apertura rimane. Il ritardo sposta segnali e bersagli, mentre lo stop resta attivo nella seduta di esecuzione. Il tetto dell’1% della mediana dei volumi delle 20 sedute precedenti vale solo come stress sugli acquisti. Le vendite sono integrali. Lo stress combinato aggiunge al tetto una seduta di ritardo, 30 pb per lato e 50 pb sugli stop. I contributi interagiscono.

**Il limite dei volumi.** Per E0414 e S11, in tre giornate ciascuna la quantità simulata supera tutto il volume Xetra del titolo. Per E0414 il 2 luglio 2026 l’acquisto è 2.294 quote a fronte di 360 scambiate. Il 30 ottobre lo stop vende 7.443 quote a fronte di 4.365. Anche il riferimento ha tre superamenti e una vendita senza volume positivo. L’esteso non supera il totale giornaliero, ma in 46 casi su 236 supera il 5%. Il confronto a posteriori resta fuori dai segnali. I volumi Xetra non misurano la profondità disponibile sul broker. Mancano quotazioni denaro e lettera con orari ed eseguiti TR reali. Lo stress combinato non è una stima del caso più probabile.

[Trade Republic Italia · costi di esecuzione](https://support.traderepublic.com/it-it/784-Are-there-commissions-for-order-execution) · [Modalità di esecuzione](https://support.traderepublic.com/it-it/925). Le condizioni pubblicate non dimostrano quale prezzo fosse accessibile su ciascuna data storica.

## 3 · Quanto regge il vantaggio

| Area | CAGR Ridge | CAGR locale | CAGR esteso | Esteso meno Ridge | Banda simultanea 95%, punti | Calo Ridge / esteso |
|---|---:|---:|---:|---:|---:|---:|
| TR | 28,33% | 25,37% | 30,48% | +2,15 | −28,55 / +32,86 | −30,18% / −30,07% |
| USA | 9,56% | 9,56% | 33,72% | +24,16 | −18,10 / +66,42 | −17,86% / −24,02% |
| EU | 21,87% | 22,43% | 22,43% | +0,55 | −1,84 / +2,95 | −13,51% / −13,51% |

USA ed EU usano le serie rettificate W09 senza Q e quote intere come approssimazione. I conti sono separati in valuta locale. In EU il limite di calo esclude sempre i quattro percorsi storici. Negli USA il maggior rendimento coincide con un calo esterno peggiore di 6,16 punti.

| Rendimenti TR di periodo | 2024 | 2025 | Gen–ott 2026 | CAGR azzerando i tre migliori mesi di ciascuno |
|---|---:|---:|---:|---:|
| Ridge 0,1 + UNICA | 20,46% | 22,34% | 37,57% | 1,76% |
| Esteso | 54,70% | 2,91% | 33,50% | −0,43% |
| E0414 storica | 66,59% | 59,73% | 116,79% | 46,29% |
| S11 storica | 65,66% | 56,33% | 120,67% | 43,47% |

Un secondo controllo azzera per entrambi i conti gli stessi tre mesi più favorevoli all’esteso rispetto al riferimento, novembre e dicembre 2024 e agosto 2026. Il differenziale annuo passa a **−13,59 punti**. I due esercizi conservano la durata del campione e non simulano nuove decisioni.

Le bande usano 10.000 ricampionamenti appaiati a blocchi circolari di sei mesi, con gli stessi mesi per mercati e strategie. Uso il 95° percentile del massimo scarto assoluto standardizzato rispetto alle differenze osservate sui sei confronti. L’identità locale USA ha dispersione nulla. Le bande descrivono l’incertezza delle traiettorie osservate, senza rifare la selezione a ogni estrazione. I 34 mesi contengono meno di sei blocchi disgiunti. Non correggono tutta la ricerca pregressa.

## 4 · Controlli temporali e limiti

**Universo.** Ricostruiti 3.005 record di classificazione TR, 2.083 chiavi dei cataloghi e 23.877.880 celle delle serie di apertura, massimo, minimo, chiusura e volume, comprese le assenze. Riscontro con le integrazioni U109 e senza le 112 rettifiche Q. Il numero di ETF TR con una chiusura valida alla vigilia cresce da 790 a 1.773 tra gennaio 2020 e ottobre 2026. Richiedendo anche 50 presenze su 63 e 126 sedute di anzianità si passa da 587 a 1.605. Se una coppia non supera il controllo alla formazione, lo stress la lascia liquida fino al piano successivo. Sui 34 mesi i CAGR dei confronti principali rimangono invariati. Il catalogo TR utilizzato fu consultato il 3 dicembre 2026, dopo l’ultima valorizzazione. Restano possibili esclusioni retrospettive di ETF cessati e mancano le abilitazioni storiche del broker.

**Walk-forward annidato.** Ogni mercato confronta tre penalità Ridge, 0,1, 0,01 e 1, con UNICA, E0013 ed E0414. L’esteso aggiunge le quattro strategie storiche di W09. Addestramento Ridge mensile su esiti a 21 sedute, almeno 12 origini mature, separazione minima effettiva 17 sedute, controllo su prefissi e futuro modificato. Ricalcolate le previsioni S11 trimestrali sui tre mercati con scadenze controllate. Prima del 2024 S11 opera senza tali previsioni. I conti interni iniziano ad aprile 2022 e si fermano alla prima apertura del mese precedente a quello deciso. Il conto esterno resta continuo ai cambi di strategia. La verifica indipendente conferma 204 scelte da 1.326 valutazioni interne e 435 conti esterni con 78.352 movimenti. La selezione è annidata tra le 13 configurazioni dichiarate. Non si può riprodurre alla cieca la ricerca che le ha generate.

**Dipendenze.** Il rientro graduale dopo uno stop usa anche la coppia F7 storica. Ricalcolandolo sulla coppia di ciascun ranking locale cambia una scelta USA su 204, nessuna TR o EU. Restano condizionati l’universo, i metadati, alcune graduatorie e passaggi U47 ricostruiti per protocollo. Le date dei controlli riducono il rischio di usare esiti futuri nei calcoli. La disponibilità originaria di tutte le fonti resta aperta.

## 5 · Decisione e replica

Mantenere Ridge 0,1 + UNICA come riferimento. E0414 e S11 restano in ricerca. Per valutare la tenuta operativa servono liste datate con strumenti cessati, quotazioni ed eseguiti della sede effettiva e un periodo successivo con regole bloccate. Il prossimo controllo utile è confrontare i segnali congelati con prezzi denaro e lettera osservati agli orari previsti, documentando anche ordini parziali o mancati.

Ripristinare W09 con i 39 archivi indicati in W09/fonti.sha256, poi collocare Perseo_EQ17_dati.zip in supplementi/ETF e la cartella W10 nella stessa radice. Eseguire `bash W10/replica.sh` dopo la replica W09. La procedura controlla le impronte dei file aggiuntivi. Due esecuzioni da copie distinte di W09 coincidono su 49 file di risultati, confrontati dopo decompressione per i CSV gzip. Include gli script per i controlli, mentre l’archivio privato conserva coppie, scelte, punteggi, ordini e curve giornaliere. In conti.csv e nei file interni DD è espresso come perdita positiva, rispettivamente in percentuale e frazione. In costi sono inclusi ticket e attrito per lato. Lo slittamento entra nel prezzo. R10, R01 e R100 indicano penalità di 0,1, 0,01 e 1. H indica la filiera storica. I dettagli sono in universi.md, conto.md e revisione.md.

[Piano iniziale](https://github.com/AM1975MA/Test/blob/2816b3bfc95fb9ecfa68a7fc506704289a467076/research/perseo_20261124/et/w10/PIANO.md) · [Diagnosi](https://github.com/AM1975MA/Test/blob/f5217491e2a00dc30776f0b3b539fed534e9ea9a/research/perseo_20261124/et/w10/DIAGNOSI.md) · [W09](https://github.com/AM1975MA/Test/blob/a6b29150fb194ce9f83e257ce3e388c43eba08b8/research/perseo_20261124/et/w09/README.md)
