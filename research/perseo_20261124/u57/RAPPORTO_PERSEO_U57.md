# Perseo U57 · Il consenso di ETF Trader V2 nel conto U44

29 novembre 2026

**U44 resta il riferimento.** La regola Stage19 migliora il CAGR USA nello scenario ordinario e peggiora il drawdown. Il vantaggio USA si inverte con il ritardo di una seduta. In Europa e su Trade Republic il CAGR scende in tutti e quattro gli scenari. L'accordo tra i modelli usato per scegliere un nuovo B attenua alcune perdite del ranking nativo, ma in media perde contro mantenere B in tutti e tre i panieri.

## Trasferimento della regola Stage19

ETF Trader V2 concentra la quota rischiosa sul primo ETF nelle sole sedute difensive quando il margine nativo è almeno 0,03 ed entrambi i modelli preferiscono il primo. In U57 ho trasferito la regola sul conto U44, con i suoi ticker e i voti ExtraTrees e XGBoost ORIGINAL_P15 dei modelli locali Perseo U19. Sono voti annuali archiviati, stimati con esiti maturati prima del 1º gennaio del relativo anno. Il budget di rischio e la quota difensiva seguono U44. Le due posizioni primarie devono essere disponibili e il ripiego a benchmark è escluso dall'intervento. Il [protocollo](PROTOCOLLO.md) specifica anche i due controlli. [Specifica V2 Stage19](https://github.com/AM1975MA/Test/blob/research/149-walkforward-two-expert-stacking-20261019/evidence_v1/source/baseline/etf_trader_v2/config/ACTIVE_STRATEGY_SPEC.json)

| Paniere | U44 CAGR / MaxDD | Accordo su A Δ CAGR / Δ MaxDD | Solo margine su A Δ CAGR / Δ MaxDD | Concentrazione su B nelle stesse opportunità Δ CAGR / Δ MaxDD |
|---|---:|---:|---:|---:|
| USA149 | 47,16% / −22,35% | +0,99 / −2,02 pp | +0,96 / −2,02 pp | −1,47 / −2,55 pp |
| Europa165 | 26,52% / −25,64% | −1,03 / −0,01 pp | −1,03 / −0,01 pp | +0,53 / +0,00 pp |
| Trade Republic1846 | 28,71% / −26,95% | −0,91 / −0,01 pp | −1,12 / −0,01 pp | +0,14 / +0,00 pp |

Il caso ordinario usa 15 punti base per lato e un'unità monetaria per ordine. Il periodo è dal 2 gennaio 2020 all'apertura del 1º luglio 2026. Un delta positivo di MaxDD corrisponde a un drawdown meno profondo. I rami applicano il proprio percorso di stop e blocchi. Per questo il controllo che concentra su B parte dalla stessa condizione di consenso e può avere un conteggio di interventi effettivi diverso.

Il trasferimento Stage19 è attivo per 29 sedute USA, 16 europee e 43 TR, distribuite rispettivamente in 3, 3 e 5 mesi nel conto ordinario. Il filtro di accordo aggiunge +0,03 pp di CAGR USA e +0,22 pp TR rispetto al solo margine. In Europa i due bracci coincidono. Negli USA il delta CAGR di Stage19 passa a −0,12 pp con una seduta di ritardo e a −0,75 pp nello stress combinato. Il MaxDD USA peggiora nei quattro scenari. Azzerando i tre differenziali mensili più favorevoli, il +0,99 pp di CAGR si riduce a −0,04 pp. L'intervallo simultaneo al 95% del vantaggio logaritmico annualizzato USA ordinario va da −0,94 a +2,27 pp. Tutti gli intervalli del trasferimento Stage19 comprendono zero.

Concentrare su B in Europa mostra +0,53 pp nello scenario ordinario e −0,16 pp nello stress combinato. Il controllo misura quanto la direzione della concentrazione possa cambiare il risultato sui pochi episodi disponibili.

## Il consenso aiuta a scegliere B?

Ho riletto 203 stati appaiati U50, con 191 stati coperti da entrambi i modelli per B e almeno un concorrente. Ogni ramo parte dallo stesso conto U44, con peso, costi e stop già simulati. In 122 casi, l'ordine nativo contiene almeno un candidato che i due modelli preferiscono a B. Il primo candidato concorde differisce dal primo nativo coperto in 32 casi.

| Paniere | Stati coperti / cambi proposti | Δ contro mantenere B su tutte le date coperte | Δ contro il primo nativo sulle date di cambio | Δ contro la media della rosa sulle date di cambio |
|---|---:|---:|---:|---:|
| USA149 | 76 / 44 | −35,41 pb | +44,15 pb | −10,71 pb |
| Europa165 | 60 / 39 | −11,94 pb | −6,37 pb | +11,01 pb |
| Trade Republic1846 | 55 / 39 | −40,33 pb | +27,34 pb | +39,56 pb |

I valori sono punti base di log-patrimonio fino alla successiva revisione mensile, al netto dei costi. Sulle date coperte senza sostituzione la regola replica U44. Sulle sole date in cui interverrebbe, il consenso perde mediamente 61,17 pb USA, 18,37 pb Europa e 56,88 pb TR contro mantenere B. Tutti gli intervalli simultanei delle differenze appaiate comprendono zero. In Europa e TR il confronto con la media della rosa è positivo, ma in Europa cambia segno omettendo i migliori tre episodi del confronto. La direzione del vantaggio contro il primo nativo cambia fra panieri.

## Decisione

Nessuna promozione U57. Il modesto contributo dell'unanimità rispetto al margine negli USA e su TR non compensa il rischio di concentrazione. Per B, battere in parte un cambio nativo obbligato lascia aperto il confronto decisivo con tenere la posizione. Sono verificati 48 conti, la parità delle dodici curve U44 con U52 e 203 stati nominali U50. La verifica usa la finestra storica già esplorata. Gli scenari di costo e ritardo verificano la robustezza di quella finestra. [Conti](results/CONTI.csv) · [Scelte B](results/SCELTE_B.csv) · [Verifiche](results/QA_FINALE.json) · [Riproduzione](README.md)
