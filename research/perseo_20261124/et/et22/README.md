# ET22 · Si può prevedere quando Perseo sbaglia?

**14 dicembre 2026 · Candidatura respinta.** Q2, Q3 e UNICA restano invariati. E14 rimane in ricerca, V01 fermo. Nessuna modifica al conto. Il secondo modello intercetta **83 errori su 186 avvisi mensili**, contro **95** usando la sola vicinanza della probabilità Q2 al 50%. Sono conteggi descrittivi sugli stessi 31 mesi comuni per mercato, con possibili sovrapposizioni fra panieri.

[Rapporto interattivo da scaricare e aprire nel browser](Perseo_ET22_Affidabilita.html) · [Avvisi individuali](risultati/avvisi.csv.gz) · [Risultati di ogni mese](risultati/mensile.csv) · [Verifiche](risultati/controlli.csv)

## Che cosa misura la prova

La domanda è se possiamo riconoscere prima del piano i casi in cui Q2, lo stimatore di ricerca di Perseo, sbaglierà il segno del rendimento di un ETF. ET21 aveva riaddestrato Q2 con nuove variabili. ET22 conserva le previsioni originali e addestra un secondo modello sui soli errori storici già noti. Risultati sui dieci ETF della graduatoria ORIG, dal primo mese comune di giugno 2023 a settembre 2026 con lacune. 310 previsioni per mercato e orizzonte. Il piano mensile M termina all'apertura del piano successivo. Si verifica a parte l'orizzonte di 21 sedute.

Per ogni rosa segnaliamo i due rischi di errore più alti. Tutti i metodi hanno lo stesso numero di avvisi. Il rendimento non modifica la scelta. Sono errori direzionali, quindi anche una variazione molto piccola può contare come errore.

| M · 62 avvisi per metodo | Errori Q2 su 310 | Intercettati con l'incertezza Q2 | Con la base B | Con il completo C | Falsi allarmi C | Errori mancati C |
|---|---:|---:|---:|---:|---:|---:|
| USA | 150 | **34** | 31 | 31 | 31 | 119 |
| Europa | 123 | **29** | 26 | 26 | 36 | 97 |
| Trade Republic | 126 | **32** | 28 | 26 | 36 | 100 |

La probabilità implicita di errore è il minore tra la probabilità di rialzo di Q2 e il suo complemento. Su M, fra i due ETF con previsione più incerta, Q2 sbaglia il 54,8% delle volte negli USA, il 46,8% in Europa e il 51,6% su TR. Fra gli altri otto le quote sono 46,8%, 37,9% e 37,9%. Il divario si riduce con C a 2,0, 2,8 e 1,6 punti percentuali. Questo confronto descrittivo non dimostra che escludere quegli ETF migliori la strategia.

## La qualità delle probabilità

B stima il rischio d'errore usando la previsione, il rango, la titolarità e il contesto della rosa e del mercato. P aggiunge residuo, stabilità, persistenza, qualità e accordo con D. C aggiunge velocità, accelerazione, dispersione, energia della rotazione e deviazione dalla traiettoria prevista. Il segno positivo nella tabella indica un Brier più basso per C rispetto a B. Un millesimo equivale a 0,001 di errore quadratico sulla probabilità.

| Paniere | M · guadagno ×1000 e intervallo simultaneo 95% | M senza miglior mese | 21 sedute · guadagno ×1000 e intervallo simultaneo 95% |
|---|---:|---:|---:|
| USA | −2,16 [−12,27 / +7,95] | −4,25 | −3,21 [−9,81 / +3,38] |
| Europa | −1,41 [−11,81 / +8,99] | −2,66 | −7,87 [−19,29 / +3,54] |
| Trade Republic | +2,80 [−10,87 / +16,47] | +0,14 | −4,25 [−13,71 / +5,21] |

**Perché TR è fragile.** Il 2 febbraio 2024 Q2 sbaglia tutti e dieci i segni su TR. C segnala meglio una debolezza generalizzata e produce il 95,1% del guadagno cumulato di Brier rispetto a B. Tutti e tre i metodi centrano due errori su due quel giorno. Il 2 novembre 2023 C cambia entrambi gli avvisi di B e non individua alcuno dei cinque errori. B e incertezza Q2 ne trovano uno ciascuno. Con il seme 11 il beneficio medio mensile di C su TR cambia segno e scende a −3,36 millesimi. Con il seme 37 vale +2,76.

**Soglie.** Il primo requisito fallisce con 1 miglioramento su 6, nessun limite inferiore simultaneo positivo e nessun paniere con più errori intercettati da C rispetto a B su M. Nei sei confronti C contro P solo l'Europa mensile migliora. L'unico intervallo su 18 che esclude zero è sfavorevole al moto aggiuntivo, negli USA a 21 sedute. La candidatura fallisce, mentre rimane incerta l'esistenza di piccoli effetti. La scala indicativa per una potenza dell'80%, stimata con approssimazione normale e soglia simultanea, è fra 8,5 e 17,7 millesimi per C contro B. Le bande sono stime condizionate alle previsioni, con sole 31 origini comuni.

### Fase stabile e velocità

Nei casi con stabilità almeno mediana rispetto alla rosa, abbiamo distinto velocità media in modulo sotto la mediana del mese e almeno alla mediana. Le percentuali riportano gli errori direzionali di Q2 per osservazione. Il confronto richiede una misura completa della velocità e della stabilità.

| Paniere | M · lenta | M · attiva | 21 sedute · lenta | 21 sedute · attiva | Mancanti su 310 |
|---|---:|---:|---:|---:|---:|
| USA | 46/95 (48,4%) | 30/60 (50,0%) | 48/95 (50,5%) | 31/60 (51,7%) | 0 |
| Europa | 32/80 (40,0%) | 25/61 (41,0%) | 32/80 (40,0%) | 21/61 (34,4%) | 30 |
| TR | 29/82 (35,4%) | 27/63 (42,9%) | 33/82 (40,2%) | 18/63 (28,6%) | 31 |

La stabilità da sola può descrivere sia una fase ferma sia una in rotazione regolare. In Europa e su TR la relazione tra velocità ed errori cambia verso passando dal piano successivo a 21 sedute. Le soglie sono relative alla rosa, perciò la categoria lenta può includere una velocità diversa da zero.

### Importo dell'errore e titolari

La regressione ridge prevede il valore assoluto della differenza fra rendimento osservato e stima di Q2. A M la riduzione relativa dell'errore quadratico medio contro la base B è +0,33% USA, −4,01% Europa e +0,86% TR. A 21 sedute vale +1,57%, −0,22% e −0,79%. Sui soli due titolari, valutati singolarmente per 62 casi per mercato, il guadagno di Brier per il segno a M è +2,07, −11,10 e +9,40 millesimi. A 21 sedute peggiora ovunque. Vedi [importi](risultati/importi.csv) e [metriche per anno, campione e seme](risultati/metriche.csv).

## ET22B · Controllo esplorativo successivo

La probabilità implicita di errore di Q2 batte B e C nel Brier su tutti e sei i confronti. Tra il 66% e il 92% dello svantaggio mensile di C rispetto a Q2 dipende dallo scarto nella quota media di errori prevista per la rosa. Anche la parte residua, che misura le differenze interne alla rosa, peggiora ovunque. C tende a prevedere troppi errori a M, in particolare in Europa dove ne stima il 53,4% a fronte del 39,7% osservato.

Abbiamo bloccato la fiducia iniziale di Q2 e permesso alla logistica di correggerne solo il logit con fase e residuo. Rispetto all'incertezza di Q2 la riduzione del Brier a M è di −3,47 / −1,89 / +2,03 millesimi per USA, Europa e TR. Gli avvisi corretti diventano 29, 28 e 24 contro 34, 29 e 32. A 21 sedute il Brier peggiora ovunque. Tutti e sei gli intervalli includono zero. [Risultati](risultati/offset.csv) e [scomposizione mensile](risultati/offset_mese.csv).

## D della coppia · Solo storico

Conteggio separato sulla coppia equiponderata. I 48 segnali valutabili di ET20 includono 36 segni corretti. Su tutti i 242 piani con esito della coppia, 88 chiudono in calo e D ne anticipa 10. Gli altri 78 comprendono 9 previsioni di rialzo, 62 astensioni e 7 casi con dati insufficienti. Fra i 13 allarmi di calo ci sono 3 falsi positivi. Altri cinque piani hanno esito ignoto, incluso un allarme USA del 2 ottobre 2026.

| Paniere | Piani totali | Esiti noti | Segnali valutati | Calo previsto correttamente / cali | Falsi allarmi di calo |
|---|---:|---:|---:|---:|---:|
| USA | 82 | 81 | 15 | 2/26 | 2 |
| Europa | 83 | 80 | 15 | 4/28 | 1 |
| TR | 82 | 81 | 18 | 4/34 | 0 |

Il totale dei cali include le date di astensione e i casi con dati insufficienti. Non si può stimare la copertura generale dalle sole 48 occasioni con segnale. [Tutti i 247 piani](risultati/piani_D.csv) · [Conteggi](risultati/registro_D.csv). Nessuno di questi piani conta come nuovo per la verifica prospettica dei 24 piani per mercato.

## Replica e controlli

- [Protocollo ET22](https://github.com/AM1975MA/Test/blob/54be0aa79ed750b663a7cf369b251661e061aa25/docs/perseo/esperimenti/ET22_20261214_v1.md) e [controllo successivo](https://github.com/AM1975MA/Test/blob/2f5ad5e9da4fd543490335335dbad8dc59935af7/docs/perseo/esperimenti/ET22B_20261214_v1.md). Il genitore della scheda ET22 è `ebe40cb7ff30fa13f512f88ab8c75e30d5b61c4f`. La riga finale della scheda omette l'hash. Il registro e la storia Git lo identificano.
- [Previsioni e coefficienti](https://github.com/AM1975MA/Test/tree/10ef1f74273d19954267568535abc9c4ca865873/research/perseo_20261124/et/et22/risultati) · [Calcoli e verifiche](https://github.com/AM1975MA/Test/tree/8624784daa7dd77f4fd0e07046b49f56bf1a9e0a/research/perseo_20261124/et/et22) · [Bande di confidenza](risultati/bande.csv). Il confronto resta retrospettivo sugli stessi dati di ricerca di ET21. Prezzi rettificati fino all'apertura del 2 novembre 2026. Non sono certificate composizione storica, disponibilità e revisioni dei dati.
- Training dal 2022 con stime trimestrali crescenti da aprile 2023, solo su esiti precedenti all'inizio del trimestre. Bootstrap circolare sincronizzato per mese sui 18 scarti, 12.000 repliche con blocchi di sei mesi e controlli a tre e dodici, anche preservando i buchi. Nessuna stima di CAGR o simulazione di ordini.
- Le 3.760 previsioni Q2 di partenza sui due orizzonti coincidono con l'archivio per tutti e tre i semi. Ricostruzione delle variabili da sole 105 chiusure anteriori su 2.651 righe. ET22 emette 2.802 stime per seme comprese quelle senza esito. Cambiando artificialmente gli esiti non ancora maturi e i segnali dei trimestri successivi si ottengono previsioni identiche nei 30 controlli del seme principale.
- [Revisione separata](revisione/revisione.py) con seconda implementazione della fase e stima sui dieci originali. 7.800 probabilità confrontate, scarto massimo 1,47 × 10⁻⁹. Concordanza esatta dei conteggi di avvisi. Tutti i 17 file di risultati coincidono byte per byte dopo la replica completa in una directory distinta.

Con Python 3.12 su Linux, dalla cartella et22 nel ramo di ricerca, su una copia di lavoro, eseguire i comandi seguenti. La replica riscrive risultati e rapporto. Usa solo dati derivati già inclusi e due tabelle nella cartella sorella et21. Nessun accesso a servizi esterni durante i calcoli.

~~~sh
python3 -m pip install -r requirements.txt
sh replica.sh
sha256sum --quiet -c RISULTATI.sha256
~~~

Per ricostruire gli input e ripetere anche la revisione indipendente serve il pacchetto privato ET21 estratto, g++ con C++17 e OpenMP. Usare `sh replica.sh /percorso/et21`. Confrontare [impronte degli input](INPUT.sha256) e [manifesto dei pacchetti](../ARCHIVI.sha256). Le versioni delle librerie e l'ambiente numerico possono influire sugli ultimi decimali. Il test JavaScript in Node verifica i 186 piani. Il controllo grafico con Playwright è facoltativo e richiede un browser installato.
