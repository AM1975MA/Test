# Perseo U46 · Riferimento di mercato locale, previsione e diversificazione

28 novembre 2026

**U44 ha migliorato U38 negli USA anche sul conto integrale.** La validazione comune rimane negativa per il drawdown in Europa e Trade Republic. La ricostruzione U46 elimina i ticker imposti nelle decisioni e gira sui tre panieri dal 2020. Le sue versioni restano distanti da U38 nel CAGR. Dentro U46, quattro posizioni fisse migliorano crescita e drawdown rispetto a due in tutti e tre i panieri e in tutti gli scenari di esecuzione provati.

## U44 sul conto integrale

Dal 2 gennaio 2020 al 1º luglio 2026, 15 punti base per lato più un'unità monetaria per ordine. U44 segue U38 durante l'avvio e interviene dal primo fit utile. Negli USA il calendario U44 parte il 1º giugno 2022. In Europa e su Trade Republic la regola U44 estesa parte il 1º settembre 2022.

| Paniere | U38, CAGR / MaxDD | U44 locale, CAGR / MaxDD | Δ CAGR / Δ MaxDD |
|---|---:|---:|---:|
| USA | 43,89% / −26,49% | **47,16% / −22,35%** | **+3,27 / +4,14 pp** |
| Europa | 25,58% / −25,42% | 26,52% / −25,64% | +0,94 / −0,22 pp |
| Trade Republic | 28,61% / −26,58% | 28,71% / −26,95% | +0,10 / −0,36 pp |

A 30 punti base, U44 USA mantiene +3,17 punti di CAGR e +4,02 di MaxDD rispetto a U38. L'analisi U45 mostra la concentrazione del vantaggio di drawdown nella sostituzione con EWZ di marzo 2025. U44 resta un candidato USA. U38 resta il riferimento comune.

## Dove erano imposti i ticker

Il benchmark legacy è `SPY` negli USA, `SXR8.DE` in Europa e `IE00B5BMR087` in Trade Republic. Nei predecessori U20 e U38 i primi due entrano anche nel confronto fra mercato USA e strumenti europei usato per proiettare le scelte. I fallback e la difesa ereditano il riferimento o le destinazioni archiviate. Le proposte e le azioni difensive congelate contengono inoltre una struttura a due slot. Cambiare il solo benchmark nel report lascerebbe queste dipendenze nel motore.

U46 legge prezzi, date e appartenenza al paniere. Gli identificatori servono a leggere il catalogo, seguire la storia di ciascuno strumento e registrare gli ordini. Il saldo contabile rappresenta il cash. Se gli stessi prezzi vengono rietichettati, le scelte devono traslare con le colonne. Questa prova è stata eseguita su USA, Europa e Trade Republic. La stessa verifica cambia l'apertura e la chiusura del giorno di decisione e tronca tutte le quotazioni successive. Cluster, feature, previsioni e scelte alla data del test coincidono. I prezzi dell'apertura restano necessari per eseguire gli ordini.

## Indice del paniere

Ogni mese U46 guarda fino a 126 sedute all'indietro e richiede almeno 100 rendimenti osservati. L'indice equiponderato assegna lo stesso peso a ogni ETF idoneo. L'indice bilanciato raggruppa le serie con clustering a legame completo alla soglia di correlazione 0,80. Ogni gruppo riceve la stessa quota e, al suo interno, il peso dell'ETF è proporzionale all'inverso della radice della volatilità, con rapporto massimo quattro a uno. Il metodo riduce il peso dei duplicati a partire dai prezzi e costruisce un riferimento in valuta del paniere. Gli indici sono riferimenti teorici a pesi determinati mensilmente e applicati ai rendimenti giornalieri, senza costi. Rappresentano gli ETF disponibili nel catalogo, compresi settori, obbligazioni e materie prime. Un indice per capitalizzazione del mercato azionario richiederebbe pesi storici degli attivi sottostanti.

| Paniere | ETF idonei mediani | Cluster mediani | Peso mediano del cluster più grande, equiponderato → bilanciato | CAGR / MaxDD indice bilanciato |
|---|---:|---:|---:|---:|
| USA | 149 | 67 | 9,4% → 1,5% | 8,84% / −30,39% |
| Europa | 149 | 37 | 19,5% → 2,7% | 6,99% / −30,83% |
| Trade Republic | 940 | 208 | 9,2% → 0,5% | 5,30% / −22,67% |

Usare l'indice bilanciato al posto dell'equiponderato nel ranking di trend a due ETF riduce il CAGR di 0,99 punti negli USA, 0,59 in Europa e 3,42 su Trade Republic. Il confronto è sfavorevole anche per il MaxDD negli stessi tre casi. Come riferimento di rischio il bilanciamento rende esplicito il peso dei gruppi. L'uso per ordinare gli acquisti va giudicato con il risultato economico della strategia.

## Capacità predittiva

I fit usano esclusivamente esiti già maturati e danno a ogni mese lo stesso peso. Il modello comune al paniere stima il rendimento relativo a 5 e 21 aperture e le probabilità di crollo, rimbalzo, crescita e stagnazione. La versione individuale aggiunge la media regolarizzata dei residui storici di ciascun ETF ai soli rendimenti attesi. Una serie giovane riceve una correzione piccola o nulla. Durante l'avvio si usa il ranking di prezzo, così il conto conserva il 2020. Il primo fit è disponibile dal 1º luglio 2021 per USA e TR, dal 2 agosto 2021 per l'Europa.

Il rimbalzo richiede un calo iniziale di almeno il 6% e un guadagno a 21 sedute superiore al maggiore fra 2,5% e metà della volatilità attesa a 21 sedute. Negli altri casi, il crollo si verifica se un'apertura durante il ciclo perde più del maggiore fra 6% e 1,25 volte quella volatilità. Un guadagno sopra soglia senza crollo è crescita. Stagnazione comprende gli esiti residui. Le quattro etichette sono esclusive. Il rendimento relativo è misurato contro l'indice bilanciato e viene valutato separatamente.

| Paniere | Spearman medio trend → previsione individuale | AUC crollo | AUC rimbalzo su tutti gli ETF | AUC rimbalzo tra ETF già in calo ≥6% |
|---|---:|---:|---:|---:|
| USA | 0,009 → 0,053 | 0,541 | 0,926 | 0,500 |
| Europa | 0,010 → 0,036 | 0,597 | 0,881 | 0,449 |
| Trade Republic | 0,033 → 0,082 | 0,626 | 0,930 | 0,444 |

L'AUC globale del rimbalzo premia il riconoscimento del drawdown iniziale, che fa parte della definizione dell'evento. Fra titoli già scesi del 6% o più, il modello ha Brier peggiore della frequenza storica condizionata in tutti e tre i panieri. Anche per il crollo il Brier è leggermente peggiore del riferimento di frequenza in tutti e tre. La graduatoria media sale, ma il vantaggio a 21 sedute delle prime due scelte ha intervalli empirici che attraversano zero in ciascun paniere. Sui 58 mesi appaiati il segno diventa negativo in tutti e tre quando si omettono a posteriori i tre mesi migliori di ciascun mercato. I risultati su crescita, stagnazione, distribuzioni e singoli ETF sono nei CSV.

## Due, quattro o più posizioni

| Paniere | U46 due ETF, CAGR / MaxDD | U46 quattro ETF, CAGR / MaxDD | Δ CAGR / Δ MaxDD |
|---|---:|---:|---:|
| USA | 16,68% / −49,39% | 19,54% / −34,58% | +2,86 / +14,80 pp |
| Europa | 6,75% / −36,82% | 9,59% / −28,70% | +2,84 / +8,12 pp |
| Trade Republic | −1,51% / −52,50% | 5,12% / −42,84% | +6,64 / +9,66 pp |

Quattro batte due su **9 combinazioni su 9** fra panieri, costi ordinari, costi raddoppiati e ritardo di una seduta. L'effetto CAGR rimane incerto negli intervalli appaiati al 95% del caso ordinario. Gli ordini aumentano da 277 a 532 negli USA, da 269 a 526 in Europa e da 250 a 511 su TR. Il miglioramento del conto a quattro è quindi osservato dopo costi, a fronte di un turnover più alto.

Nell'approfondimento, i due titoli principali rimangono fissi. Estraendo casualmente i due aggiuntivi dai ranghi 3–12, la versione con i ranghi 3 e 4 originali supera per CAGR **12 controlli su 12 negli USA, 10 su 12 in Europa e 6 su 12 su TR**. Su TR tutti i 12 controlli casuali migliorano sia CAGR sia MaxDD rispetto alla versione a due. Su TR la replica favorisce soprattutto la diversificazione. Negli USA e in Europa c'è un'indicazione a favore della scelta dei ranghi 3 e 4 fra i dieci candidati aggiuntivi, con appena dodici estrazioni e intervalli appaiati ancora larghi.

La regola adattiva fino a sei titoli, basata sulla vicinanza dello score al migliore, tiene in media fra 2,47 e 3,00 posizioni. La regola alternativa che passa da due a quattro quando le prime due scelte sono nello stesso cluster si attiva in 25 mesi negli USA, 48 in Europa e 25 su TR. Il suo CAGR è 14,05%, 6,74% e 4,30%. Rimane sotto quattro fisse in tutti e tre. Il criterio dinamico testato quindi lascia esposizione concentrata nelle occasioni in cui la semplice regola a quattro si rivela più efficace.

## Veto cluster e difesa

Con il veto attivo servono almeno due cluster all'allocazione e ogni cluster può usare al massimo metà del capitale allocabile. Dove mancano alternative o un'apertura, la liquidità assorbe il peso residuo. I pesi di portafoglio possono variare fra due esecuzioni. Con la versione adattiva il peso medio del gruppo più grande passa dal 63,3% al 48,8% negli USA, dal 78,4% al 48,6% in Europa e dal 67,0% al 49,8% su TR. L'effetto economico è diverso. Il CAGR perde 4,93 punti negli USA e 3,13 in Europa, mentre guadagna 6,96 su TR. Su TR anche il MaxDD migliora di 11,69 punti.

| Veto con quattro ETF fissi contro quattro senza veto | Δ CAGR | Δ MaxDD |
|---|---:|---:|
| USA | −0,67 pp | +2,14 pp |
| Europa | −5,20 pp | +1,93 pp |
| Trade Republic | +1,34 pp | +5,17 pp |

Il segno dell'effetto sul rischio delle quattro posizioni con veto si conserva a 30 punti base e con un giorno di ritardo. Su TR si conserva anche il guadagno di CAGR. Il veto con difesa settimanale introduce molti più passaggi a cash. Con l'adattivo e il veto, la difesa scende a esposizione media del 72% USA, 72% Europa e 61% TR. In cambio la crescita cede in ciascun paniere contro il veto senza difesa. L'uscita a apertura successiva ha meccanica diversa dagli stop infragiornalieri archiviati in U38 e U44. Il confronto complessivo incorpora tale differenza.

## Esito sui periodi e limiti

| Paniere | CAGR 2020–2022 U38 / U44 / U46 quattro | CAGR 2023–luglio 2026 U38 / U44 / U46 quattro |
|---|---:|---:|
| USA | 33,51% / 35,18% / 10,85% | 53,46% / 58,30% / 27,56% |
| Europa | 9,67% / 10,55% / −4,47% | 41,08% / 42,08% / 23,30% |
| Trade Republic | 1,65% / 0,50% / −1,72% | 57,42% / 59,18% / 11,38% |

Tutti i portafogli U46 hanno 78 piani mensili e tre scenari di esecuzione. La nota sul calendario documenta la prima esecuzione e il recupero causale delle chiusure mancanti. La correzione è stata applicata prima di generare le tabelle definitive. Il fit non usa dati futuri. I cataloghi archiviati, i prezzi rettificati, l'assenza di una maschera indipendente di osservabilità USA e la liquidità dei fondi limitano l'interpretazione come verifica prospettica. Le maschere disponibili sono applicate. Con i cataloghi originali il periodo comune termina il 1º luglio 2026. Il replay non introduce ordini reali né nuovi dati dai panieri ridotti.

**Decisione di ricerca.** Conservare U44 come candidato USA e U38 come riferimento comune. U46 dimostra come costruire un motore senza ticker privilegiati ma lascia aperta la sostituzione di U38. Le quattro posizioni fisse sono l'unica modifica U46 qui verificata con vantaggio di CAGR e MaxDD su tutti e tre i panieri e in tutti gli scenari rispetto al controllo corrispondente a due ETF. Il veto è un vincolo di concentrazione misurabile, con un compromesso di rendimento da fissare prima di un'eventuale promozione. Il test condizionale sul rimbalzo identifica dove manca la capacità predittiva richiesta.

[Verifica U45](https://chatgpt.com/library?file_id=libfile_fde3_f-e404ff03002c8191b0fcb5625b5600c4_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Riferimento U38](https://chatgpt.com/library?file_id=libfile_fde3_f-925de2588cd0819197ed86770746610f_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Dati U19](https://chatgpt.com/library?file_id=libfile_fde3_f-2233b3f9f4fc8191b432bb56ec5d1a8d_549d1bce98388191a0aeb13709c4eff9&account_id=personal).
