# Perseo U51 · Può migliorare la scelta del primo ETF e della coppia?

29 novembre 2026

**U51 ha aperto la scelta di entrambe le posizioni. La storia del singolo ETF migliora il ranking USA sul campione comune, con risultati più deboli sugli altri panieri. U44 resta il riferimento.**

## Cosa viene confrontato

Ogni revisione mensile usa i migliori dieci ETF della graduatoria nativa con dati misurabili prima dell'apertura. La scelta può riprendere i due ETF U44 o selezionarne altri. Per ciascun ETF il nuovo modello cerca episodi passati con rendimento a 5 e 21 sedute e drawdown a 21 simili, rapportati alla volatilità. Pesa gli episodi per somiglianza, riduce la stima individuale verso quella dei pari e misura la resa fino alla prossima revisione rispetto all'indice U46 costruito con gli ETF del paniere. Si confronta la graduatoria nativa con due correzioni che valgono un quarto del punteggio finale e derivano dalla storia del cluster o dalla stima individuale. Le etichette usate nel fit devono essere maturate prima dell'apertura.

I conti coprono il periodo dal 2 gennaio 2020 al 1º luglio 2026. Le prime previsioni sono di agosto 2021. Prima del fit si replica U44. Il replay può scegliere la coppia oppure applicare il ranking soltanto ad A o soltanto a B. Un titolo già presente conserva il proprio peso. I sostituti ereditano le quote delle posizioni che lasciano il portafoglio. Il cambio viene applicato al target prima di stop, quote non osservate, rientro e controllo del rischio. Le formule del motore sono le stesse del riferimento e agiscono sui nuovi titoli effettivamente selezionati. La graduatoria e lo stato ammissibile prendono origine dai piani del conto U44 ai due costi. Le simulazioni di ritardo traslano il piano già scelto. Le singole posizioni del nativo e del modello cluster sono controlli aggiunti dopo la prima esecuzione.

## Capacità di selezione

Differenze rispetto alla graduatoria nativa sui 46 mesi con esiti misurabili in tutti i panieri e varianti. Unità in punti percentuali di rendimento logaritmico mensile. Il confronto per la coppia usa uguali pesi e misura la qualità della previsione prima di ordini e costi.

| Paniere | Cluster · primo | Cluster · coppia | Storia individuale · primo | Storia individuale · coppia |
|---|---:|---:|---:|---:|
| USA | −0,06 | +0,50 | +1,18 | +0,95 |
| Europa | +0,53 | +0,27 | +0,09 | +0,05 |
| Trade Republic | −0,77 | −1,49 | −0,23 | −0,70 |

Gli intervalli simultanei al 95% includono zero per tutti questi differenziali. Il vantaggio stimato di A negli USA cambia segno omettendo i tre mesi più favorevoli. Il confronto totale comprende 59 date USA, 49 Europa e 51 TR. Una data TR manca dell'apertura necessaria a misurare la coppia. Si registrano i nomi scelti prima di cercarne l'esito. Il calcolo causale ha eliminato il futuro, modificato apertura e chiusura del giorno di previsione e rinominato e permutato l'intero paniere. Le previsioni riconciliate restano uguali nei tre mercati entro la tolleranza numerica.

### Margine teorico nella stessa rosa

| Paniere | Primo nativo · scarto dall'oracle | Coppia nativa · scarto dall'oracle |
|---|---:|---:|
| USA | 10,78 pp | 8,51 pp |
| Europa | 4,57 pp | 3,92 pp |
| Trade Republic | 8,39 pp | 6,03 pp |

L'oracle seleziona a posteriori il miglior ETF o i migliori due della stessa rosa nei 46 mesi comuni. Lo scarto è la loro differenza media di log-rendimento mensile rispetto al ranking nativo e non misura rendimento netto o cumulativo. Mostra che il potenziale di scelta riguarda A oltre a B. Lo storico già esplorato, le quotazioni mancanti e la composizione dei cataloghi archiviati limitano la generalizzazione.

## Conto integrale a 15 punti base per lato

| Paniere | CAGR / MaxDD U44 | Δ CAGR con storia individuale su entrambi | Δ MaxDD su entrambi | Δ CAGR con storia individuale solo A | Δ MaxDD solo A | Δ CAGR solo B |
|---|---:|---:|---:|---:|---:|---:|
| USA | 47,16% / −22,35% | −0,97 pp | −2,29 pp | +1,53 pp | 0,00 pp | −2,40 pp |
| Europa | 26,52% / −25,64% | −1,27 pp | +0,71 pp | −0,17 pp | −3,37 pp | −2,42 pp |
| Trade Republic | 28,71% / −26,95% | +1,86 pp | +5,24 pp | +3,97 pp | +5,14 pp | −3,59 pp |

Il conto include un'unità monetaria per ordine. Un Δ MaxDD positivo è un calo della perdita massima. L'intervento sulla sola A è operativo su 13 date USA, 17 Europa e 38 TR nello scenario ordinario. Il Δ CAGR della sola A resta positivo con costi, ritardi e stress congiunto su USA e TR. Su TR, con costi raddoppiati, ritardo e peggiore riempimento dello stop, il Δ CAGR scende a +1,58 pp e il Δ MaxDD a −1,23 pp. Togliendo i tre mesi migliori il vantaggio logaritmico annualizzato della sola A cambia segno in USA e TR.

Nel braccio che sceglie la coppia con i soli punteggi nativi, Trade Republic ottiene +7,08 pp di CAGR e +5,12 pp di MaxDD rispetto a U44. Nello stress combinato conserva +2,13 e +2,84 pp. I conti Europa e USA con la stessa regola perdono CAGR. Anche su TR l'intervallo attraversa zero e il vantaggio sparisce omettendo i tre mesi migliori. La graduatoria locale nativa è distinta dal target iniziale U44, che in EU e TR deriva dalla mappatura archiviata U20 e dalla logica U44. Il confronto verifica se rifare la scelta dai punteggi del paniere cambia il conto.

## La prova più interessante sceglie A dalla graduatoria locale

| Paniere | Δ CAGR / MaxDD nativo solo A | Δ CAGR / MaxDD con stress combinato | Cambi |
|---|---:|---:|---:|
| USA | 0,00 / 0,00 pp | 0,00 / 0,00 pp | 0 |
| Europa | +1,14 / +0,93 pp | +1,30 / +3,17 pp | 14 |
| Trade Republic | +5,03 / +5,10 pp | +4,15 / +3,40 pp | 35 |

Negli USA la graduatoria nativa seleziona sempre lo stesso A di U44. In Europa e TR scegliere A dai punteggi nativi, lasciando in portafoglio il secondo di U44, migliora CAGR e MaxDD in ciascuno dei quattro scenari sul periodo intero. Ai costi ordinari il CAGR migliora in entrambi i sottoperiodi su Europa e TR. In Europa il drawdown 2020–2022 peggiora di 2,08 pp. Gli intervalli simultanei del vantaggio annualizzato comprendono zero. Omettendo i tre mesi migliori, in Europa il vantaggio cambia segno. Su TR rimane positivo nello scenario ordinario ma cambia segno nello stress combinato. Le date ammissibili partono dal primo fit del modello individuale per mantenere comune il confronto. La stessa graduatoria nativa sarebbe tecnicamente calcolabile con date di avvio diverse.

Nello scenario ordinario, applicando la storia personale solo ad A, il Δ CAGR rispetto a scegliere A dal nativo è +1,53 pp negli USA, −1,31 in Europa e −1,07 su TR. Anche questo incremento è incerto. La regola locale per il primo ETF rimane il candidato più diretto da verificare su date nuove. Un modello predittivo successivo dovrebbe stimare il rendimento economico dei candidati con esiti appaiati rispetto a tenere A e misurare il vantaggio incrementale rispetto al primo della graduatoria locale. Per cambiare anche B serve misurare direttamente la coppia nello stesso stato contabile, perché le sostituzioni possono alterare sia l'esposizione congiunta sia il comportamento degli stop.

Sono stati verificati 120 conti. Le 72 curve della prima prova si riproducono esattamente dopo l'aggiunta dei controlli. Il conto è uguale a U44 per tutte le varianti prima del fit. Le tre geografie rispettano le verifiche di maturità e di indipendenza dal futuro sul nuovo modello. La verifica dei punteggi nativi usa i timestamp degli archivi originari. Nessuna variante viene promossa sulla base di U51.
