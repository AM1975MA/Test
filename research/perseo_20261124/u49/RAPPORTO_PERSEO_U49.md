# Perseo U49 · Quando il secondo ETF è battibile

28 novembre 2026

**Il margine economico esiste. Il filtro U49 non lo individua con continuità nei tre panieri e U44 resta il riferimento.** Il modello condiviso apre due sostituzioni negli USA, nessuna in Europa e Trade Republic. Negli USA guadagna 0,47 punti di CAGR nello scenario ordinario. Omettendo il cambio più favorevole perde 0,34 punti rispetto a U44.

## Metodo e copertura

I conti coprono l'intero periodo dal 2 gennaio 2020 all'apertura del 1º luglio 2026. Panieri originali USA149, Europa165 e Trade Republic1846. Costi ordinari di 15 punti base per lato e un'unità monetaria per ordine. Negli altri scenari si raddoppia il costo, si ritarda di una seduta il piano fissato o si applica lo stress congiunto. Si conserva la prima posizione di U44 e il suo budget di rischio. Il secondo può essere sostituito dal migliore candidato ammissibile secondo la graduatoria nativa. La decisione viene finanziata dalla quota del secondo ETF, con gli stessi stop, rientri e vincoli sulle quotazioni. I conti seguono U44 prima del fit o in assenza di un segnale.

Ogni stato appaiato parte dallo stesso conto U44 prima degli ordini. Per ciascun sostituto il replay misura la differenza di log-patrimonio fino alla rotazione seguente. Un vantaggio utile supera 25 punti base di conto. Un danno grave è una perdita relativa che supera un punto. Il filtro usa differenze di ranking, rendimenti passati, drawdown, quota già detenuta e debolezza rispetto ai concorrenti ponderati per cluster. Il fit condiviso attribuisce un voto a ciascun mese e lo ripartisce tra i mercati. È disponibile nelle prime date di marzo 2022 nei tre panieri. La sua decisione usa soltanto esiti con maturità anteriore all'apertura. Sono stati provati anche il fit locale, il trasferimento dagli altri due panieri e un vincolo aggiuntivo di debolezza rispetto alla maggior parte dei cluster.

## Quanto margine dipende soltanto dalla data

| Paniere | Stati appaiati | Miglior candidato nativo con esito utile | Almeno un sostituto con esito utile | Margine teorico catturabile scegliendo la data, con sostituto nativo fisso |
|---|---:|---:|---:|---:|
| USA | 76 | 40,8% | 82,9% | 30,5% |
| Europa | 60 | 41,7% | 73,3% | 46,1% |
| Trade Republic | 67 | 46,3% | 71,6% | 49,6% |

L'ultima colonna confronta due oracle sugli stessi stati. Il primo può scegliere a posteriori i mesi favorevoli per il sostituto nativo fisso. Il secondo può scegliere anche il titolo. Entrambi possono mantenere U44 quando il vantaggio non supera 25 punti base. Il vantaggio medio per mese, negli USA, è rispettivamente **1,19 e 3,88 punti di log-rendimento**. In Europa è **0,85 e 1,85**. Su TR è **1,40 e 2,81**. Sono valori appaiati sullo stesso conto per data e non costituiscono rendimenti di un portafoglio cumulativo. Anche azzeccando tutte le date, la regola con candidato fisso potrebbe recuperare meno di metà del margine in ogni paniere.

Il controllo che sostituisce sempre nelle date con fit disponibile perde CAGR di 17,25 punti negli USA, 6,09 in Europa e 5,68 su Trade Republic. La sola regola di trend e drawdown perde 4,68, 1,20 e 0,21 punti. La concreta disponibilità di sostituti migliori si accompagna a un costo elevato per una selezione indiscriminata delle date.

## Capacità previsionale della variante condivisa

| Paniere | Mesi con previsione in comune | AUC del vantaggio | Brier modello / frequenza passata | Brier del danno grave, modello / frequenza |
|---|---:|---:|---:|---:|
| USA | 37 | 0,497 | 0,247 / 0,236 | 0,275 / 0,263 |
| Europa | 37 | 0,588 | 0,251 / 0,252 | 0,260 / 0,247 |
| Trade Republic | 37 | 0,521 | 0,257 / 0,248 | 0,238 / 0,249 |

Un Brier inferiore indica una previsione probabilistica più accurata. Nessun guadagno di Brier supera il limite inferiore simultaneo al 95%. Il fit locale mostra piccoli segnali isolati, ma nel replay nominale perde CAGR in Europa e TR. Richiedere anche debolezza rispetto a metà dei cluster elimina entrambe le sostituzioni USA e conserva U44 in tutti i panieri. Il fit sugli altri due mercati resta una diagnosi previsionale.

## Risultato sul conto integrale

| Paniere | CAGR / MaxDD U44 | CAGR / MaxDD con filtro condiviso | Sostituzioni pianificate | Δ CAGR con fit locale |
|---|---:|---:|---:|---:|
| USA | 47,16% / −22,35% | 47,62% / −22,35% | 2 | +0,33 pp |
| Europa | 26,52% / −25,64% | 26,52% / −25,64% | 0 | −0,99 pp |
| Trade Republic | 28,71% / −26,95% | 28,71% / −26,95% | 0 | −0,87 pp |

Le due decisioni nel conto USA sono luglio 2022, BNO → USO, che aggiunge 3,52 punti log di patrimonio nello stato appaiato, e marzo 2023, SOXX → PALL, che toglie 1,64 punti log e ricade nell'etichetta di danno grave. Il filtro guadagna 0,43 pp di CAGR con il costo raddoppiato e 0,25 con una seduta di ritardo. Vince tutti i dodici calendari casuali con lo stesso numero di date per anno e lo stesso sostituto nativo disponibile su ciascuna data. La prova coinvolge due sole decisioni e l'intervallo corretto del vantaggio annualizzato attraversa zero. Senza il cambio di luglio 2022, il CAGR scende a 46,82%. I placebo Europa e TR replicano U44 perché il filtro mantiene il conto.

## Verifiche e decisione

109 curve verificate, 203 stati, 1.637 rami appaiati e 403 previsioni con registrazione dell'ultima maturità utilizzata. Il replay U44 coincide giornalmente con l'archivio ai due costi senza ritardo. Alterare apertura, chiusura e minimi dal giorno di test e sostituire gli esiti non ancora maturi lascia invariate le feature usate e le stime nei tre panieri. Il controllo usa le graduatorie archiviate e i cluster U46 noti al tempo della decisione. Due oracle e omissione dell'episodio migliore costituiscono diagnosi a posteriori. Lo storico è già stato esplorato e il catalogo originale di Trade Republic fissa il termine del confronto comune.

**U44 rimane il riferimento.** Separare la capacità di individuare la data da quella di scegliere il sostituto ha localizzato il margine. Il candidato nativo da solo lascia più di metà del vantaggio teorico sul tavolo, e il filtro delle date testato non migliora la previsione in modo replicabile. Ulteriori prove vanno giudicate sulle stesse date di tutti e tre i mercati e sulla qualità economica delle due decisioni separatamente.
