# ET203 · Verifica indipendente delle sostituzioni di X

Dalla cartella lab, dopo la creazione delle coppie, eseguire `python et203/verifica_scelte.py`. Il [controllo](verifica_scelte.py) usa le graduatorie ORIG originali, le disponibilità di ET119, i prezzi e i volumi del progetto, i panieri congelati, le famiglie e le liste di ET202B. Ricostruisce C e D partendo dai titolari del piano A della prova precedente, ramo NO_CLUSTER, prima dei pesi. Non importa il generatore ET203. Restano comuni le stime e la storia delle liste. Il controllo riguarda la scelta dei nomi. Pesi, stop, eseguiti e saldi richiedono la verifica contabile separata.

## Titolari confermati

- A e B coincidono con i piani N di ET202B. Ogni volta che A conferma un codice, il controllo conserva il titolare associato, incluso in caso di cambio di lato. Ad ogni posto nuovo verifica il primo compatibile, i vincoli di famiglia, il numero di candidati disponibili, l'appartenenza a B, la posizione del prescelto e le eventuali deroghe. Il controllo rilegge lo stato alla data del piano prima di valutare il rendimento futuro.
- I registri coincidono per 20.202 piani C e D nelle tre aree, cataloghi e 90 panieri. Su 40.404 posti, 27.146 sono nuove proposte di A e 13.258 conferme del titolare associato. Nessuna deroga per assenza di alternative in B. Per ogni coppia ordinata uguale ad A è verificata anche l'identità delle 14 colonne del piano N.
- Sul catalogo TR A propone 64 nuovi codici, contando le occorrenze, e conferma 22 posizioni nei 43 piani, di cui 8 cambiano lato. C modifica 19 proposte su 64 e D ne modifica 10. C in un caso riutilizza un codice già presente nel piano precedente. D accetta 9 nuove proposte fuori B. I piani con coppia diversa da A sono 20 per C e 12 per D. Entrambe cambiano coppia in 41 dei 43 piani, come A. Fra i 90 panieri TR in C si contano 48 conferme fuori B e in D 208. [Piani e copertura](out/scelte_piani.csv)

## Esiti lordi a 20 sedute

Un evento corrisponde a un posto nuovo di A assegnato a un codice diverso. I piani successivi che conservano il posto non vengono contati una seconda volta. Si confrontano i rendimenti semplici fra apertura del piano e apertura di 20 sedute dopo, utilizzando le serie rettificate D2 con entrambe le aperture osservate per entrambi i codici. Le differenze sono in frazioni nei CSV. Sono diagnosi per proposta a peso uguale, senza inferire rendimento del conto o esecuzione. [Dettaglio aggregato](out/scelte_esiti.csv)

| Catalogo | Variante | Valutabili / modifiche | Migliori | Scarto medio in punti | Mediano |
|---|---|---:|---:|---:|---:|
| TR | C | 19/19 | 9 | −0,05 | −1,25 |
| TR | D | 10/10 | 5 | +1,22 | −0,60 |
| EU | C | 17/17 | 6 | −1,47 | −1,25 |
| EU | D | 5/5 | 3 | +0,30 | +0,88 |
| USA | C | 23/23 | 8 | −3,05 | −2,13 |
| USA | D | 13/13 | 5 | −3,97 | −1,84 |

Sul catalogo TR per D lo scarto medio diventa −2,24 punti togliendo il singolo caso più favorevole del 2 aprile 2026. Anche per C la migliore e la peggiore sostituzione, rispettivamente +32,40 e −39,72 punti, sono molto ampie. Il peggior episodio è il 4 settembre 2024. [Sensibilità esplorativa](out/scelte_sensibilita.csv) distingue i cambi senza riuso di un codice già in coppia, i casi in cui la proposta originale è compatibile e quelli in cui la lista modifica il primo candidato compatibile.

Sui 90 panieri TR sono valutabili 1.906 confronti su 1.912 per C e 903 su 904 per D. Mancano rispettivamente 6 e 1 esiti del codice originario. Le medie dei confronti disponibili sono +2,20 e +2,96 punti. Contando una sola volta ogni terna data, codice originale e sostituto, rimangono 450 e 215 esiti distinti con +2,56 e +2,19 punti medi. In EU e USA le medie deduplicate sono negative per entrambe le varianti. Le finestre possono sovrapporsi e i panieri condividono titoli e date.

Il file privato `tmp203/cambi.csv` conserva separatamente i dettagli. Il codice in originale è quello di A, il sostituto è in alternativa, gli indici sono riferiti alle colonne del mercato. Il paniere 90 identifica il catalogo. Il lato 1 o 2 indica l'ordine della proposta prima di applicare i pesi.
