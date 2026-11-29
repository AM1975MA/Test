# Perseo U52 · La verifica di A locale e della coppia

29 novembre 2026

**Decisione di ricerca. U44 resta il riferimento.** Il vantaggio della graduatoria locale per A in U51 dipende in misura importante dalla finestra di avvio. L'estensione alla prima data ammissibile mostra un peggioramento in Europa e più rischio su Trade Republic. Il nuovo modello di coppia evidenzia spazio teorico, ma negli ordini del backtest ha aggiunto un solo cambio, in perdita.

## A locale dalla prima data disponibile

Il confronto copre USA149, Europa165 e Trade Republic1846 dal 2 gennaio 2020 all'apertura del 1º luglio 2026. U51 faceva partire la regola locale di A insieme al fit del modello individuale per garantire un calendario uguale nei confronti. Quel fit non serve alla graduatoria locale. U52 ha prima riprodotto le 12 curve U51 nei tre panieri e nei quattro scenari, poi ha anticipato la regola alla prima revisione con graduatoria e prezzi già disponibili. Si sceglie il primo ETF ammissibile, escluso il secondo ETF U44. Il primo cambio effettivo è a giugno 2020 in Europa e a febbraio 2020 su TR. Negli USA il primo ETF U44 coincide con quello proposto.

| Paniere | Δ CAGR U51 | Δ CAGR con avvio anticipato | Δ MaxDD con avvio anticipato | Δ CAGR con avvio anticipato e stress combinato | Δ MaxDD con stress combinato |
|---|---:|---:|---:|---:|---:|
| USA | 0,00 pp | 0,00 pp | 0,00 pp | 0,00 pp | 0,00 pp |
| Europa | +1,14 pp | −0,91 pp | +0,93 pp | −0,93 pp | +3,06 pp |
| Trade Republic | +5,03 pp | +1,51 pp | −4,52 pp | −3,06 pp | −5,90 pp |

I valori sono differenze rispetto a U44. Un Δ MaxDD positivo indica un drawdown meno profondo. Lo scenario ordinario usa 15 pb per lato e un'unità monetaria per ordine. Quello combinato usa 30 pb, una seduta di ritardo e lo slippage sugli stop del caso U51. Con l'avvio anticipato il CAGR europeo è inferiore a U44 nei quattro scenari e il drawdown TR è peggiore nei quattro.

Nella finestra dal 2 gennaio 2020 al 2 agosto 2021, prima dell'avvio di U51, i sei cambi europei riducono il rendimento cumulato rispetto a U44 di **12,93 pp**. I dodici cambi TR lo riducono di **15,31 pp**. In quella finestra il Δ MaxDD è −6,12 pp in Europa e −9,91 pp su TR. Gli intervalli simultanei al 95% sul vantaggio logaritmico annualizzato dell'intero periodo includono zero per Europa e TR. Azzerando i differenziali dei tre mesi migliori, il Δ CAGR nominale con avvio anticipato diventa −3,53 pp in Europa e −2,39 pp su TR. I mesi rimangono nel calendario e la diagnosi ricompone il rendimento cumulato senza risimulare gli ordini. Con l'avvio U51 la stessa diagnosi dà −0,60 pp in Europa e +1,04 pp su TR.

## Quanto vale scegliere la coppia

Ogni alternativa parte dal medesimo stato U44 prima degli ordini. Il controllo locale sceglie A dalla graduatoria e tiene il secondo ETF U44. Le alternative considerano fino a cinque titoli nativi ammissibili più quel secondo ETF. Mantengono il peso dei titoli confermati. Le uscite, i rientri e la disponibilità di prezzo continuano a essere valutati dal motore di conto. Il ramo termina prima degli ordini della revisione successiva. Il test sui punteggi individuali e il test con variabili di coppia esaminano gli stessi candidati quando A è fisso. La variante libera può cambiare entrambi.

| Paniere | Stati appaiati | Rami alternativi | Oracle con A fisso | Oracle con coppia libera |
|---|---:|---:|---:|---:|
| USA | 69 | 686 | +2,57 pp | +4,75 pp |
| Europa | 42 | 483 | +1,75 pp | +2,77 pp |
| Trade Republic | 52 | 663 | +2,55 pp | +3,92 pp |

L'oracle usa il miglior esito netto di conto a posteriori oppure conserva la coppia di controllo. Il valore in tabella è un differenziale medio di log-patrimonio per stato e non un aumento di CAGR. Il margine teorico cresce quando il modello può scegliere anche A.

Negli USA i modelli con variabili congiunte hanno autorizzato lo stesso unico intervento il 2 maggio 2022, scegliendo la coppia URA e XBI. Il vantaggio atteso era 0,47 pp di utilità e la probabilità di danno stimata era 26,5%. L'esito appaiato è stato **−5,65 pp di log-patrimonio** rispetto al controllo. Il CAGR dell'intero conto scende di 1,32 pp nel caso ordinario e di 1,87 pp nello stress combinato. Il modello che usa soltanto i dati individuali mantiene la coppia di controllo negli USA. In Europa e TR tutti i modelli mantengono la coppia di controllo. Sulle 22 finestre di previsione misurabili in comune, tutti gli intervalli dell'incremento rispetto al modello individuale attraversano zero.

## Verifica e limiti

Riconciliati 72 conti, 163 stati appaiati, 1.832 rami e 318 previsioni cronologiche. Il conto U44 replica le curve congelate ai due costi senza ritardo. I controlli senza cambio dei rami nominali coincidono giorno per giorno con U44. Cambiare i prezzi del giorno di decisione e troncare il futuro lascia invariate le feature e le proposte verificate. Sostituire le etichette che non erano ancora maturate lascia invariate le stime. I nuovi modelli usano prezzi anteriori all'apertura e punteggi nativi già archiviati, senza rigenerare i punteggi storici originali.

Il confronto comune resta retrospettivo e finisce il 1º luglio 2026. La prova U31 successiva a luglio usa una selezione europea con fallback diversi e un sottoinsieme di 29 ETF su TR. Quei risultati non rappresentano la conferma indipendente di U52 sui tre panieri integrali. Il comportamento di A merita un'ulteriore verifica su dati nuovi soltanto come ipotesi. Il miglioramento USA del ranking individuale di U51 e il margine della coppia a posteriori non sono sufficienti a sostituire U44.
