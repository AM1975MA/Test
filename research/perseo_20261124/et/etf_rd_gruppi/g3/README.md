# Perseo ETF · G3 · Quanto costa mancare un rialzo

31 dicembre 2026 · Chat ETF «il vero salto di qualità» dopo G2 · [Fonti](FONTI.md) · [Piano iniziale](https://github.com/AM1975MA/Test/blob/101d7925569d14a32c2b80519f27c79736c5a1ee/research/perseo_20261124/et/etf_rd_gruppi/g3/PIANO.md) · [Tassi](https://github.com/AM1975MA/Test/blob/68fd7146b0ce8563be993ca3ba1c9096eb98a2f2/research/perseo_20261124/et/etf_rd_gruppi/g3/TASSI.md) · [Esecuzione](https://github.com/AM1975MA/Test/blob/a8fd18bef77de367b6126c6901a754bf36a45b10/research/perseo_20261124/et/etf_rd_gruppi/g3/ESECUZIONE.md) · [Liquidità](https://github.com/AM1975MA/Test/blob/ce14b16d3cc05b9e6a093b381d620d8259455938/research/perseo_20261124/et/etf_rd_gruppi/g3/LIQUIDITA.md) · [Controllo W](https://github.com/AM1975MA/Test/blob/8e31dc0124eb5276f64ab828b4223e662d54f714/research/perseo_20261124/et/etf_rd_gruppi/g3/CONTROLLO_W.md)

**Decisione.** Tenere F13 Z come riferimento di ricerca. La stagnazione ordinaria resta aperta. Il contributo più interessante è W, una sostituzione all’ingresso motivata dalla capienza. Registrarlo in simulazione parallela su dati successivi, mantenendo le condizioni già depositate. Nessuna modifica automatica di F26 B/O, Alfy, UNICA o degli ordini. La ricerca è retrospettiva. Ogni estensione è stata registrata dopo le evidenze indicate nel relativo piano e prima di calcolarne le proprie. Il confronto non costituisce una conferma su dati nuovi.

## 1 · Da dove arriva il miglioramento

Tra il 2 gennaio 2020 e il 2 novembre 2026 W finisce sopra Z in 11 delle 12 combinazioni fra cataloghi integrali e scenari. La combinazione sfavorevole è proprio TR c1, il riferimento principale. Gli scenari condividono la stessa storia. USA ha solo due sostituzioni proposte. La precisione suggerita dai numeri serve alla riconciliazione.

| TR, 10.000 € | Z → W finale | 22 ordinari | 2022–24 | Stallo nel triennio | Calo massimo | Fattore W/Z nei 13 |
|---|---:|---:|---:|---:|---:|---:|
| c1 base, 1 seduta | 96.850 → 95.140 | −5,25 → −5,26% | +145,90 → +139,69% | 319 → 416 | −23,80 → −23,33% | 99,72% |
| c2 base, 2 sedute | 76.884 → 79.691 | +0,04 → +2,24% | +140,30 → +138,97% | 355 → 355 | −26,57 → −26,05% | 100,54% |
| s1 stress, 1 seduta | 50.808 → 54.948 | −11,02 → −8,69% | +59,62 → +68,74% | 432 → 422 | −26,20 → −25,90% | 104,19% |
| s2 stress, 2 sedute | 38.226 → 43.177 | −8,67 → −4,99% | +43,32 → +59,95% | 432 → 423 | −27,39 → −26,95% | 106,12% |

I 13 forti sono le date del riferimento storico H di F07 TR con guadagno almeno del 10%. Si confronta il rapporto dei patrimoni moltiplicati sui mesi prescelti a parità di scenario. In c1 W supera il 10% in 12 di questi 13 mesi, Z in 13. Negli altri 69 Z guadagna il 7,23% contro il 5,63% di W. Nei 22 ordinari si usano gennaio 2022 – novembre 2023 escluso luglio 2022. Le date sono le stesse nei tre mercati. Nessun modello le riceve come segnale.

**Perché W.** In precedenza si stava cercando di capire se abbandonare un settore. Qui si lascia che Z scelga il rischio desiderato e si cerca un’altra linea soltanto all’ingresso, quando il capitale richiesto supera l’1% del volume mediano precedente valorizzato all’apertura della vigilia. La serie a 63 sedute deve avere correlazione ≥0,90, scarto quadratico medio entro la metà della volatilità originaria e capienza almeno doppia e sufficiente. Un solo sostituto per intervallo salvo indisponibilità o conflitto. Stesse scelte nei quattro scenari, guidate dal capitale ombra di Z c1 alla vigilia. Si confrontano conti continui con i vincoli effettivi del simulatore.

| Area | Ingressi valutati | Capienza stretta | Alternative W | Stessa famiglia | Scarto giornaliero mediano prima → dopo, pb | Metà vincenti c1 / c2 / s1 / s2 |
|---|---:|---:|---:|---:|---:|---:|
| TR | 153 | 84 | 31 | 3 | 55,71 → 46,29 | 19 / 18 / 17 / 22 |
| USA | 124 | 2 | 2 | 0 | 87,96 → 64,88 | 6 / 8 / 9 / 9 |
| EU | 115 | 48 | 21 | 0 | 50,65 → 42,07 | 26 / 22 / 24 / 24 |

Sono proposte, non tutte eseguite. Nel confronto a 21 sedute complete dopo la proposta si osservano 31, 2 e 20 casi. TR ha uno scarto assoluto mediano a 21 sedute di 83,51 pb logaritmici. La somiglianza statistica può celare differenze di leva, valuta, indice o mercato. Il volume giornaliero non certifica la liquidità all'apertura. In USA le altre metà sono in gran parte a pari merito. Le 15 coppie complementari per area sono dipendenti. [Copertura](copertura.csv) · [Metà](panieri.csv) · [Conti](quadro.csv)

**Isolamento della capienza.** A identici costi, ritardo e penalità, il vantaggio logaritmico di W su Z cresce fra 8,14 e 10,99 punti quando la partecipazione ammessa scende dal 10 all’1%. Succede negli otto confronti TR, anche sui 22 ordinari (+1,01 / +2,81) e nei 13 forti (+4,71 / +6,77). Sul periodo intero il segno è favorevole in 4/8 EU e 6/8 USA. In TR, all’1%, W supera Z in tutte le combinazioni. Il confronto isola una sensibilità a un parametro del simulatore. Rimane il rischio della diversa esposizione. [Fattoriale](fattoriale.csv) · [Differenze appaiate](capienza.csv)

**Quanto è fragile.** Togliendo per ogni scenario i tre massimi scarti mensili a favore di W, lo scarto residuo sul totale è −5,25 punti logaritmici in c1, −0,60 in c2, −1,36 in s1 e +1,94 in s2. Nel solo s2 le migliori differenze comprendono ottobre 2024, agosto 2025 e marzo 2023. Su TR s2 il vantaggio medio è 14,85 pb logaritmici al mese con banda simultanea [−15,53, +45,23]. In s1 vale 9,55 [−19,09, +38,19]. Prima del 2024 il cumulato s2 passa da +72,56% a +78,17%, a fine 2025 da +158,43% a +190,43%. In c1 prima del 2024 scende da +131,97% a +130,64%. [Intervalli](intervalli.csv) · [Anni](annuali.csv)

## 2 · Stagnazione e qualità delle previsioni

L’intervento principale P dimezza per al massimo dieci sedute la parte attiva quando il beneficio previsto netto è positivo e i due confronti fra code di guadagno e di perdita sono favorevoli. L'indice resta invariato. Si ricostruiscono conti appaiati dallo stesso stato di Z e il patrimonio dopo 5, 10 e 21 sedute incluso il rientro. In addestramento 21 sedute e media dei due ritardi, estremi di ±3% del conto. Avvio dopo almeno 12 esiti di stima e 8 valutazioni interne, con separazione temporale di almeno 5 giorni dall’ultima maturazione. Stima Ridge standardizzata, finestre crescente e recente, penalità 0,1 / 1 / 10 scelta nel tempo. P, N e H usano il procedimento annidato, le regole fisse hanno parametri congelati. I piani di partenza sono quelli salvati di F13. Si riaddestra l'intervento. Le serie e le etichette delle pause provengono dal conto ombra, mentre i patrimoni delle varianti evolvono autonomamente.

- TR ha 174 opportunità mature su entrambi i ritardi, 150 con previsione disponibile. P usa 16 pause. Nelle 12 dei mesi ordinari ne azzecca 8, con +22,24 pb logaritmici medi a 21 sedute. Nelle due dei mesi forti perde in entrambi i casi, in media −411,29 pb. I periodi possono sovrapporsi e i risultati locali non si sommano.
- Nel conto continuo c1 P porta i 22 ordinari a −1,89% e lo stallo a 295 sedute. Rende +34,48% a dicembre 2023 contro +45,64% di Z. Termina a 93.039 € e conserva il 92,45% del fattore composto nei 13 forti. In c2 ottiene +2,49%, 355 sedute, 72.118 € e 91,49%. Senza i tre migliori mesi relativi, il vantaggio nei 22 diventa −1,63 e −0,86 punti. Nelle metà TR migliora gli ordinari in 27/30 e 22/30 casi, tuttavia il saldo finale migliora solo in 6 e 8.
- Le variabili sui Treasury, ritardate di due sedute locali, portano l’errore quadratico medio sulla previsione netta dal 101,20% al 103,56% di quello della media storica. H perde anche sulla classificazione delle due code. R, difesa congiunta tassi e debolezza dei prezzi, porta c1 a 93.776 €, −7,90% nei 22 e 383 sedute di stallo. Il controllo U, soli tassi, porta lo stallo a 273 e il saldo a 98.295 € ma conserva solo il 90,63% dei forti. Nessun avanzamento. Le osservazioni esterne sono uno scarico odierno, senza archivio delle revisioni. Datazione e controlli in [G3T](TASSI.md).

[Decisioni G3](decisioni.csv) · [Errori di previsione](previsioni.csv) · [Confronti G3](bande.csv)

## 3 · Il costo è parte del problema

La tabella ripartisce il passaggio da c1 a s2 in punti logaritmici. Ogni contributo è mediato sulle 24 sequenze possibili dei quattro vincoli. La somma riguarda la differenza dei logaritmi, non una sottrazione di rendimenti percentuali.

| TR Z | Ritardo | Volume | Costo per lato | Scarto stop | Totale |
|---|---:|---:|---:|---:|---:|
| 82 mesi | −25,87 | −44,79 | −19,14 | −3,17 | −92,96 |
| Prima del 2024 | +1,35 | −18,98 | −10,55 | −1,40 | −29,58 |
| 2022–24 | −6,37 | −39,20 | −7,69 | −0,71 | −53,98 |
| 22 ordinari | +3,81 | −1,58 | −5,58 | −0,32 | −3,68 |
| 13 forti | −27,50 | −30,06 | −2,20 | −0,07 | −59,82 |

Il passaggio totale equivale a −60,53% del saldo di c1. Nei 22 ordinari c1 Z esegue 320 operazioni con spesa sommata rispetto ai patrimoni del giorno pari all’8,27%. Ripetendo il conto da zero a 15, 10, 5 e 0 pb con 1 fisso si ottengono rispettivamente −5,25%, −3,15%, −1,16% e +0,68%. Eliminando anche il fisso si arriva a +2,84% (+8,09 punti), con 265 sedute di stallo. In c2 si arriva a +8,57% (+8,53 punti). Restano penalità di stop, capacità e attese. La differenza con il +2,95% di G1 deriva dal ricalcolo delle quantità anziché dal riaccredito a quantità ferme. Solo 7/30 metà TR sono positive nei 22 in assenza delle due commissioni a una seduta. La gratuità è un controfattuale e non è una proposta commerciale. [Attriti](attriti.csv) · [Metà a costi ridotti](panieri_costi.csv) · [Attribuzione](attribuzione.csv)

C alza la franchigia delle piccole rettifiche dall’1 al 5% e riduce gli eseguiti TR c1 da 1.082 a 949, con 382 sedute di stallo e −5,84% nei 22. J rinvia di una seduta i cambi con forte rialzo relativo del nuovo nome. In c1 arriva a 99.470 € con −7,95% nei 22, in c2 scende a 71.974 € con −2,17%. I controlli K e Q cambiano segno nel vantaggio finale al variare del ritardo.

**Pari rischio.** L’indice di catalogo TR acquistato una volta termina a 24.095 € con volatilità 17,62%. Alla stessa volatilità annua ex post Z termina a 58.448 €, P a 59.210 €, W a 58.178 €. A parità di capitale mediamente investito, 82,53%, i tre valori sono 93.249 €, 92.129 € e 91.321 €. Queste due normalizzazioni riducono i rendimenti giornalieri verso cassa con pesi costanti e rapporti ricavati ex post. Non replicano portafogli eseguibili. [Rischio](rischio.csv)

## 4 · Verdetto, contabilità e seguito

Nessuna delle 18 varianti supera neppure tutte le sei soglie numeriche simultanee sul singolo scenario TR completo. Sono richiesti almeno 10 punti in più nei 22, vantaggio positivo anche tolte le tre migliori differenze, almeno 40 sedute di stallo in meno nel triennio, fattore nei forti ≥95%, saldo almeno pari a Z e calo massimo al più due punti peggiore. Devono valere su entrambi i ritardi ordinari, con vantaggio finale negli stress, maggioranza delle metà e banda simultanea positiva. Nessun estremo inferiore positivo su TR, USA o EU con blocchi di sei mesi e 72 confronti. Si sono usati 4.999 ricampionamenti circolari di mesi appaiati, con blocchi di 3, 6 e 12 e massimo dello scarto standardizzato per area. È un controllo esplorativo entro G3, che non corregge per tutte le precedenti ricerche.

Le aperture sono in EUR su TR ed EU e USD in USA, prima delle imposte. c1/c2 applicano un fisso di 1 più 15 pb per lato, limite 10%, scarto stop 10 pb. s1/s2 applicano 1 più 30, limite 1%, scarto 50. I piani possono indicare due nomi attivi più indice, e restano residui di vendite parziali. Z c1 ha oltre due linee in 670 sedute TR e arriva a cinque. Nessuna certificazione per un limite rigido a due posizioni. Le quotazioni e i vincoli dipendono dagli archivi, con rischio di selezione e disponibilità storica del catalogo. Non si presume accesso ai prezzi della prima asta.

7.068 percorsi principali (19 × 4 × 93) e 432 repliche di scenari di costo e capacità, inclusi controlli duplicati. In totale 7.500 simulazioni, 13.005.000 saldi e 8.180.929 scritture, massimo scarto dei saldi inferiore a 0,000000001 in valuta del conto. In più 48 repliche fattoriali di W, incluse 12 ancore. Per Z riscontro con 372 percorsi storici. Controllo degli eseguiti e saldi con un verificatore separato, repliche Python e C++ sui cataloghi completi, prove di troncamento e ricalcolo separato dei periodi. Nessuna revisione esterna. [Riconciliazioni](riscontri.csv) · [Verifiche W](controlli_W.csv) · [Audit iniziale](audit.csv)

**Decisione prospettica.** Congelare W come confronto secondario in simulazione, escluso dalle decisioni di produzione. Alla prima nuova occasione occorrono i due piani antecedenti, il patrimonio ombra, dati disponibili alla data, identificativi dei sottostanti e capienza verificabile all’orario di esecuzione. Registrare preventivamente entrambe le alternative con oneri e prezzi accessibili. Tenere separati suggerimenti, eseguibilità ed effetti sul conto. I dati 2020–26 non possono sostituire questa verifica. Non sostituire automaticamente strumenti di famiglia diversa.

## 5 · Riproduzione

Dalla radice di lavoro usare le directory sorelle g1 e g3, gli archivi privati indicati in [g1/files.sha256](../g1/files.sha256) e [g1/f26.sha256](../g1/f26.sha256) e l’estratto specificato in [TASSI](TASSI.md). In una directory nuova eseguire `bash g3/run.sh /percorso/archivi /percorso/treasury.csv`, poi `python3 g3/rapporto.py`. Il programma di analisi verifica prima l’impronta delle serie. Versioni utilizzate Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, g++ 14.2. I file disponibili furono usati in più fasi, con G1 già materializzato. Lo script è la ricomposizione della procedura, non una certificazione di installazione pulita. Il controllo conclusivo indipendente dalle funzioni di sintesi si lancia con `python3 g3/controllo.py` a matrici disponibili. L'ordine di serializzazione degli archivi può variare in una replica. Per i risultati usare i CSV e gli scarti numerici.

- [Impronte dei 16 materiali](fonti.sha256), [ingressi riservati](ingressi.sha256) e [26 tabelle](risultati.sha256). Le tre schede bibliografiche restano distinte dai tredici PDF. I dati esterni entrano solo in G3T.
- In archivio privato rimangono i file per paniere, le differenze mensili, le stime, le scelte, i conti e le scritture. I dati di mercato originali restano nelle sorgenti autorizzate. La replica di G3T richiede una copia coincidente della curva, altrimenti restano consultabili gli esiti congelati.
- Legenda G3. Z originale, A pausa sistematica, V volatilità, T tendenza, B debolezza congiunta, M media passata, N beneficio atteso, P controllo delle code, C franchigia. G3T usa R congiunto, I senza tassi, U soli tassi, L tassi ritardati, D azzeramento e H modello esteso. G3E usa J dopo rialzo relativo, K fisso e Q dopo ribasso. G3L usa W per la capienza. H della variante G3T è distinto dal riferimento storico F07 H usato esclusivamente per datare i 13 mesi.
