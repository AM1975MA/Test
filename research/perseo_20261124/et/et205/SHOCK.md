# ET205 · Verifica indipendente degli allarmi sistemici

[Piano](PIANO.md) · [Codice indipendente](verifica_shock.py) · [Riepilogo](out/check_shock.csv) · [Date](out/check_shock_date.csv) · [Prime differenze sul catalogo](out/check_shock_catalogo.csv)

**Esito.** La ricostruzione delle attivazioni coincide con le tracce dei motori nei 9.100 percorsi comprensivi di A, C, V, S e T. A parità di pesi eseguiti ho controllato 3.640 confronti appaiati, includendo i due incroci V→S e T→C, i quattro scenari e i cinque conti. Negli 888 confronti con attivazioni identiche, gli eseguiti simulati, gli avvisi applicati e il patrimonio coincidono esattamente. Le attivazioni divergono in 2.752 confronti e gli eseguiti cambiano in 2.520. Il calendario degli avvisi O_7 applicati resta uguale in ogni coppia. I conteggi comprendono percorsi correlati e ripetuti in più scenari.

## Disponibilità e controllo delle sequenze

Dalla radice della replica eseguire `python et205/verifica_shock.py` dopo i motori. Il controllo usa i piani congelati di ET204 e le matrici storiche dei tre mercati, senza richiamare il calcolo di ET205. Verifica identificativi, modalità, pesi, avvisi e calendario. Il sensore di S coincide con C e quello di T con V. Gli obiettivi di S coincidono con V e quelli di T con C.

Alla seduta di esecuzione k si usa il piano h pari a k meno il ritardo. Il divario ponderato impiega il dato della seduta h−1 e i pesi di lettura del piano h. Si attiva la protezione con ud1 almeno al 70% e divario pari o inferiore a −3,2%, oppure con uneg almeno al 75% e divario pari o inferiore a −4,4%. L'ultima apertura serve solo alla valorizzazione. Il controllo ricostruisce le soglie dai dati del progetto. Restano da verificare le revisioni dei dati e la loro disponibilità effettiva sul mercato.

Nessun eseguito o avviso applicato diverge prima del primo allarme differente. Il patrimonio coincide esattamente fino all'apertura di quella seduta inclusa. Per datare il primo scostamento del patrimonio dopo gli eseguiti ho escluso scarti fino a 10⁻⁸ unità di conto. Il maggiore arrotondamento osservato fino all'apertura del primo eseguito divergente è 3,64 × 10⁻¹².

## Da V a S, scenario base sui 90 panieri

| Conto | Attivazioni V | Attivazioni S | Date con differenze | Panieri con allarmi diversi | Panieri con eseguiti diversi | Eseguiti diversi al primo allarme divergente |
|---|---:|---:|---:|---:|---:|---:|
| P | 55 | 413 | 12 | 86 | 86 | 36 |
| L | 55 | 413 | 12 | 86 | 86 | 37 |
| D2 TR | 55 | 413 | 12 | 86 | 86 | 37 |
| D2 EU | 190 | 190 | 0 | 0 | 0 | 0 |
| D2 USA | 227 | 360 | 4 | 82 | 54 | 41 |

I 358 allarmi aggiuntivi TR includono 207 attivazioni in tre sole sedute, il 4, l'8 e il 10 aprile 2025. Questo 57,82% misura una concentrazione dei segnali. Il contributo economico delle tre sedute richiederebbe una verifica separata.

**Cataloghi interi.** In TR il dato del 7 aprile 2025 determina l'8 aprile un divario pari a −4,61% con i pesi di C e −2,51% con quelli di V. Il primo eseguito simulato differente cade il 9 aprile e il patrimonio diverge all'apertura del 10 aprile. In EU il percorso rimane identico. Negli USA il 7 aprile si aggiunge un segnale senza alcun effetto sugli eseguiti del catalogo. Queste date si riferiscono allo scenario base. Una cella vuota nelle colonne delle prime date indica assenza di divergenza.
