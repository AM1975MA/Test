# ET187 · Verifiche e limiti

## Sequenza delle prove

La domanda iniziale riguarda la capacità di evitare i falsi allarmi provocati dai recuperi e il beneficio di un'azione comprensivo del rientro. Il disegno è stato fissato prima del nuovo calcolo, su una storia già esplorata da ET186. La prova principale confronta C con DIN. I due approfondimenti sono nati dopo aver letto le diagnosi. Non sono repliche indipendenti.

| Passaggio | Documento o codice fissato | Risultati |
|:---|:---|:---|
| Prova principale | [Piano](https://github.com/AM1975MA/Test/commit/62254f072be5c02652615fbe1e720430c614221e) e [motore](https://github.com/AM1975MA/Test/commit/96fc462ce13aba8a3a52422d940d00eb81edec22) | [Primi dieci conti per gruppo](https://github.com/AM1975MA/Test/commit/c9d39ff4c46c4719130ce7a718501e2eb7129112) |
| Incroci successivi | [Matrice](https://github.com/AM1975MA/Test/commit/24ecbba34cabf008f0e2b42488cc8c0faa164385) | [Cinque celle aggiunte](https://github.com/AM1975MA/Test/commit/f6f21473e73f75ae55f58a7e8b1eaa8dc10c9819) |
| Calendario | [Ipotesi di una settimana](https://github.com/AM1975MA/Test/commit/8f4efe2f07829cee81d2c68ffa9cf8274cf5816e) | [Tre regole aggiunte](https://github.com/AM1975MA/Test/commit/fd2b2f2f407fdd9da7d6ee81566087ec9d317452) |

## Cronologia e statistica

Per ogni area, 210 panieri di sviluppo e 90 di verifica. La storia delle azioni isolate parte nel gennaio 2022. I modelli si aggiornano a inizio mese e apprendono sui soli esempi del gruppo di sviluppo con esito già maturato. Le 306 stime corrispondono a tre compiti, tre aree e 34 mesi. La persistenza guarda la quinta apertura anche in caso di rinnovo anticipato. La previsione di valore usa la prima apertura dopo il ripristino. La data effettiva del prossimo piano non entra nelle caratteristiche. O_7 usa solo data corrente e presenza di un primo piano mensile già attivo. Un ritardo dell'esecuzione o un piano inatteso può abbreviare la finestra utile.

Bande al 95% da 4.000 ricampionamenti circolari di mesi comuni per ciascuna lunghezza di blocco (6 mesi principale, 3 e 12 come controlli). La correzione usa il massimo scarto standardizzato della famiglia, con i confronti TR e complessivi insieme. Le famiglie economiche hanno 34, 30 e 12 confronti distinti. Tutte le bande economiche includono zero a tutte le lunghezze. Per le previsioni, i 12 confronti a sei mesi includono zero. Solo l'errore dei pesi contro zero sul totale a 12 mesi lo esclude. Il dato isolato non prova un miglioramento economico. Nessuna correzione recupera la novità di uno storico riutilizzato.

Le bande condizionano sui percorsi osservati. Non rifanno selezione, addestramento e scelta delle ipotesi. Le omissioni dei mesi migliori mantengono le decisioni. Con 34 mesi, shock comuni, panieri sovrapposti e una strategia sensibile alla data, contare le vittorie fra panieri come eventi indipendenti produrrebbe eccessiva sicurezza. I risultati restano sensibili agli universi disponibili, alla qualità delle aperture e all'idoneità storica degli ETF del progetto. Il rischio misurato alle aperture può omettere perdite intragiornaliere.

## Contabilità e riproducibilità

| Gruppo | Percorsi nei quattro scenari | Eseguiti simulati | Massimo errore sul patrimonio |
|:---|---:|---:|---:|
| [Principale](out/audit.csv) | 10.920 | 4.584.976 | 2,62 × 10⁻¹⁰ |
| [Incroci](extra/audit.csv) | 5.460 | 2.321.076 | 2,62 × 10⁻¹⁰ |
| [Calendario](tempo/audit.csv) | 3.276 | 1.390.150 | 2,62 × 10⁻¹⁰ |

Una seconda verifica su TR ha ricostruito 102 regressioni, 3.640 percorsi principali dai loro 1.690.592 eseguiti e 1.092 percorsi del calendario da 511.848 eseguiti. Ha controllato le 34 bande economiche principali e le 12 del calendario partendo dai patrimoni giornalieri. Gli scarti sulle bande sono inferiori a 6 × 10⁻¹⁵. Lo scarto sul patrimonio nel controllo indipendente del calendario non supera 2,04 × 10⁻¹⁰. La replica da archivi verificati ha riprodotto i file di risultato e le matrici individuali byte per byte.

Durante lo sviluppo dell'estensione, un'importazione con nomi coincidenti ha riscritto un aggregato nella sola copia di lavoro di ET186. Ripristinata la copia dall'archivio originale, resi espliciti i riferimenti e ricontrollate le impronte del ciclo precedente nelle due repliche. L'archivio originale e il ramo ET186 sono rimasti integri.

## Decisione

Il requisito di almeno un punto di beneficio pratico e al massimo un punto di perdita aggiuntiva rispetto a UNICA, in ogni scenario per il rischio, si applica al singolo conto. Il catalogo TR non passa il controllo di rischio con O_7 o PO_7. Lo studio prospettico e L03/P01 restano distinti e aperti. Il confronto storico è concluso. Nessun aggiornamento operativo.
