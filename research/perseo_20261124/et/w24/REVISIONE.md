# W24 · Revisione tecnica di P

Il criterio registrato per P **non è superato**. Il catalogo TR completo premia P nel rendimento, ma il calo rispetto a D_I peggiora di 2,36 punti. I 30 panieri TR a coppie sovrapposte mostrano un risultato diverso. Le unità della tabella sono punti percentuali, con scarti appaiati prima di calcolare la mediana. Un calo con scarto positivo indica una perdita minore.

| Condizione TR | P rispetto a D_I | P rispetto a R |
|---|---:|---:|
| CAGR mediano appaiato oltre +0,50 | −2,33 · no | +9,19 · sì |
| Calo massimo mediano appaiato almeno pari | +0,38 · sì | +0,62 · sì |
| CAGR con ritardo positivo in termini relativi | −1,96 · no | +0,46 · sì |
| CAGR in stress severo migliore | −0,47 · no | +7,88 · sì |
| CAGR senza 2026 migliore | −4,23 · no | −4,75 · no |
| CAGR sul catalogo completo migliore | +3,53 · sì | +29,72 · sì |

La proposta supera D_I per rendimento in 13 dei 30 panieri e R in 20. Escludendo il 2026 i conteggi scendono a 8 e 11. Il confronto non costituisce conferma su date nuove. [Ricalcoli](revisione.csv) · [Controlli](revisione.txt)

## Che cosa è stato verificato

Lo script [revisione.py](revisione.py) separa il ricalcolo dal codice W24 di composizione. Legge i primi dodici obiettivi W19, rigenera il tredicesimo con la ricetta ET184 e le previsioni S11 archiviate da W24. Ricostruisce le due votazioni da conteggi espliciti delle coppie, gli strumenti, il budget incrementale, la scala dai rendimenti giornalieri negativi dei conti interni e la banda per identità di ETF. Usa le date di calendario per identificare gli estremi delle 3.162 finestre. Sui 90 panieri e tre cataloghi, 66.650 osservazioni conto-seduta, gli strumenti coincidono e gli scarti assoluti restano sotto 1,4 × 10⁻¹⁵ sia per i pesi sia per la scala. Il ricalcolo di CAGR e calo massimo dai saldi giornalieri per P, D_I e R coincide con il riepilogo delle 1.116 traiettorie controllate. Esclusione del 2026 calcolata sui saldi alla prima apertura del 2026, prima dei movimenti.

- **Voto e pesi.** Si conserva la ripartizione proporzionale di D con voti ricalcolati. La sequenza del piano contiene quattro passaggi espliciti, V, B, Q e P, benché il punto 3 li introduca come tre.
- **Budget B.** Su TR i due blocchi sostengono entrambi i nomi con capitale incrementabile solo per 21 giornate di un unico paniere, 15A. Nessun aumento sul catalogo. È una prova troppo poco attiva per decidere sull'efficacia dell'incremento.
- **N.** Solo il voto usa i nove percorsi Ridge. Il regime comune resta quello dei tredici. Su TR il segnale di regime differisce da quello deciso dai soli nove in 4.041 osservazioni conto-seduta su 22.320, incluso il catalogo. Sono differenze teoriche di regime, senza attribuzione di impatto sul conto. Distinguere il voto isolato dall'autonomia dell'intero modello.
- **Limite.** Questa revisione verifica le trasformazioni da input archiviati, quote obiettivo, calendario e rendimenti dei saldi. Non certifica la formazione originaria delle previsioni, l'ora di disponibilità delle fonti, la liquidità, i prezzi di esecuzione o l'intero motore di negoziazione. Lo stop è locale per gruppo con date di ammissione ereditate e mercati congiunti. Gli stessi dati storici e le procedure ET184 a monte sono condivisi.
