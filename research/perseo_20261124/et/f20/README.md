# F20 · Il modello sa quando astenersi?

30 dicembre 2026 · Chat Perseo «ottimo procedi» dopo F19 · [Piano prima della prova](https://github.com/AM1975MA/Test/blob/2855abd4d9787f121543e4b6171c857d1782908c/research/perseo_20261124/et/f20/PIANO.md) · [Convenzione numerica](PRECISIONE.md) · [Quadro](risultati/quadro.csv) · [Replica](REPLICA.md).

**Mantenere F13 Z come riferimento e F17 g in osservazione.** F20 P recupera tutti e 13 i mesi forti sul catalogo TR nello scenario base. Migliora il rendimento dei 22 ordinari rispetto a Z di 3,91 punti e riduce i costi. Rimangono due limiti decisivi. Quasi tutto il recupero nei 22 si concentra in aprile 2022 e il rendimento annuo composto sull’intera storia resta inferiore a Z di 1,86 punti. Il metodo di selezione dei rinvii richiede ulteriore verifica.

## Il confronto principale su Trade Republic

Diecimila euro iniziali diventano 88.340 € con F20 P, contro 96.850 € con Z e 79.122 € con F19 P. Le lettere a e p indicano le due regole di F19 senza e con il filtro g. Il CAGR e il calo massimo coprono tutti gli 82 mesi. La spesa normalizzata somma le commissioni mensili divise per il capitale all’inizio di ciascun mese. Sono simulazioni, imposte escluse.

| TR c1 | 22 ordinari | 44 ordinari | 23 continui | Fattore forti / Z | ≥10% su 13 | CAGR | Calo max | Costi 22 | Eseguiti |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Z | −5,25% | +6,08% | +4,99% | 100,000% | 13 | +39,41% | −23,80% | 8,22% | 1.082 |
| g | −5,17% | +6,16% | +5,07% | 100,835% | 13 | +39,54% | −23,78% | 8,05% | 1.038 |
| a | +1,02% | +14,05% | +11,92% | 100,085% | 12 | +35,49% | −26,35% | 7,13% | 990 |
| p | +0,93% | +13,94% | +11,83% | 99,978% | 12 | +35,35% | −26,35% | 7,05% | 960 |
| B | −0,11% | +11,83% | +10,69% | 100,262% | 13 | +37,57% | −23,67% | 7,17% | 1.021 |
| E | −2,93% | +8,67% | +7,56% | 100,121% | 13 | +37,49% | −23,69% | 7,67% | 1.050 |
| L | −3,78% | +7,72% | +6,62% | 100,116% | 13 | +36,94% | −23,77% | 7,63% | 1.045 |
| V | −1,42% | +10,36% | +9,22% | 100,220% | 13 | +37,42% | −23,69% | 7,62% | 1.054 |
| P | −1,33% | +10,46% | +9,32% | 100,949% | 13 | +37,55% | −23,68% | 7,51% | 1.013 |

Nella finestra da gennaio 2022 a novembre 2023 H ha un mese sopra il 10%, luglio 2022. Tolto quel mese soltanto a consuntivo rimangono i 22 ordinari. Nei 23 consecutivi Z realizza +4,99%, F19 P +11,83% e F20 P +9,32%. L’altra finestra comprende i 44 mesi ordinari sui primi 47 da gennaio 2020 a novembre 2023. Nei 22 F20 P supera Z 11 volte. Il vantaggio composto di 3,91 punti comprende 3,21 da posizioni e proventi, 0,70 da commissioni e meno di 0,01 da prezzi di esecuzione. Le spese dirette passano da 1.234 a 1.169 € nella finestra, su capitali differenti. [Attribuzione](risultati/attribuzione.csv) · [Contributi dei mesi](risultati/mesi_attribuiti.csv).

Il vantaggio scende a +0,03 punti togliendo aprile 2022, il mese di massimo vantaggio logaritmico. Togliendo anche settembre 2022 e maggio 2023 diventa −0,74. Nei 44 i valori sono +4,38, +0,03 e −0,82. Le sedute trascorse almeno 63 sedute sotto il massimo prima del 2024 passano da 342 a 341, con pausa complessiva massima da 497 a 496 giorni. La stagnazione resta quindi quasi invariata. [Un mese escluso](risultati/dipendenza.csv) · [Tre mesi esclusi](audit/omissioni.csv).

Sui 13 mesi forti fissati da H, il rendimento composto passa da +803,19% con Z a +811,76% con P. Il fattore di capitale è il 100,95% di Z. Togliendo aprile 2026, il mese più favorevole al divario sui forti, rimangono 1,79 punti composti di vantaggio. Sul conto continuo dal 2024 si passa invece da +317,52% di Z a +265,65% di P. Escludendo tutto il 2026 il CAGR è 33,27% con P e 32,86% con Z. [Anni separati](risultati/annuali.csv) · [Mesi base](risultati/mensili_c1.csv).

## Le cinque verifiche

1. **Astensione.** B accetta un rinvio proposto dal modello F19 soltanto quando il vantaggio netto previsto supera sia zero sia la media storica per la durata scelta. Sulle stesse 66 opportunità interne TR c1 con previsione disponibile scende da 60 a 20 rinvii. Nel conto continuo i 22 mesi arrivano a −0,11%, il risultato più vicino allo zero tra le varianti F20. B supera tutti i criteri rispetto a Z in un solo paniere TR su 30.
2. **Errore recente.** E usa gli ultimi 12 errori interni conclusi, almeno 8, corregge la previsione riducendo la correzione verso zero e chiede un margine pari a un quarto dell’errore quadratico medio in radice. Accetta solo sei rinvii sulle opportunità comuni. Due migliorano il patrimonio a dieci aperture e quattro lo peggiorano. Nei 22 il conto scende a −2,93%. Il filtro elimina anche opportunità favorevoli.
3. **Velocità di apprendimento.** L sceglie ogni mese il modello F19 oppure una Ridge con emivita di 252 o 63 sedute, misurando gli errori precedenti con emivita di 126. Nelle 58 occasioni TR c1 con selezione disponibile il modello più lento viene scelto 33 volte, il più veloce 23, F19 due. L’errore sulle tre durate sale a 232 punti base contro 214 della semplice media storica e 228 di F19. Dopo la correzione raggiunge 236. Il conto realizza −3,78% nei 22. [Errori](risultati/apprendimento.csv) · [Panieri](risultati/errori_panieri.csv) · [Scelte mensili](risultati/sequenza.csv).
4. **Accelerazioni.** V dà precedenza al nuovo ETF in accelerazione più rapida e riconsidera le durate ammissibili se accelera il detenuto. Le accelerazioni richiedono un +10% in 21 sedute e velocità positiva nelle ultime cinque superiore al ritmo precedente misurato sull’intera finestra. Su TR c1 V cambia una sola delle 58 scelte comuni rispetto a L. Nei 22 il conto passa da −3,78% a −1,42%. Tutte le varianti F20 mantengono le 13 soglie su TR c1. Sarebbe improprio attribuire l’intero recupero dei forti alla sola protezione.
5. **Conto e casualità.** P aggiunge a V il filtro g sui piccoli acquisti. Rispetto a V riduce gli eseguiti da 1.054 a 1.013. Rispetto a F19 P i rinvii effettivamente decisi nel conto lungo TR c1 passano da 61 a 11 su 79 occasioni. Tre attese di una seduta, quattro di tre, quattro di cinque. Due si interrompono prima. Il totale è di 32 sedute. [Attese](risultati/attese.csv) · [Passaggi tra regole](risultati/fattori.csv).

### La scelta del giorno aggiunge valore?

La seguente tabella riporta il vantaggio medio netto a dieci aperture, in punti base per occasione, contro il cambio immediato con g. Si riparte dallo stesso saldo prima dell’asta e si cambia solo il primo intervento. Le date iniziali senza stima restano ferme. La media casuale conserva il numero di rinvii di ogni durata entro ciascun anno. La colonna Scelta misura P meno la media casuale. La probabilità unilaterale è descrittiva e deriva da 10.000 permutazioni. I percorsi si possono sovrapporre. Queste differenze non si sommano come se costituissero un nuovo conto continuo.

| Mercato | Eventi | Rinvii | Utili | Dannosi | P | Casuale | Scelta | p descrittiva |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TR | 79 | 11 | 4 | 7 | −11,81 | −1,94 | −9,86 | 0,842 |
| USA | 78 | 19 | 9 | 10 | −7,61 | 14,76 | −22,37 | 0,940 |
| EU | 80 | 6 | 3 | 3 | 3,74 | 4,31 | −0,57 | 0,579 |

Su TR il risultato rispetto alla media casuale è +8,31 punti base per occasione nei 22 e −29,32 dal 2024. Limitandosi alle origini distanti almeno dieci sedute sul periodo intero, la differenza rimane negativa a −10,52 punti base. Anche permettendo di riassegnare le attese agli zeri di avvio, sull’intera serie senza distanziamento la differenza è −9,72 punti base. [Decisioni](risultati/decisioni.csv) · [Metà](risultati/decisioni_panieri.csv) · [Ricalcolo indipendente](revisione/casuale.csv).

## Perché il modello sbaglia

Su TR c1, nelle otto occasioni di rinvio selezionate sul percorso comune Z, il guadagno medio corretto previsto è +132 punti base, contro −116 realizzati. Le sole due scelte utili sono antecedenti al 2024. Sulle quattro successive il modello prevede +144 punti base in media, mentre il risultato è −340. La stessa misura negli USA, sull’intero campione utile, è +164 previsti e −32 realizzati su 19 rinvii. In EU è +66 e +52 su sei. La selezione del massimo tra stime rumorose è una possibile fonte di ottimismo. I dati non consentono di attribuirle l’intero errore. [Calibrazione sui cataloghi](risultati/calibrazione.csv) · [Sui panieri](risultati/calibrazione_panieri.csv).

**Giugno 2026.** Il 3 giugno sul conto TR c1 la riduzione proposta interessa quasi nove decimi del patrimonio. P attende tre sedute. L’ETF in uscita perde il 15,79% fra le aperture e quello in ingresso il 9,26%. Le aperture sono presenti nel pannello e nessuna delle tre soglie giornaliere di stop viene toccata. Gli stop si aggiornano rispetto alla chiusura precedente. La perdita cumulata su più sedute può così essere superiore a quella tollerata in una singola seduta. A dieci aperture il rinvio di tre sedute costa 11,42 punti del patrimonio di vigilia rispetto al cambio immediato con g. Il confronto a una seduta costa 0,46 punti e quello a cinque 6,47 punti. Nel mese intero P registra −4,35% contro +7,72% di Z. [Controllo](risultati/episodio.csv).

Per capire la diffusione del caso, dopo averlo osservato si sono distinti i rinvii delle riduzioni superiori alla metà del capitale. Nei 30 panieri TR c1 i 165 rinvii di maggiore importo costano in media 62,65 punti base per evento contro un guadagno di 1,93 sui 269 restanti. Undici dei dodici episodi con una penalità superiore al 5% riguardano il gruppo di importo maggiore. Senza giugno 2026 la sua media passa a +2,23 punti base. Escludendo l’intero 2026 scende a −16,05. Le coppie di metà condividono mercati ed eventi. La concentrazione va testata prima di inserirla come filtro. [Importi e sensibilità](risultati/dimensione.csv).

## Mercati e ritardo

| Mercato | Mesi | Z ordinari | P ordinari | Z CAGR | P CAGR | Fattore P/Z | P ≥10% | Δ costi 82 pp | vs Z | vs g |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TR c1 | 22 | −5,25% | −1,33% | +39,41% | +37,55% | 100,95% | 13/13 | −0,89 | 9 | 9 |
| TR c2 | 22 | +0,04% | +5,45% | +34,78% | +34,87% | 97,35% | 11/13 | −0,77 | 9 | 9 |
| TR s1 | 22 | −11,02% | −8,64% | +26,85% | +24,74% | 100,52% | 10/13 | −1,30 | 8 | 7 |
| TR s2 | 22 | −8,67% | −6,66% | +21,68% | +21,48% | 97,47% | 8/13 | −1,69 | 8 | 7 |
| USA c1 | 23 | +34,15% | +30,75% | +40,38% | +39,37% | 95,77% | 8/10 | −0,52 | 3 | 3 |
| USA c2 | 23 | +31,17% | +44,27% | +36,19% | +37,32% | 96,05% | 9/10 | −0,67 | 8 | 8 |
| USA s1 | 23 | +22,61% | +21,87% | +33,77% | +33,19% | 95,82% | 8/10 | −0,90 | 5 | 5 |
| USA s2 | 23 | +19,36% | +33,86% | +29,37% | +30,84% | 96,20% | 8/10 | −1,09 | 8 | 8 |
| EU c1 | 20 | −8,05% | −7,87% | +14,63% | +15,11% | 99,87% | 4/6 | −0,34 | 9 | 6 |
| EU c2 | 20 | −8,67% | −8,61% | +16,48% | +16,30% | 99,25% | 4/6 | −0,35 | 8 | 5 |
| EU s1 | 20 | −13,88% | −13,89% | +7,18% | +7,41% | 99,90% | 2/6 | −0,40 | 7 | 6 |
| EU s2 | 20 | −15,80% | −16,01% | +9,17% | +8,93% | 98,56% | 2/6 | −0,26 | 5 | 3 |

c1 e c2 prevedono un ritardo di una e due sedute. Capienza 10%, 15 punti base per lato, altri 10 per gli stop e costo fisso di un’unità monetaria. Gli stress s1 e s2 riducono la capienza all’1% con 30 e 50 punti base rispettivamente, stesso fisso. I capitali iniziali sono 10.000 € per TR ed EU e 10.000 $ per USA. Le due colonne finali riportano il numero di criteri superati su dieci. In TR, c1 manca il CAGR, c2 il fattore dei mesi forti. In c2 i 22 ordinari arrivano a +5,45% ma si conserva solo il 97,35% del fattore composto di Z. [Due sedute](risultati/mensili_c2.csv) · [Stress s1](risultati/mensili_s1.csv) · [Stress s2](risultati/mensili_s2.csv).

Negli USA P passa da +34,15% di Z a +30,75% sui 23 ordinari e perde una soglia sui rialzi. Nell’EU recupera 0,18 punti sui 20 ordinari, con lo stesso risultato di g. Il CAGR europeo è favorevole a P sul periodo intero, 15,11% contro 14,63% di Z. Escludendo il 2026 la differenza cambia segno, 14,16% contro 14,21%.

## Tenuta sui 90 panieri

| Confronto | Ordinari migliori | Forti salvi | Entrambi | Costi ridotti | 10 su 10 | Δ mediana ordinari | Δ mediana CAGR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| c1 vs Z | 62 | 36 | 26 | 90 | 16 | 0,37 | 0,14 |
| c1 vs g | 43 | 42 | 16 | 57 | 9 | 0,00 | 0,00 |
| c2 vs Z | 45 | 19 | 7 | 88 | 1 | −0,01 | −0,26 |
| c2 vs g | 33 | 37 | 7 | 49 | 3 | 0,00 | −0,29 |
| s1 vs Z | 59 | 33 | 17 | 89 | 10 | 0,26 | 0,01 |
| s1 vs g | 38 | 41 | 11 | 57 | 2 | 0,00 | −0,05 |
| s2 vs Z | 45 | 25 | 10 | 86 | 5 | −0,00 | −0,20 |
| s2 vs g | 31 | 36 | 6 | 49 | 1 | 0,00 | −0,20 |

Le prime cinque misure sono conteggi su 90 e le ultime due sono differenze mediane in punti percentuali. Si richiede un miglioramento su entrambe le finestre ordinarie, conservazione del numero e del fattore composto dei rialzi, CAGR e calo massimo almeno equivalenti, nessun incremento dei giorni di pausa e stallo prima del 2024, costi normalizzati inferiori sulla finestra breve e su 82 mesi. L’etichetta Entrambi combina il miglioramento sulla finestra breve con i due requisiti dei rialzi.

In c1 i casi che superano tutte le condizioni contro Z sono 4/30 in TR, 0/30 negli USA e 12/30 in EU. Su TR la mediana del miglioramento nei mesi ordinari recenti vale +0,74 punti ma quella della variazione di CAGR è −0,64 punti. I due obiettivi principali sono raggiunti in 8 panieri TR. Nei 90 panieri P raggiunge entrambi gli obiettivi in 26 casi rispetto ai 14 di F19 P e ai 38 di g. Tutti i criteri sono raggiunti da P in 16 casi, da F19 P in 6 e da g in 20. Con due sedute di ritardo P scende a un solo caso completo. Le 15 coppie di metà per area condividono date e strumenti. [Per area](risultati/panieri.csv) · [Totali](risultati/panieri90.csv).

### Incertezza sui 22 ordinari TR

Media mensile della differenza dei logaritmi dei fattori di rendimento fra P e Z in c1, moltiplicata per 100. Bande simultanee al 95% da 10.000 ricampionamenti appaiati per blocchi circolari di mesi e 60 confronti nella stessa finestra e scenario.

| Blocco | Media | Limite inf. | Limite sup. | p corretta |
| --- | ---: | ---: | ---: | ---: |
| 3 | 0,184 | −0,347 | 0,715 | 0,9718 |
| 6 | 0,184 | −0,305 | 0,673 | 0,9518 |
| 12 | 0,184 | −0,204 | 0,572 | 0,8672 |

[Bande del catalogo](risultati/bande_c1_catalogo.csv) · [Medie delle metà](risultati/bande_c1_media30.csv). I tre intervalli comprendono lo zero, sia per TR completo sia per la media dei suoi 30 panieri. Il vantaggio sugli ordinari brevi rimane inconcludente dopo i confronti multipli. Queste bande non correggono la scelta delle ipotesi tra versioni successive.

## Controlli e ripresa

Walk-forward annidato, con dati del singolo mercato fino alla vigilia del piano e patrimonio di vigilia prima dell’asta. Le date forti sono identificate a consuntivo con H. Ogni aggiornamento mensile usa solo esiti conclusi da almeno cinque sedute. Le previsioni interne provengono dal percorso congelato Z con un solo cambiamento per ramo. Le misure di controllo restano separate dal conto esterno. Le prove sono state ripetute con tagli ai mesi 36, 48 e 72.

[Controllo dei conti](audit/README.md) su 2.688 percorsi con 4.575.620 saldi e 2.869.031 eseguiti. Massimo scarto 7,28e-11 unità monetarie. Gli stop hanno prodotto 1.154 eseguiti nelle giornate di attesa. Il collaudo ha intercettato 126 anomalie inserite. [Revisione separata](revisione/README.md) su 15.249 episodi interni, 13.004 previsioni e 147.718 decisioni esterne. Su 28.988 opportunità di P, 28.974 permettono dieci aperture di valutazione e 28.008 sono direttamente confrontabili col conto continuo. I casi incompleti restano nei conti, esclusi solo dal confronto di esito.

La fonte resta lo storico di F19, con ultimo saldo il 2 novembre 2026. I limiti dei cataloghi ricostruiti, dei prezzi imputati, dei cambi di mandato e dei volumi restano aperti. Il ramo Alfy è separato. Le sue varianti sperimentali non entrano nella strategia. La verifica su mesi nuovi resta da fare. Questo è un confronto storico ripetuto e il controllo separato del software non costituisce conferma su dati indipendenti.

**Prossimo test suggerito.** Prima di ottimizzare altre soglie, verificare il costo di trattenere una posizione molto concentrata. Confrontare in anticipo il cambio immediato, il rinvio di una sola seduta e la vendita parziale. Valutare perdita cumulata e accelerazione del candidato, con controlli senza i mesi estremi, misurando il costo delle protezioni anche sui grandi rialzi. Conservare separati Z, g e la prova F20.

Archivio privato Perseo_F20.zip, grafico Perseo_F20_log.png e rapporto interattivo Perseo_F20.html nella cartella ETF. [Impronte](privati.sha256).
