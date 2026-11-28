# Perseo U47 · Verifica dei tre miglioramenti su U44

28 novembre 2026

**U44 resta il riferimento.** Aggiungere due ETF riduce il CAGR in tutti e tre i panieri anche lasciando il 70% della quota ai titoli originali. Il nuovo modello di decisione fra sostituzione e riduzione perde in tutti e tre nello scenario principale. La sostituzione del benchmark nella sola conferma di rientro ha effetti piccoli e di segno diverso.

## Valutazione dell'overfitting

**Il rischio è alto nella scelta delle varianti.** Il principale problema è il riuso del periodo 2020–2026 per generare, confrontare e scartare molte ipotesi. Il disegno causale protegge dall'uso anticipato delle osservazioni. La scelta dell'architettura può tuttavia catturare rumore storico anche con fit cronologici corretti. USA, Europa e Trade Republic condividono molti shock. Le varianti sui costi e sul ritardo riusano le stesse decisioni. Una conta delle combinazioni vinte non è una conta di prove indipendenti.

Il vantaggio di U44 rispetto a U38 ha intervalli al 95% del rendimento logaritmico annualizzato che attraversano zero nei tre panieri. Su TR a 30 pb il guadagno di CAGR è solo +0,02 punti. Nella finestra comune dopo l'avvio, omettere la sostituzione EWZ di marzo 2025 annulla quasi il vantaggio di drawdown USA. U44 resta il riferimento scelto per il compromesso storico, con forza dell'evidenza diversa per paniere. Gli archivi disponibili non permettono di quantificare una probabilità credibile che l'intera campagna sia sovraottimizzata o di dichiarare un intervallo prospettico intatto.

Il protocollo U47 fissa prima del calcolo varianti e soglie. Per l'inferenza i 78 mesi vengono ricampionati a blocchi sincronizzati di sei mesi tra tutte le varianti e i mercati. Nessun vantaggio positivo supera il limite inferiore simultaneo al 95% nei confronti della famiglia U47. Gli intervalli riguardano questa famiglia definita e lo storico già esplorato.

## Periodo e controlli

Tutti i conti vanno dal 2 gennaio 2020 all'apertura del 1º luglio 2026, con i panieri originali USA149, Europa165 e Trade Republic1846. Il caso principale include 15 punti base per lato più un'unità monetaria per ordine. Gli altri tre casi usano 30 punti base, un ritardo di una seduta e un ritardo con 30 punti base, 100 punti base sugli stop e una seduta aggiuntiva alla conferma di rientro. Nei ritardi le decisioni U44 del rispettivo costo base sono congelate e spostate prima del replay. U44 viene ricostruita giorno per giorno e coincide con U46 nelle sei combinazioni tra mercato e costo. Sono stati ricontrollati CAGR e MaxDD di 162 curve, 492 previsioni con maturità strettamente precedente e 792 rami appaiati per la decisione economica.

| Paniere | U44 CAGR / MaxDD | Quattro uguali CAGR / MaxDD | Quattro 35/35/15/15 CAGR / MaxDD |
|---|---:|---:|---:|
| USA | **47,16% / −22,35%** | 32,28% / −25,76% | 38,90% / −21,48% |
| Europa | **26,52% / −25,64%** | 21,13% / −24,23% | 23,40% / −24,39% |
| Trade Republic | **28,71% / −26,95%** | 22,05% / −31,17% | 24,52% / −25,62% |

## Che cosa succede allargando a quattro

La quota delle posizioni U44 riallocabile viene mantenuta dopo i blocchi e prima degli ordini. La quota benchmark di ripiego e la parte difensiva restano quelle del motore. Gli stop, i rientri e il costo operano su tutti i titoli effettivamente detenuti. Il profilo di concentrazione migliora, ma la diversa composizione del portafoglio può cambiare il percorso effettivo di stop e disponibilità.

| Paniere | Mesi con quattro pesi uguali | Ordini U44 → quattro | Stop U44 → quattro | Peso medio del cluster maggiore, prima → dopo |
|---|---:|---:|---:|---:|
| USA | 77 | 667 → 1.444 | 87 → 150 | 56,7% → 42,4% |
| Europa | 65 | 489 → 899 | 28 → 45 | 60,7% → 53,4% |
| Trade Republic | 58 | 609 → 1.146 | 50 → 92 | 60,8% → 51,7% |

La concentrazione è calcolata nei giorni in cui si può assegnare ciascuna posizione primaria detenuta a un cluster noto. L'esposizione media effettiva cambia poco con quattro uguali. Passa da 89,5% a 89,0% negli USA, da 94,6% a 93,7% in Europa e da 92,6% a 92,2% su TR. Le quattro posizioni uguali e la ripartizione 35/35/15/15 perdono CAGR in tutti i dodici confronti per ciascuna variante, fra tre panieri e quattro scenari. La seconda migliora il drawdown nominale di circa un punto in ciascun mercato. A 30 pb su TR il drawdown della stessa variante peggiora di 4,76 punti.

Nessuna delle 36 coppie aggiuntive sorteggiate sulle stesse date supera U44 per CAGR. La graduatoria batte 5 su 12 delle coppie casuali negli USA, 10 su 12 in Europa e 9 su 12 su TR. In Europa e TR la graduatoria seleziona meglio della maggior parte dei controlli casuali, ma anche quella scelta diluisce la performance del paio originario. Preferenza per cluster differenti e tetto del 50% non recuperano il CAGR. L'omissione del ciclo migliore della variante a quattro pesi uguali peggiora il delta CAGR su ciascun mercato. Le date omesse sono ottobre 2025 USA, novembre 2020 Europa e aprile 2026 TR. Il risultato di U46 era quindi dipendente dalla strategia su cui interveniva.

## Scelta, riduzione e conferma del rientro

| Braccio, delta rispetto a U44 | USA CAGR / MaxDD | Europa CAGR / MaxDD | Trade Republic CAGR / MaxDD |
|---|---:|---:|---:|
| Decisione addestrata 5 o 10 sedute | −2,76 / 0,00 pp | −1,10 / −0,36 pp | −3,51 / −2,84 pp |
| Dimezzamento semplice su calo | −0,72 / 0,00 pp | −0,76 / +0,15 pp | +0,75 / +2,27 pp |
| Rientro con indice equiponderato | −0,05 / 0,00 pp | −0,12 / −0,21 pp | +0,06 / −0,12 pp |
| Rientro con indice bilanciato | −0,05 / 0,00 pp | −0,12 / −0,21 pp | −0,25 / −0,12 pp |

Il modello addestrato seleziona 45 interventi. In 17 rami il valore finale è più alto di U44. Il dimezzamento semplice su TR passa da +0,75 a −0,23 punti di CAGR con una seduta di ritardo, pur conservando un miglioramento del MaxDD. Il dato indica una possibile riduzione del rischio su TR, senza evidenza sufficiente per una regola comune. Con il nuovo indice il rientro cambia in pochi casi e il vantaggio sul conto è vicino a zero. Questo test sostituisce il riferimento nella conferma relativa del rientro. La soglia dello stop e la quota di ripiego investita restano quelle di U44.

## Decisione

Conservare U44 e le soglie già fissate. Nessuna variante U47 giustifica un nuovo cambio di riferimento. Per misurare l'overfitting residuo serve far partire U44 e una variante specificata prima dell'osservazione sullo stesso flusso nuovo dei tre panieri. L'intero 2020–luglio 2026 rimane il controllo storico. La comparabilità recente si ferma al 1º luglio 2026 con il catalogo TR originale. Le quotazioni rettificate e le maschere archiviate mantengono i limiti di osservabilità documentati nei rapporti precedenti.
