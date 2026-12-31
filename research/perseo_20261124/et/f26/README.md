# Perseo ETF · F26 · Conviene fissare la scelta prima di eseguire?

31 dicembre 2026 · [Piano antecedente alle simulazioni F26](https://github.com/AM1975MA/Test/blob/c88c08ead6fcd17be66c20178e46ba4c7a82cafe/research/perseo_20261124/et/f26/PIANO.md) · [Replica e dizionario](REPLICA.md) · [Conti](risultati/conti.csv) · [Anni](risultati/anni.csv)

**Fissare la lista attenua la stagnazione su TR. L'apprendimento aggiuntivo non protegge il risultato.** F26-B riproduce le indicazioni già osservate in F25-S. Migliora tutti e quattro i composti degli ordinari rispetto a F23 E originale, ma ottiene un saldo finale superiore solo in c2. La prova principale E peggiora il caso base. Nessuna promozione. F13 Z resta il riferimento del progetto.

## TR · 10.000 € iniziali

Dal 2 gennaio 2020 al 2 novembre 2026, 82 intervalli mensili fino a ottobre 2026. Scenario base c1 con un giorno di Borsa di ritardo, costi e dividendi disponibili inclusi, imposte escluse. Tutte le cifre si riferiscono a simulazioni. Stallo in sedute a partire dalla 63ª consecutiva sotto il massimo storico.

| Conto | Saldo finale | CAGR | Calo massimo | Ordinari | Stallo 2022–24 | Rendimento 2022–24 | Forti ≥10% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Z · F13 | 96.850 € | 39,41% | −23,80% | −5,25% | 319 | +145,90% | 13/13 |
| O · F23 originale | 95.367 € | 39,10% | −23,82% | −2,12% | 366 | +139,24% | 13/13 |
| L · F23 libera | 89.927 € | 37,91% | −30,91% | +41,96% | 296 | +124,92% | 10/13 |
| B · Lista fissata | 94.530 € | 38,92% | −23,86% | +18,34% | 279 | +137,11% | 12/13 |
| D · Persistenza | 75.006 € | 34,29% | −24,15% | −7,25% | 394 | +86,41% | 12/13 |
| **E · Adattiva** | **67.537 €** | **32,25%** | **−24,29%** | **−16,63%** | **477** | **+67,05%** | **12/13** |
| R · Ripiego su B | 86.152 € | 37,04% | −23,77% | +6,40% | 334 | +115,55% | 12/13 |
| X · Accordo dei nomi | 93.739 € | 38,75% | −23,90% | −3,90% | 365 | +135,32% | 13/13 |

In c1 A, B e F coincidono e C e D coincidono su TR. I 22 ordinari sono gennaio 2022 – novembre 2023 senza luglio 2022. I forti sono i 13 mesi dell'intero archivio con almeno +10% in H. Questi insiemi descrivono gli esiti e non entrano nei modelli. Il composto nei forti è +816,39% per O, +719,83% per B e +720,16% per E. Nei 47 mesi residui è +6,33%, −2,56% e −1,23%. Nell'intero periodo O rende +853,67%, B +845,30% ed E +575,37%.

### Perché B riduce lo stallo ma perde sul periodo intero

B conserva il piano originale fino a uno stallo di O, poi consente le sostituzioni di F23 libera avviate durante lo stallo. Il filtro considera la situazione alla vigilia di ciascuna nuova coppia. Una volta decisa la sostituzione si mantiene fino alla fine della coppia. Per lista fissata si intende che gli ETF vengono scelti al primo calendario utile per ogni rinnovo, senza ricalcolare la graduatoria quando cambia il ritardo. Pesi e quantità eseguite continuano a dipendere dal conto.

Nel 2022 B rende −2,73% contro −5,03% di O, nel 2023 +98,07% contro +66,36% e nel 2024 +23,07% contro +51,43%. Il guadagno del biennio 2022–23 sale da +57,98% a +92,67%. Il vantaggio svanisce nel 2024. A settembre B ottiene +3,76%, E +4,80%, O +16,98%. Lo stallo complessivo passa da 539 a 452 sedute con B, l'attesa massima scende da 345 a 197. Aumentano i costi cumulati da 8.021 € su 993 eseguiti a 8.329 € su 1.009. E spende 6.481 € su 946 eseguiti ma opera con un patrimonio mediamente diverso.

Eliminando per entrambi i conti gli ordinari di novembre 2022, aprile e maggio 2023, ossia i tre con maggior vantaggio logaritmico di B, lo scarto passa da +20,46 a −8,12 punti in c1 e da +15,63 a −17,05 in c2. [Concentrazione dei risultati](risultati/omissioni.csv)

## Cinque prove

1. **A · Lista aggiornata.** Su TR 1.841 linee risultano idonee almeno una volta in c1 e 1.617 entrano in una graduatoria con capacità di differenziare gli strumenti. Su 160 ingressi, 54 consentono la graduatoria e 53 cambiano nome. In c2 sono 87 le sostituzioni. Sulle 48 proposte modificate da entrambi, solo 21 ricevono lo stesso nome. La differenza fra osservatori comprende anche i loro stati e modelli. Lo scenario A c2 conclude a 54.692 €, con −11,09% negli ordinari e 367 sedute di stallo nel triennio. [Copertura](risultati/segnale.csv)
2. **B · Lista fissata.** Si usa la lista c1, aggiornando lo stallo del controllo per scenario. In c2 il saldo sale a 82.851 €, gli ordinari a +15,47% e lo stallo scende a 262. Il controllo F lascia fisso anche lo stallo, ottenendo 75.589 €, +20,82% e 263. Le due verifiche TR erano state osservate in F25-S. Non costituiscono nuovi dati. [Decisioni](risultati/decisioni.csv)
3. **C · Rango medio.** A stato e modello correnti fissi si arretrano le finestre degli indicatori di mercato di zero, una e due sedute sui candidati comuni. La prima posizione coincide soltanto in 12 graduatorie su 53. L'intersezione dei decimi alti equivale in media al 21,28% della loro unione. Ordinare per percentile medio favorisce i candidati che restano in alto, senza provare un vantaggio economico.
4. **D · Persistenza.** Il criterio aggiuntivo conferma 52 alternative su 53 prima del filtro di stallo. Nello scenario base c1 ammette tutte e 30 le coppie iniziate in stallo, producendo lo stesso conto di C. A due sedute il risultato cambia segno, 88.824 €, +17,83% negli ordinari, 149 sedute in stallo, 11 forti conservati come O. Restano peggiori il calo massimo totale e il composto dei forti. In c1 D perde rispetto a O.
5. **E · Apprendimento del valore netto.** Il modello valuta B e D rispetto a O dallo stesso saldo iniziale dopo 21 aperture. Richiede oltre 10 punti base previsti in entrambi i ritardi. Su TR ci sono 40 date con modifiche di lista, di cui 24 in stallo in c1. La prima stima disponibile arriva nel marzo 2023. Solo 14 date in stallo sono valutabili. Su tutte e 14 la convalida interna sceglie la media e il modello sceglie D. La previsione media è +113,75 punti base di capitale contro −229,46 effettivi. Tre esiti migliori, nove peggiori, due pari. Anche escludendo il peggiore del settembre 2024 restano −82,25 punti base medi. A due sedute sono disponibili 15 date in stallo, con 11 stime dalla media e 4 da Ridge. Vantaggio medio previsto +147,53 punti base ed effettivo +50,02. I rami si possono sovrapporre e le loro differenze non si sommano. [Rami](risultati/rami.csv) · [Calibrazione](risultati/calibrazione.csv)

## F26-X · Diagnosi successiva

[Indicazioni fissate dopo i primi risultati](https://github.com/AM1975MA/Test/blob/9949706b40eb039388124010f54979c401a6bfce/research/perseo_20261124/et/f26/DIAGNOSI.md). In c1 D indirizza due obiettivi sullo stesso nome per 51 sedute, causando il ritorno alla coppia originale. R usa B solo nei conflitti e guadagna 11.146 € di saldo rispetto a D. In c2 sono 75 le sedute in conflitto e R perde 7.990 € rispetto a D. Il difetto esiste ma la correzione non ha effetto uniforme. X richiede che D e B concordino sul nome. Accoglie 11 sostituzioni su 30 in c1, recupera tutti i mesi forti ma riduce lo stallo di una sola seduta.

Fissando i piani D ed E di c1 e variando solo l'esecuzione e le quantità, i due saldi a due sedute diventano 73.489 € e 67.447 € (J e K). Se si aggiorna anche lo stallo dell'osservatore, si passa a 88.824 € e 81.281 €. Nel caso E, il salto da 67.537 € a 81.281 € si spiega quasi interamente con le diverse date in cui lo stallo autorizza una sostituzione. Questa scomposizione dipende dall'ordine e dai percorsi simulati.

## Sensibilità ai costi e al ritardo

| Scenario TR | O | B | E | Ordinari O / B / E | Stallo 2022–24 O / B / E |
|---|---:|---:|---:|---:|---:|
| Base a una seduta | 95.367 € | 94.530 € | 67.537 € | −2,12% / +18,34% / −16,63% | 366 / 279 / 477 |
| Base a due sedute | 75.086 € | 82.851 € | 81.281 € | −0,16% / +15,47% / +7,11% | 355 / 262 / 299 |
| Stress a una seduta | 49.572 € | 48.751 € | 42.205 € | −10,46% / +10,13% / −14,79% | 447 / 323 / 516 |
| Stress a due sedute | 37.915 € | 36.368 € | 33.974 € | −7,89% / +3,82% / −12,34% | 432 / 414 / 476 |

## Riscontro esterno e decisione

USA c1, B scende da 101.523 $ a 58.930 $, mentre E replica O perché nessuna delle quattro date di stallo valutabili supera la soglia. EU c1, i punteggi non differenziano i candidati e il saldo rimane 22.274 €. Le metà europee sono addestrate separatamente e non hanno tutte lo stesso esito.

Sui 90 panieri c1 E migliora il saldo in 8, resta invariata in 66 e peggiora in 16. Nessuno supera i nove criteri. In c2 migliora in 8 e pareggia in 68, ancora nessun superamento completo. B supera i nove criteri in due metà c1 e due metà c2, solo una in comune. Nessuna delle cinque varianti li supera in tutti e quattro gli scenari sulla stessa metà. [Panieri](risultati/panieri.csv) · [Incroci](risultati/incroci.csv)

Controlli contabili su 4.094 percorsi inclusi i controlli ripetuti e le diagnosi, 7.099.012 saldi e 4.395.444 eseguiti simulati. Conti con piani identici possono condividere lo stesso calcolo. Scarto massimo sotto 0,000000001 unità monetarie. 3.547 ripartenze con controllo invariato su 21 aperture. Sei tagli temporali sui cataloghi per E e per la riproduzione dei conti B ed E a liste fissate. [Verifiche](risultati/verifiche.csv) · [Riscontro](risultati/riscontro.csv)

Le [bande simultanee](risultati/bande.csv) al 95% usano 12.000 ricampionamenti circolari appaiati per famiglia, con blocchi di 3, 6 e 12 mesi. Nessun limite inferiore è positivo. Su TR c1, 82 mesi e blocchi di sei mesi, B meno O vale −1,08 punti base logaritmici medi mensili con banda da −94,04 a +91,89. Le bande coprono A–E per famiglia, non la ricerca storica completa. Le metà sono correlate, lo storico è già stato usato e la negoziabilità sul broker a ciascuna data non è certificata.

**Decisione di ricerca.** Conservare B solo come confronto da osservare su nuovi dati. Evitare di ottimizzare ancora la soglia di stallo o il numero di rilevazioni sugli stessi mesi. Per riaprire la selezione confrontare su date successive la scelta fissata con O, registrando in anticipo gli ETF scelti, la liquidità effettiva e il costo del ritardo. Verificare un eventuale segnale nuovo con data di pubblicazione osservabile prima della decisione. Nessuna operazione di mercato.
