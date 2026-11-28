# U49 · Quanta scelta serve per la seconda posizione

28 novembre 2026. Diagnosi retrospettiva sui 203 stati appaiati del test U49. Per ciascuna data si misura il miglior vantaggio netto di conto disponibile, oppure zero se nessun ramo supera 25 punti base. Si confronta lo stesso massimo nella rosa completa, nei primi quattro sostituti ammissibili in ordine nativo e in una rosa di quattro titoli estratti uniformemente senza rimpiazzo. Il caso casuale usa la media esatta di tutte le combinazioni. Si aggregano i vantaggi logaritmici sui mesi prima di calcolare le percentuali.

| Paniere | Stati | Miglior sostituto nativo | Primi quattro nativi | Quattro casuali |
|---|---:|---:|---:|---:|
| USA | 76 | 30,5% | 72,1% | 73,8% |
| Europa | 60 | 46,1% | 80,3% | 78,5% |
| Trade Republic | 67 | 49,7% | 78,9% | 79,1% |

Le percentuali rappresentano la quota del margine teorico della rosa completa sulle stesse date e non un rendimento del conto. La misura usa a posteriori il migliore di ciascuna rosa. La shortlist di quattro concorrenti è una dimensione di ricerca plausibile. Il confronto con quattro casuali lascia aperta la qualità dell'ordine nativo fra i concorrenti.

Per ripetere il calcolo, aprire `results/RAMI.csv` nel pacchetto U49, ordinare per `candidate_rank` e raggruppare per `market,date`. Con n candidati e valori sogliati ordinati in senso crescente, il valore alla posizione j a base zero è il massimo di una rosa di quattro con peso combinatorio pari a C(j,3)/C(n,4). Se i candidati sono meno di quattro si usa la rosa intera.

## Ipotesi proposta

Provare un secondo stadio che confronti il secondo ETF U44 e un massimo di quattro sostituti ammissibili. La prima posizione, il budget, gli stop e la decisione ordinaria di U44 restano nel confronto. Misurare il contributo incrementale di una sola famiglia di dati prima dell'ordine. La proposta è la conferma da esposizioni affini sugli altri mercati, identificabili da rendimenti precedenti e normalizzati rispetto alla distribuzione locale. Le serie si allineano alle chiusure già disponibili. Le quotazioni duplicate della stessa esposizione non danno voti indipendenti.

Con lo stesso insieme di alternative, confrontare il conto U44, un selettore basato sui prezzi locali e lo stesso selettore con il segnale intermercato. L'obiettivo è l'incremento netto di patrimonio rispetto a mantenere U44, con costi, stop, possibilità di non cambiare e controllo sul danno dei falsi cambi. La prova va fatta sui tre panieri dal 2020, con regole congelate prima del calcolo, intervalli appaiati e controllo con una seduta di ritardo. Il periodo storico documenta la plausibilità e le finestre nuove servono per la conferma.

I tre archivi di prezzi usati fin qui contengono il volume sul catalogo TR. Le due matrici originali verificate di USA ed Europa non espongono quel campo. Un test sui volumi richiede una fonte omogenea prima di essere applicato ai tre panieri. Il confronto qui descritto è una proposta e il nuovo selettore non è stato eseguito.
