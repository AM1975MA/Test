# L04P9 · Quali ETF si muoveranno di più e in quale direzione?

**La rete impara a riconoscere il rischio di un movimento estremo. Su TR, ogni 100 estremi reali ne individua circa 28 con il segno giusto, ne indica 38 al contrario e ne lascia 34 nella classe centrale.** Le relazioni apprese tra ETF non superano in modo affidabile i confronti più semplici. Restano invariati S, F7 e UNICA.

24 dicembre 2026 · [Piano registrato](https://github.com/AM1975MA/Test/blob/459b8481b8b5bdf36d9c2c3a9a404ca3ff937c55/research/perseo_20261124/et/l04p9/PIANO.md) · [Congelamento delle previsioni](https://github.com/AM1975MA/Test/commit/4a210765af4a7fdbd27718383353c006a86bc74f) · [Metodo e replica](https://github.com/AM1975MA/Test/blob/4a210765af4a7fdbd27718383353c006a86bc74f/research/perseo_20261124/et/l04p9/METODO.md)

## 1. Campione e obiettivo

Previsione per ogni ETF all'apertura, con dati fino alla chiusura precedente. La rete assegna probabilità a tre classi di rendimento fino alla ventesima chiusura. Un ribasso è pari o inferiore a −3%, un rialzo è pari o superiore a +3%. Tutto il resto è centrale. L'addestramento usa finestre giornaliere sovrapposte. Il test esterno conserva i 34 rinnovi mensili da gennaio 2024 a ottobre 2026. Si procede in ordine temporale, scegliendo calibrazione e regola di decisione solo su previsioni interne con esito già noto.

| Area | ETF previsti | Con esiti | Esempi finali | Sedute di training | Previsioni | Valutabili |
|---|---:|---:|---:|---:|---:|---:|
| TR | 1.740 | 1.632 | 1.568.299 | 1.928 | 47.450 | 37.456 |
| USA | 76 | 76 | 375.944 | 5.702 | 2.584 | 2.584 |
| EU | 157 | 155 | 352.699 | 4.232 | 5.054 | 4.660 |

**2.296.942 esempi ETF-giorno** nell'ultimo addestramento delle tre aree, contando una volta ogni coppia area, ETF e data. I rendimenti sovrapposti e i mercati condivisi riducono l'informazione indipendente. Il catalogo precedente ad aprile 2022 è ricostruito dalle serie disponibili, con possibile distorsione da sopravvivenza. Lo storico è già stato studiato e rivisto.

Ogni ticker del rinnovo riceve una previsione, inclusi quelli senza esito verificabile. Occorrono prezzi validi agli estremi e 20 sedute con volume positivo per misurare il risultato. Su TR, 62 identificativi previsti non hanno esempi propri validi neppure all'ultimo addestramento e dipendono dai parametri condivisi. Solo 259 su 1.740 hanno almeno cinque estremi per ciascun segno nel test. Il dettaglio individuale serve a verificare la copertura. Sarebbe prematuro selezionare i ticker migliori.

## 2. Che cosa apprende la rete

Per ogni area una rete condivisa elabora la sequenza di ogni ETF e gli andamenti di tutti gli altri ETF attivi della stessa area, con attenzione appresa e correlazioni a ritardi di 0, 1 e 5 sedute. Due inizializzazioni per ciascuna delle quattro varianti, 24 addestramenti. La tabella mostra il Brier multiclasse sulle date esterne. Un valore più basso indica probabilità migliori.

| Area | Pesi iniziali | Etichette mescolate nella data | Frequenze storiche | Rete completa | Solo ETF | Media degli altri |
|---|---:|---:|---:|---:|---:|---:|
| TR | 0,6837 | 0,5421 | 0,5162 | 0,4759 | 0,4582 | 0,4562 |
| USA | 0,6819 | 0,5928 | 0,5900 | 0,5212 | 0,5191 | 0,5219 |
| EU | 0,6868 | 0,5142 | 0,5161 | 0,4807 | 0,4762 | 0,4726 |

I primi tre confronti superano i criteri di apprendimento in ogni area. Su TR la riduzione del Brier rispetto alle etichette mescolate è 0,0662, con intervallo simultaneo da 0,0363 a 0,0909 per blocchi di sei mesi. Prima della calibrazione la rete completa batte il controllo mescolato in 32 mesi su 34 su TR, 33 su USA e 26 su EU. Anche la rete con etichette mescolate riduce la perdita di addestramento. È il confronto sulle date successive a documentare l'apprendimento utile.

**Epoche.** Otto passaggi iniziali, poi un passaggio sull'intera storia ammessa a ogni rinnovo, mantenendo pesi e ottimizzatore. Si arriva a 19 epoche cumulative al primo test esterno e a 52 all'ultimo, con 7.299 aggiornamenti per percorso TR, 1.899 USA e 2.214 EU. I dati più recenti partecipano a meno passaggi. Il test non stabilisce il numero ottimale di epoche.

## 3. Evento e segno

L'AUC evento indica quanto bene la rete ordina, nello stesso mese, un ETF che si muoverà almeno del 3% rispetto a uno che resterà al centro. L'AUC segno confronta un estremo positivo con uno negativo, usando la probabilità condizionata di rialzo. Vale 0,5 per un ordinamento casuale. I tre valori percentuali successivi ripartiscono tutti gli estremi reali. La precisione finale usa come denominatore gli allarmi emessi. Ogni data ha pari peso.

| Area | AUC evento | AUC segno | Segno giusto | Opposto | Mancato | Precisione con segno |
|---|---:|---:|---:|---:|---:|---:|
| TR | 0,764 | 0,531 | 27,71% | 38,01% | 34,28% | 22,20% |
| USA | 0,751 | 0,590 | 39,08% | 40,19% | 20,73% | 28,68% |
| EU | 0,724 | 0,362 | 24,40% | 17,99% | 57,61% | 25,27% |

L'analisi aggiuntiva delle AUC usa 10.000 repliche per blocchi di 3 e 6 mesi, correzione su otto confronti per area, campione e lunghezza. Sul segno ci sono 34 mesi confrontabili su TR, 32 su USA e 29 su EU. Su TR l'intervallo a sei mesi va da 0,440 a 0,606. Su USA il limite inferiore scende a 0,493 con blocchi di tre mesi. Su EU l'ordinamento è inverso in entrambe le analisi. Invertirlo dopo aver visto gli esiti richiederebbe una verifica su dati nuovi.

**Errore prevalente su TR.** La regola di classificazione indica ribasso nel 29,18% dei casi contro il 10,69% osservato e rialzo nel 14,87% contro il 24,60% osservato. Nei conteggi grezzi, 3.912 rialzi finiscono tra i ribassi e 1.040 ribassi tra i rialzi. Altri 7.957 allarmi riguardano esiti centrali. Questi sono errori sulla classe del rendimento futuro, distinti dai cambi di regime di L04P7.

## 4. Quanto aggiungono le relazioni tra ticker

La BA3 è la media dei richiami delle tre classi. Il riferimento uniforme è 33,33%. Per attribuire un beneficio alle relazioni, la rete completa deve superare entrambe le alternative su BA3 e Brier. Nessuna area supera questo criterio.

| Area | BA3 completa | BA3 solo ETF | BA3 media altri | BA3 L04P8 GD | BA3 completa su finestre distanziate |
|---|---:|---:|---:|---:|---:|
| TR | 44,17% | 45,25% | 47,07% | 46,90% | 44,34% |
| USA | 44,57% | 43,91% | 45,01% | 41,70% | 45,34% |
| EU | 39,56% | 38,17% | 37,81% | 38,51% | 39,16% |

Su TR il modello che usa solo l'ETF coglie il 38,26% degli estremi con il segno corretto, la media degli altri il 35,59%. La rete completa perde 2,90 punti di BA3 rispetto alla media e peggiora il Brier di 0,0196. La BA3 della rete completa varia dal 49,88% nel 2024 al 35,67% nel 2025 e al 48,72% nei primi dieci mesi del 2026. Rispetto a L04P8 cambiano insieme dati, architettura e addestramento. La differenza non isola l'effetto delle finestre giornaliere.

**Sensibilità all'inizializzazione.** All'ultimo rinnovo TR sono attive tutte le 2.479.050 coppie dirette tra 1.575 ETF, contro 5.700 coppie USA e 22.952 EU. Il massimo scarto fra calcolo diretto e implicito è inferiore a 0,0000004. Per il ticker mediano TR i dieci maggiori pesi appresi assorbono il 3,99% con il seme 147 e l'82,41% con il 347. Il secondo seme chiude con perdita di addestramento minore (0,684 contro 0,776) e Brier esterno peggiore (0,5023 contro 0,4630). Il dato di concentrazione riguarda l'ultima data. La valutazione principale mantiene la combinazione prefissata dei due semi.

**Panieri.** In ciascuna area, in 90 panieri su 90 la rete completa migliora il Brier rispetto alle frequenze. In nessuno dei 90 batte entrambe le alternative su entrambe le metriche del catalogo. Sul solo decile A2 la BA3 è 39,07% TR, 35,13% USA e 41,81% EU. Su TR il richiamo dei ribassi sale al 74,55% e quello dei rialzi resta al 27,78%. I panieri riutilizzano le stesse previsioni e si sovrappongono.

## 5. Decisione e tracciabilità

Conservare il rischio di estremo come ipotesi da approfondire. Per un eventuale test successivo separare esplicitamente la probabilità di estremo dalla probabilità di rialzo dato un estremo, mantenere i due controlli semplici e verificare su nuove date. Nessun uso operativo del segno.

Le verifiche coprono le informazioni disponibili a ciascuna apertura, il confronto numerico dei gradienti, 714 scelte di validazione interna, 54 serie di metriche e i totali individuali. Il repository contiene codice, piano, impronte, tabelle per mese, anno, classe, inizializzazione e controlli. Nell'archivio privato sono inclusi gli input, i pesi finali, le probabilità congelate e i dettagli per ETF. Il pacchetto contiene anche il rapporto HTML e il CSV individuale con colonne G (rete completa), D (solo ETF) e U (media degli altri).
