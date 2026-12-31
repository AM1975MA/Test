# ETF-RD-G5 · Quando il trasferimento crea valore

31 dicembre 2026 · Perseo ETF · Chat «Ok continua ad analizzare cosa apporta valore» dopo [G4](../g4/README.md).

**Scelta.** Resta F13 Z. Su TR vale la pena conservare la prontezza con cui Z passa dalla selezione attiva all’indice e viceversa. L’aumento della quota indice I150 è un confronto esplorativo per simulazioni future. Le prove storiche non giustificano una sostituzione. Il punto debole resta la finestra dei 22 mesi ordinari.

## Risposta in cifre

Conto TR di 10.000 €, prima delle imposte, dal 2 gennaio 2020 al 2 novembre 2026. Scenario base con ritardo di una seduta. I gruppi di mesi sono identici per tutte le regole e sono osservati solo per la valutazione.

| Variante | Saldo finale | Prima del 2024 | 2022–24 | 22 ordinari | 13 forti | Altri 69 | Stallo 2022–24 |
|---|---:|---:|---:|---:|---:|---:|---:|
| F13 Z | 96.850 € | +131,97% | +145,90% | −5,25% | +803,19% | +7,23% | 319 |
| D · eccedenza a ETF più liquido | 96.040 € | +128,72% | +140,70% | −5,94% | +802,71% | +6,39% | 355 |
| A0 · solo attivi | 68.600 € | +69,84% | +144,02% | −7,79% | +810,65% | −24,67% | 398 |
| C100 · quota indice in cassa | 82.647 € | +98,29% | +144,44% | −0,81% | +750,92% | −2,87% | 424 |
| I150 · quota indice aumentata | 109.090 € | +152,93% | +142,21% | −4,65% | +788,37% | +22,80% | 290 |

I150 mantiene sostanzialmente gli stessi momenti di trasferimento decisi da Z. Su TR il peso obiettivo dell’indice passa da 0%, 25%, 50%, 75% a 0%, 37,5%, 75%, 100%. Sono frazioni della ripartizione pianificata. Il motore mantiene la riserva di cassa e i limiti di negoziazione. Il cambio al 100% non garantisce di essere interamente investiti nell’indice. Lo stallo conta le sedute dal 63º giorno consecutivo sotto il massimo. Una regola può accorciarlo pur chiudendo il triennio con un rendimento inferiore.

**Dove si guadagna e dove si perde.** Gli altri 69 mesi migliorano in ciascuna delle 30 metà TR per ciascuno dei quattro scenari. Nei 13 mesi eccezionali la direzione è opposta in tutte le metà. In c1 il fattore composto nei 13 mesi scende da 9,032 a 8,884, conservandone il 98,36%. Il fattore dei 69 passa da 1,072 a 1,228. Moltiplicando i due rapporti si ottiene il +12,64% relativo sul saldo finale. Il risultato dei 22 ordinari è già compreso nei 69. Si tratta di rendimenti composti su gruppi di mesi non consecutivi, non di rendimenti annuali.

## 1. Sostituzione dell’ETF per liquidità

[G5](https://github.com/AM1975MA/Test/blob/de4f87d0355705af08e6a7d0cb655add6ee01483/research/perseo_20261124/et/etf_rd_gruppi/g5/PIANO.md) verifica il trasferimento integrale W, quote fisse 25%, 50% e 75%, eccesso rispetto a una giornata U, cambio integrale B solo se non bastano cinque aperture passate e trasferimento della sola eccedenza D. C lascia la quota di D in cassa. La coppia proviene da G3, con correlazione almeno 0,90 e scarto massimo pari a metà della volatilità originaria, capienza sufficiente e almeno doppia. Al momento della proposta si conosce solo il passato. I piani suddivisi consentono fino a quattro linee attive più indice e residui. In c1 D ha più di due linee per 821 sedute TR contro 670 in Z. Gli ETF correlati possono replicare sottostanti diversi.

- D interviene su 12 casi su 31 in TR, 12 su 21 in EU e nessuno dei due in USA. Sul catalogo TR lo scarto di saldo è −0,84%, +3,24%, +8,34%, +8,13% in c1/c2/s1/s2. In c1 l’invenduto medio scende da 14,55% a 11,89%, le uscite incomplete da 35 a 32 su 82. Sono vendite indipendenti di tutto il portafoglio, ciascuna sulle cinque aperture finali del ciclo e con tetto comune all’1%.
- Nelle 30 metà TR il residuo medio diminuisce sempre, ma in c1 solo 11 metà migliorano i 22 ordinari e 2 accorciano lo stallo. La banda simultanea al 95% della riduzione del residuo in c1 comprende zero. In EU D perde il 2,46% e il 2,76% nei due scenari base. Le percentuali fisse aumentano gli ordini in c1 TR, da 1.082 a 1.202, 1.196 e 1.174. Non basta distribuire visivamente il capitale tra due curve. Ogni eseguito usa il conto comune.
- Conclusione operativa di ricerca. Conservare il rapporto importo/capienza per stimare il rischio di uscita. D non passa il criterio di mantenere il saldo c1, né i criteri di crescita e stallo.

[Quote](quote.csv) · [Conti](conti.csv) · [Metà](panieri.csv) · [Bande](bande.csv)

## 2. Quando aggiornare i nomi e quando aggiornare l’indice

[G5B](https://github.com/AM1975MA/Test/blob/a9dde75712a4a1073d758b7a30f83af02676afa0/research/perseo_20261124/et/etf_rd_gruppi/g5/TEMPI.md) ritarda separatamente i nomi con i pesi relativi, la ripartizione attivi/indice oppure entrambe. In TR, aggiornare i nomi con cinque sedute di ritardo porta il saldo c1 da 96.850 a 66.863 € e i 22 ordinari da −5,25% a −5,39%. Ritardare la sola ripartizione porta il saldo a 78.886 € e i 22 a −12,79%. In c2 i 22 valgono +0,04% in Z, −0,41% con i nomi ritardati e −9,14% con la ripartizione ritardata. Il portafoglio a metà fra vecchi e nuovi nomi (M5) in c1 porta lo stallo a 435 sedute e gli ordini a 1.418.

A 21 sedute, il confronto fra i quattro vertici assegna all’aggiornamento della ripartizione +46,29 e +49,38 punti logaritmici sull’intero TR in c1 e c2. La quota è positiva in 30/30 metà per entrambi, anche in tutte le 29 con somma dei pesi sempre unitaria. I limiti inferiori simultanei della media mensile sono +0,75 e +1,99 pb con blocchi di sei mesi. In c1 il limite passa a −3,83 con blocchi di tre mesi. Il confronto include l’interazione con i nomi e non è il rendimento ottenibile ritoccando Z. Negli USA il contributo medio cambia segno e in EU è modesto. A cinque sedute gli intervalli includono zero in TR.

[G5C](https://github.com/AM1975MA/Test/blob/c08b29896b80d1d55171773331703785bbf43a39/research/perseo_20261124/et/etf_rd_gruppi/g5/INDICE.md) e [G5D](https://github.com/AM1975MA/Test/blob/1d777a788e5514d4dda98c1e6e3c1bd28e08a704/research/perseo_20261124/et/etf_rd_gruppi/g5/CONTROLLO.md) tengono fissi i nomi e isolano i due versi. In 1 metà TR, 16 USA e 23 EU ci sono date con metà budget in cassa. In G5B ritardare la ripartizione ritarda anche quella cassa. Nei controlli C/D si conserva la somma corrente e si applica il ritardo alla sola frazione. Nei tre cataloghi pieni la somma è sempre uno. Per convenzione si media sui due ordini di aggiornamento possibili.

| Contributo al vantaggio di aggiornare subito rispetto ad attendere 21 sedute | c1 · 22 ordinari | c2 · 22 ordinari | c1 · 13 forti | c2 · 13 forti |
|---|---:|---:|---:|---:|
| Verso l’indice | +8,56 | +11,27 | −2,67 | −4,80 |
| Verso gli ETF attivi | −0,39 | −1,58 | +19,41 | +14,39 |

Valori TR in punti logaritmici, cioè 100 × log del rapporto fra fattori, con ripartizione simmetrica. **Nei mesi ordinari aiuta la prontezza nel ridurre il peso degli attivi. Nei mesi eccezionali aiuta il ritorno rapido sugli attivi.** I due segni sono coerenti anche nel confronto teorico a pesi nominali, senza attriti. Nessuna delle due direzioni isolata ha la banda simultanea positiva su tutto il campione nei due scenari base. I mesi sono identificati dopo avere visto i rendimenti. Non c’è un classificatore in grado di conoscerli in anticipo.

In TR la quota indice media di Z è 24,14%. A un peso fisso del 25% il saldo c1 è 53.683 €, alla media storica progressiva 49.620 €. La variante tutta attiva chiude a 68.600 €. Le bande favoriscono Z rispetto alle due quote passive, ma includono zero rispetto ad A0. I diversi stop e le differenze di frequenza degli ordini entrano nei risultati. Nessuna pretesa di isolare una pura previsione di mercato.

[Tempi](contiB.csv) · [Scomposizione](contributi.csv) · [Bande B](bandeB.csv) · [Direzioni](contributiC.csv) · [Controllo teorico](teorico.csv) · [Bande C/D](bandeC.csv) · [Somma costante](senza_cassa.csv)

## 3. Che cosa apporta l’indice in più della cassa

[G5E](https://github.com/AM1975MA/Test/blob/92f095a728ad40174d1bf2a59c6bd9686cf12549/research/perseo_20261124/et/etf_rd_gruppi/g5/DESTINAZIONE.md) rialloca identiche quote verso cassa oppure indice. In TR c1 la riduzione degli attivi, con passaggio in cassa al peso di Z, apporta +18,63 punti logaritmici rispetto ad A0. L'investimento sull'indice aggiunge +15,86 sul periodo totale. Nei 22 ordinari le due componenti sono +7,29 e −4,58 mentre nei 13 forti sono −6,79 e +5,96. In c2 sui 22 il secondo contributo cambia segno a +0,89. La sequenza in cassa allevia la perdita di alcuni mesi ma prolunga lo stallo e rinuncia a una parte dei grandi rialzi.

I150 ha il miglior saldo c1 delle intensità G5E provate in TR. È stata scelta per l’analisi dopo averne visto il risultato. Il vantaggio c1 nel 2024 diventa un divario di −3,50 punti di rendimento annuo rispetto a Z. I150 è inferiore al controllo TR nel 2022–24 in c1, c2 e s1. La differenza sui saldi varia da −12,51% a −9,87% in USA e da −3,18% a −2,14% in EU. Non trasferire indiscriminatamente il moltiplicatore tra mercati.

| TR | Z | I150 | Saldo relativo | Fattore forti conservato | Δ stallo | Senza i 3 episodi migliori | Δ 22 senza i 3 episodi migliori per i 22 |
|---|---:|---:|---:|---:|---:|---:|---:|
| c1 | 96.850 | 109.090 | +12,64% | 98,36% | −29 | +1,50% | −2,80 punti |
| c2 | 76.884 | 85.181 | +10,79% | 94,99% | 0 | −0,54% | −1,44 punti |
| s1 | 50.808 | 53.374 | +5,05% | 93,74% | −7 | −0,39% | −1,03 punti |
| s2 | 38.226 | 40.568 | +6,13% | 92,84% | −2 | +0,71% | −0,10 punti |

[Conti E](contiE.csv) · [Anni](anniE.csv) · [Contributi](contributiE.csv) · [Bande](bandeE.csv) · [Metà](panieriE.csv)

## 4. Perché I150 migliora il saldo

[G5F](https://github.com/AM1975MA/Test/blob/b2697f37a74207824190925fbcb4d09ac1d791e8/research/perseo_20261124/et/etf_rd_gruppi/g5/LIVELLI.md) attribuisce il differenziale alle tre modifiche del peso obiettivo, simulando tutti gli otto sottoinsiemi e mediando i contributi nei sei possibili ordini di attivazione. Nel file contiF la codifica 1, 2, 4 indica i livelli iniziali 25, 50, 75. Il codice 7 comprende tutti i livelli. Nella tabella contributiF il livello 0 è la somma.

| Livello iniziale → nuovo | Contributo saldo c1 | Contributo saldo c2 | Variazione ordini c1 | Contributo 22 ordinari c1 |
|---|---:|---:|---:|---:|
| 25% → 37,5% | −1,08 | −2,92 | −1,5 | +0,09 |
| 50% → 75% | +5,09 | +4,52 | −15,5 | +1,26 |
| 75% → 100% | +7,89 | +8,65 | −175 | −0,72 |
| Tutti | +11,90 | +10,25 | −192 | +0,62 |

I contributi economici sono punti logaritmici. Le frazioni di ordini derivano dalla media dei sei percorsi di attribuzione. Portare il livello massimo al 100% rimuove la piccola quota ancora soggetta alla rotazione attiva. In c1 è associato a 175 dei 192 ordini evitati. Lo stesso livello peggiora il contributo dei 22 ordinari in c1. Aumentare il segnale più debole ha invece costo netto sui due casi base.

**Costi.** In c1 TR gli eseguiti passano da 1.082 a 890. La somma dei costi divisi per il patrimonio di ciascun giorno scende da 28,75 a 26,00 punti su 82 mesi. Le spese assolute crescono da 8.339 a 8.496 € perché variano patrimonio e importi negoziati. Senza commissioni, mantenendo stop e vincoli, I150 conserva +8,88% finale rispetto a Z ma nei 22 mesi passa a +2,24% contro +2,84% di Z. Nel conto con commissioni il piccolo recupero nei 22 dipende dagli attriti. La scomposizione c1 sull'intero assegna +7,15 punti log alle diverse esposizioni e ai loro rendimenti, +2,00 agli scarti di esecuzione e +2,76 agli oneri. Il confronto a tariffa nulla modifica anche il percorso e non coincide necessariamente con la singola componente contabile.

**Concentrazione.** Sono stati rimossi singolarmente 21 intervalli di piano in TR, 22 in USA e 27 in EU. L'intervallo TR iniziato a ottobre 2026 incide per circa 5.150 € sul saldo c1, compresi gli effetti successivi disponibili. Tolto un singolo intervallo per volta, il vantaggio finale c1 è sempre almeno +7,32%. Togliendo insieme i tre più favorevoli al saldo in ciascuno scenario, il vantaggio si inverte due volte. Escludendo i tre più favorevoli ai 22 ordinari, il recupero dei 22 si annulla in tutti e quattro gli scenari. Nelle liquidazioni indipendenti all'1%, il residuo c1 cala dal 14,55% al 14,15% e le uscite incomplete da 35 a 31 su 82.

[Livelli](contributiF.csv) · [Esclusioni](esclusioni.csv) · [Senza commissioni](gratuita.csv) · [Uscite](uscite.csv) · [Bande](bandeF.csv)

## 5. Quanto pesano le date condivise

[G5G](https://github.com/AM1975MA/Test/blob/ed2ec4375e147a0c0e9722987c08a6c580dd6c0e/research/perseo_20261124/et/etf_rd_gruppi/g5/DATE.md) verifica la diffusione dei risultati. In TR c1 la correlazione media delle differenze mensili I150−Z tra le 435 coppie di metà vale 0,510, la mediana delle 15 coppie complementari 0,331. La prima componente della correlazione spiega il 53,35% della variabilità, il rango di partecipazione è 3,30. Questo numero descrive la ridondanza e non si interpreta come un numero esatto di prove indipendenti.

In c1 sui 69 mesi restano favorevoli 27/30 metà dopo aver cancellato i tre mesi più vantaggiosi di ciascuna. Nei 22 ordinari si passa da 25/30 a 8/30. Le esclusioni di mesi mantengono effetti successivi, a differenza dei ricalcoli senza episodi. Nella media trasversale dei 30 panieri TR c1 il vantaggio è 13,42 pb log al mese con banda simultanea fra −1,73 e +28,57 pb. A blocchi di sei mesi solo s2 presenta un limite inferiore positivo. Nel catalogo completo nessuno dei quattro intervalli di G5E per I150 esclude zero.

[Calendari](date.csv) · [Dipendenza](dipendenza.csv) · [Bande delle medie](bandeG.csv)

## Verifica e limiti

- In c1 e c2 le esecuzioni sono a una o due sedute dal piano con fisso 1, tariffa 15 pb per lato, limite giornaliero 10%, scarto sullo stop di 10 pb. In s1 e s2, 1 più 30 pb, 1%, 50 pb. EUR per TR ed EU e USD per USA. Volumi del giorno usati ex post come limite alle esecuzioni. Non provano la disponibilità in apertura. Saldi comprensivi dei residui, assenti imposte e remunerazione della cassa.
- Finestre da apertura mensile alla successiva. I 22 ordinari vanno da gennaio 2022 a novembre 2023, senza luglio 2022. I 13 forti sono i mesi del controllo storico TR H c1 con almeno +10%. I 69 restanti includono anche rialzi sotto soglia e fasi negative. Non sono un regime identificabile in anticipo. Lo storico e i panieri sono già stati usati. Nessun nuovo addestramento. Gli esperimenti isolano le scelte sui piani congelati e non forniscono una conferma indipendente.
- Le cinque serie principali includono 17.484 percorsi con ripetizioni, 30.317.256 valorizzazioni e 18.526.284 scritture. Le 564 repliche Python sui cataloghi pieni coincidono con gli eseguiti C++ e i saldi entro la tolleranza. Verifica contabile separata su ogni percorso principale, massimo errore inferiore a 0,000000001 nella valuta locale. In più 280 esclusioni singole, 24 combinazioni di esclusioni e 24 conti a tariffa nulla. Riscontro supplementare su 744 percorsi Z/I150, 5 serie aggregate e 24 esclusioni multiple. Verifiche interne, non revisione esterna.
- Le bande sono appaiate per area, 4.999 ricampionamenti circolari a blocchi di 3, 6 e 12 mesi, con massimo dello scarto standardizzato entro ciascuna famiglia. Il caso principale usa sei mesi. Non correggono tutte le esplorazioni del progetto. Ogni estensione è stata registrata dopo le letture precedenti e prima dei rispettivi test. Le soglie G3 rimangono in vigore, inclusi +10 punti nei 22, 40 sedute di stallo in meno e conservazione di almeno il 95% del fattore composto nei forti nei due casi base. Nessuna proposta è qualificata.
- [Replica](run.sh) in una cartella pulita con g5 e i dieci [archivi di ingresso](ingressi.sha256) in una cartella separata. Usare `bash g5/run.sh /percorso/archivi` su Linux, Python 3.12 con NumPy, pandas, SciPy e matplotlib, C++17, unzip e sha256sum. [Impronte delle 45 tabelle](tabelle.sha256). Nell’archivio privato Perseo_G5_archivio.zip sono inclusi codice, risultati, le serie dei tre cataloghi e i 90 panieri in g5priv/panieri.tar.zst. Da cartella estratta usare `tar --zstd -xf g5priv/panieri.tar.zst` e `sha256sum --quiet -c g5priv/percorsi.sha256`. Dati di origine e file delle posizioni restano privati.

**Che cosa può cambiare la decisione.** Congelare I150 come controllo nel solo ramo di ricerca TR. Verificare su nuove date, separatamente, i cambi nei quali Z alza la quota indice e quelli nei quali la abbassa. Registrare in anticipo il capitale effettivamente negoziabile, il margine di rendimento necessario a pagare il rientro e la mancata partecipazione agli scatti positivi. Il risultato più utile da portare avanti è distinguere il rischio di mantenere gli ETF attivi dal rischio di tornare troppo tardi dopo un rialzo. Nessun aggiornamento di F26 B/O o produzione.
