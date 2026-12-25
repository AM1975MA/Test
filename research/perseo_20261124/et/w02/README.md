# W02 · Quanto del 33% dipende dalla scelta degli ETF?

25 dicembre 2026 · Perseo ETF · Chat «W02 su tutti e 6 i punti». [Piano depositato prima dei calcoli](https://github.com/AM1975MA/Test/blob/2cd5875e3f0030460e0b4ca64040839c46e32075/research/perseo_20261124/et/w02/PIANO.md) · W01 ed ET208 erano già conosciuti.

**Decisione.** Il 33,00% si ricostruisce con le scelte storiche di U109. Non emerge una quota positiva di quel rendimento che si possa attribuire con sicurezza al nuovo selettore e riprodurre su Trade Republic. Con 10.000 € il nuovo ranking mensile con U-A arriva a 15.296 € in 55 mesi, con un calo massimo del 33,63%. I due test hanno durate e informazioni diverse. Il rapporto fra i loro CAGR non misura la quota replicabile.

## 1. Come si formavano le coppie U109

C indica il percorso storico che usa le priorità U109. A è la precedente ricostruzione autonoma di W01. N indica il nuovo selettore W02, che ogni mese sceglie i due ETF dai prezzi passati del proprio mercato. Per valutare N non si usano coppie, revisioni, gruppi o risultati di C e A.

| Archivio | Righe U76 | Rinnovi | Revisioni | Piani ricostruiti | Ordini U44 verificati |
|---|---:|---:|---:|---:|---:|
| TR | 151.372 | 82 | 23 | 105/105 | 609 |
| USA | 12.218 | 82 | 0 | 82/82 | 667 |
| EU | 13.530 | 82 | 0 | 82/82 | 489 |

Prima del filtro F7, dalle posizioni U90 e dalle informazioni regionali archiviate tornano date, ordine e nomi di tutte le 269 coppie utilizzate. Il controllo interrotto a giugno 2024 riproduce 71 piani TR, 54 USA e 54 EU. Il 2 novembre 2026 serve unicamente alla valorizzazione finale. Escluso il piano EU di quella data.

Su TR le graduatorie U76, i gruppi e i vincoli di famiglia alimentano la selezione regionale U91. U108 considera le posizioni U90 per valore e i rappresentanti ammessi. U109 valuta anche i nuovi acquisti durante il mese. Per USA ed EU si ricostruiscono le sostituzioni regionali usando le finestre storiche previste dalla procedura. I 1.765 ordini U44 fino al 30 giugno 2026 quadrano con le variazioni di posizione. Questa verifica riguarda la contabilità delle operazioni.

**Dove finisce la replica indipendente.** Su TR, rigenerando anche i 659 movimenti U90, inclusi 51 stop, e conservando la precisione del CSV, tornano 105 coppie e 104 ordinamenti. Il 6 agosto 2024 due valori sono quasi identici. A piena precisione tornano 104 coppie e 95 ordinamenti. L'11 febbraio 2025 cambia anche un nome. Rimangono da provare la generazione originale delle previsioni U44, le versioni contemporanee dei punteggi U76, i gruppi e l'universo disponibile giorno per giorno. La ricostruzione integrale a partire dai dati grezzi resta aperta.

## 2. Quando erano disponibili i dati

Le 177.120 righe U76, riordinate usando punteggi e ammissibilità archiviati, danno zero differenze. Le date disponibili per i punteggi locali e USA precedono la formazione. Per U75 TR anche il termine della stima, ove presente, precede la decisione. In cinque rinnovi TR la chiusura USA del 31 dicembre segue quella locale del 30. La formazione cade il 2 gennaio 2020, 4 gennaio 2021, 3 gennaio 2022, 2 gennaio 2025 e 2 gennaio 2026. Gli ordini seguono rispettivamente il 3, 5, 4, 3 e 5 gennaio. La sequenza per data è compatibile con l'uso del dato. Mancano orari verificabili di pubblicazione e versioni originarie.

**Prova sul futuro.** Ricalcolando le 330 decisioni e verifiche del periodo comune con matrici di chiusure fisicamente troncate alla vigilia, non cambia alcun punteggio, scelta, finestra interna o esito ammesso. Altri 60 test, metà con valori futuri casuali, confermano i prefissi campionati. Una soluzione indipendente con minimi quadrati aumentati e correlazioni Spearman riproduce penalità e coppie. Non è emerso uso del futuro nel ranking W02. I controlli non possono rilevare correzioni già incorporate alla fonte o fondi scomparsi dal catalogo.

**Qualità dei prezzi.** Nove sedute hanno meno del 60% della copertura mediana delle 20 sedute precedenti. Nessuna è l'ultima chiusura usata da N nel periodo comune. Restano possibili effetti sulle finestre più lunghe. Con dieci o meno esiti validi sono esclusi dalla stima i gruppi TR del 4 dicembre 2023 ed EU del 2 giugno 2020 e 4 dicembre 2023. I rendimenti dei conti di quei mesi restano inclusi. Dal 4 al 6 dicembre 2023 il pannello corretto TR ha solo 13–23 chiusure al giorno, mentre le barre nominali distinte offrono 1.562–1.571 aperture osservate. Tutti gli ordini TR confrontati con LEAN hanno un'osservazione nominale.

## 3. Quanto contano le 23 revisioni TR

Su 29 proposte di modifica, 6 vengono respinte. La simulazione U-A parte da 10.000 € il 2 gennaio 2020 e copre 82 mesi. I risultati sotto sono storici e dipendono dagli ingressi archiviati.

| Percorso U-A | CAGR | Calo massimo | Capitale finale |
|---|---:|---:|---:|
| C con 23 revisioni e F7 | 33,00% | 26,02% | 70.193 € |
| C mensile con F7 | 24,66% | 30,33% | 45.099 € |
| C con 23 revisioni prima di F7 | 30,87% | 29,63% | 62.870 € |

Il contributo congiunto delle revisioni è **+8,34 punti annui**. La banda simultanea al 95% da −2,06 a +18,74 include zero. Il contributo di F7 con revisioni è +2,13 punti, con banda da −5,56 a +9,82. Con pesi obiettivo uguali e senza stop le revisioni portano il CAGR TR dal 20,82% al 24,37%.

Togliendo una revisione per volta, 15 aiutano e 8 penalizzano. I contributi maggiori sono dell'11 settembre 2024 (+2,65 punti), 9 dicembre 2022 (+1,65) e 4 gennaio 2024 (+1,12). Togliendole insieme il CAGR scende al 27,67%. Gli effetti interagiscono attraverso cassa, stop e posizioni. Le tre date sono scelte a posteriori per diagnosi. Azzerando invece i tre mesi più redditizi dell'intero percorso C il CAGR diventa 18,23%.

## 4. Quanto conta la scelta dei nomi

Sono fissati calendario mensile, obiettivo 50/50, regole di cassa, costi e assenza di protezioni. Le percentuali indicano CAGR sui medesimi 82 mesi. L'ultima colonna conta i mesi senza alcun ETF in comune prima di F7.

| Mercato | C prima di F7 | A prima di F7 | Differenza | C dopo F7 | A dopo F7 | Nessun nome comune |
|---|---:|---:|---:|---:|---:|---:|
| TR | 21,45% | 6,89% | +14,56 pp | 20,82% | 6,89% | 65/82 |
| USA | 34,75% | 8,87% | +25,88 pp | 34,75% | 7,80% | 53/82 |
| EU | 19,27% | 9,77% | +9,50 pp | 19,27% | 9,77% | 66/82 |

Su TR le coppie coincidono per intero in zero mesi e per un nome in 17. Una differenza importante precede quindi F7 e gli stop. Le sei bande storiche corrette includono zero. Il confronto non assegna causalmente il divario a un singolo segnale.

## 5. Walk-forward annidato nei tre mercati

**Periodo comune.** Dal 1° aprile 2022 al 2 novembre 2026, 55 mesi completi per area fino a ottobre. A marzo EU aveva solo 11 validazioni interne valide. Il conto riparte liquido in ciascuna area. I 165 mesi di prova per mercato e data corrispondono a 55 mesi di calendario condivisi.

Ogni seconda seduta mensile si usano le chiusure fino alla vigilia. Servono un ultimo prezzo valido e almeno 100 variazioni valide su 126. Nove variabili in rango descrivono rendimenti a 5, 21, 63 e 126 sedute, volatilità a 21 e 126, distanza dal massimo, rischio al ribasso e frequenza dei rialzi. I ranghi mancanti sono neutralizzati. L'obiettivo è il rango del rendimento logaritmico a 21 sedute da chiusura a chiusura, distinto dal rendimento realizzato dal conto.

Dopo almeno 12 date di stima, si producono previsioni interne progressive. Con almeno 12 verifiche interne mature si sceglie la penalità Ridge fra 0,01, 0,1 e 1 sulla correlazione media di Spearman. Ogni data pesa ugualmente. Stima e scelta si aggiornano a memoria crescente, con esclusione degli esiti non ancora maturi e almeno cinque sedute di separazione a entrambi i livelli. I minimi osservati sono 17 e 18. Le 6.479 associazioni fra finestre esterne e interne riutilizzano i mesi passati e non costituiscono osservazioni indipendenti.

**N** aggiorna la penalità ogni mese. **NR** riesamina N dieci sedute dopo e sostituisce la coppia se entrambi gli ETF sono usciti dai primi dieci. **R** ristima i coefficienti ogni mese tenendo fissa la penalità a 0,1. **M** usa il momentum a 63 sedute. Tutti usano la stessa gestione 50/50.

| Mercato | N | Calo N | NR | Revisioni NR | R | M | N con costi e ritardo |
|---|---:|---:|---:|---:|---:|---:|---:|
| TR | 18,40% | 39,06% | 14,32% | 44 | 22,06% | −14,75% | 11,32% |
| USA | 7,57% | 34,41% | 8,28% | 22 | 10,19% | −12,32% | 4,96% |
| EU | 16,87% | 17,15% | 14,69% | 13 | 23,38% | 6,70% | 11,79% |

La penalità fissa supera quella scelta mensilmente in tutti e tre i campioni. Le differenze restano incerte. N sceglie 0,1 in 15 mesi TR, 4 USA e nessuno EU. La scelta interna ottimizza l'ordine dell'intero catalogo, mentre il conto detiene solo i primi due ETF.

**Esecuzione simulata.** Conti separati da 10.000 € TR ed EU e 10.000 USD USA. Quantità stimate alla chiusura precedente, vendite prima degli acquisti, limite di cassa all'apertura. Quote intere e margine di acquisto del 5% su TR, dividendi lordi separati. EU e USA usano frazioni e prezzi rettificati. Si applicano una unità monetaria per ordine e 15 punti base per lato. Nello scenario combinato i costi variabili raddoppiano e gli ordini slittano di una seduta. Gli ordini privi del prezzo necessario si saltano. La simulazione EU registra una indisponibilità in M base, quattro per C e tre per A. Il calo massimo è misurato sulla serie giornaliera valorizzata alle aperture.

## 6. Verifica con Wolfram e LEAN

Ricampionamento con blocchi circolari di sei mesi, appaiati per data anche fra mercati. La tabella riporta differenze di CAGR in punti percentuali con bande simultanee al 95% sui sei confronti principali. Python usa 50.000 repliche e il massimo scarto assoluto standardizzato. Wolfram usa 20.000 repliche e riproduce le differenze puntuali e la conclusione statistica. I blocchi alternativi di 3 e 12 mesi confermano la stessa conclusione.

| Mercato | N meno M | Banda 95% | NR meno N | Banda 95% |
|---|---:|---:|---:|---:|
| TR | +33,15 | −15,52 a +81,82 | −4,08 | −38,35 a +30,20 |
| USA | +19,89 | −17,72 a +57,50 | +0,70 | −13,55 a +14,96 |
| EU | +10,16 | −15,82 a +36,15 | −2,18 | −8,35 a +3,99 |

Nessuna banda esclude zero. Le correzioni sono per famiglia di confronti W02 e non assorbono tutte le varianti sviluppate in precedenza. Il bootstrap usa le serie mensili ottenute, senza rifare la selezione su ogni campione. I risultati non sono intervalli di previsione.

**Controllo contabile.** LEAN 2.5.18356 su .NET 10 ha eseguito 12 conti 50/50 e 5 conti U-A TR. Coincidono 4.555 ordini per seduta, strumento, quantità, prezzo e commissione entro la tolleranza numerica, inclusi gli indicatori di stop U-A. Scarto massimo giornaliero di patrimonio inferiore a 0,000001 unità monetarie. LEAN riceve i piani da Python. Wolfram riceve i rendimenti mensili. Nessuno dei due certifica la provenienza delle previsioni storiche.

## Applicazione a 10.000 € su TR

Le prove seguenti applicano pesi e protezioni Perseo alle coppie dei 55 mesi comuni. U-A usa lo stop adattivo ristimato con eventi di prezzo dei tre mercati già conclusi prima del mese. UNICA usa la distanza fissa. Il nuovo ranking non eredita conferme di famiglia. Il motore storico dimensiona gli ordini sull'apertura simulata e aggiunge 10 punti base agli stop, 20 nello scenario combinato. Questo spiega perché il confronto 50/50 e il conto gestito non isolano il solo effetto dello stop.

| Ranking e gestione | CAGR | Calo massimo | Saldo | CAGR combinato | Calo combinato |
|---|---:|---:|---:|---:|---:|
| N con U-A | 9,70% | 33,63% | 15.296 € | 3,44% | 41,31% |
| NR con U-A | 8,22% | 25,86% | 14.367 € | 3,32% | 29,66% |
| N con UNICA | 10,37% | 26,27% | 15.724 € | 4,47% | 37,17% |
| R con U-A | 15,21% | 38,90% | 19.146 € | 10,72% | 38,84% |
| R con UNICA | 18,51% | 31,06% | 21.799 € | 14,36% | 32,04% |

**N con U-A.** Su 287 ordini e 21 stop, i costi simulati ammontano a 2.090 €. Raddoppiando solo i costi variabili si ottiene 6,40%, ritardando soltanto gli ordini 6,76%. Con entrambi i vincoli restano 11.681 €. Il tetto dell'1% del volume storico resta uno stress separato e produce 3,94%. Tre ordini base superano il volume giornaliero Xetra registrato, contro sette in C e otto in R con UNICA. I prezzi Xetra sono un riferimento. Restano da verificare la disponibilità storica su TR, le proposte denaro e lettera, gli eseguiti e la fiscalità. Nessuna imposta personale è dedotta.

Wolfram restituisce per N con U-A un intervallo percentile al 95% da −11,64% a +33,99%. Python da −11,52% a +34,54%. U-A rispetto a UNICA vale −0,66 punti, con banda simultanea Python da −13,93 a +12,61. Il CAGR fino a fine 2025 è 12,92%. Gennaio–ottobre 2026 perde il 3,09% cumulato. Azzerando gennaio 2023, novembre 2024 e febbraio 2026, i tre mesi migliori, il CAGR diventa −1,53%.

**Controllo aggiuntivo dopo la prima lettura.** Ripartendo tutti con 10.000 € ad aprile 2022 e lo stesso modello di stop P, U-A ottiene 46,16% sulle coppie C archiviate con 20 revisioni, 33,06% su C mensile e 12,36% su A. Si mantengono le informazioni archiviate di ponderazione. Questo 33,06% su 55 mesi è distinto dal 33,00% di W01 su 82 mesi.

**Decisione per Perseo.** Nessuna promozione. Mantenere R con UNICA come controllo da verificare su dati nuovi, con registrazione dei segnali prima dell'apertura e delle quotazioni realmente disponibili. Il risultato del controllo è emerso su uno storico già esaminato. Non è una stima del rendimento futuro.
