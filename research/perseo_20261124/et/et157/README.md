# Perseo · ET157 A–E · 19 dicembre 2026

**L04. Dato un movimento estremo di questo ETF, quanto è probabile che sia positivo?** Il candidato congiunto J è peggiore di entrambi i riferimenti in tutti i panieri sul Brier osservato. Nessuna promozione. Gli altri layer e UNICA restano congelati.

[Protocollo preventivo](https://github.com/AM1975MA/Test/blob/87d9f4d3ce69622afa7541fa6db2f49b573a5d40/docs/perseo/esperimenti/2026-12-19_ET157ABCDE_v1.md) · [Impronte prima della misura](https://github.com/AM1975MA/Test/blob/e354513c66e3ca4a07701f3e0f1a91ba119a9986/research/perseo_20261124/et/et157/locked.sha256)

## A · Universo e verifica

Segnale alla chiusura t, rendimento semplice dalla successiva apertura alla chiusura t+5. Si misura solo il segno quando il valore assoluto raggiunge il 4%. La probabilità è prodotta prima di conoscere l'esito. Ogni ETF idoneo P01 per data e paniere compare una volta. Nessuna coppia o graduatoria di uscita.

| Paniere | Ticker distinti | Segnali | Esiti validi | Estremi | Positivi | Negativi |
|---|---:|---:|---:|---:|---:|---:|
| USA | 72 | 50.481 | 50.481 | 5.094 | 2.896 | 2.198 |
| EU | 124 | 75.010 | 70.458 | 3.828 | 2.013 | 1.815 |
| TR | 1.308 | 668.083 | 565.074 | 41.753 | 22.418 | 19.335 |

Gennaio 2024–ottobre 2026, storico già esplorato. Su 793.574 segnali, 107.561 non hanno un percorso futuro valido secondo ET149, soprattutto in TR. Possibile distorsione da dati mancanti. Per 90.423 segnali senza requisiti tecnici è stata assegnata a tutti i modelli stimati la frequenza storica del paniere. Di questi, 3.741 hanno percorso valido e 267 sono estremi (13 EU, 254 TR). Sui 50.408 estremi con dati tecnici validi sono replicate sensibilità, specificità, accuratezza e accuratezza bilanciata ET151 full. I panieri possono condividere ETF e le finestre possono sovrapporsi.

## B–D · Quali informazioni aiutano?

Brier medio sugli estremi, errore quadratico tra probabilità e segno positivo codificato 1. Più basso è meglio.

| Modello | USA | EU | TR |
|---|---:|---:|---:|
| Costante 50% | 0,2500 | 0,2500 | 0,2500 |
| Frequenza storica cumulativa | 0,2490 | 0,2551 | 0,2549 |
| ET151 full | 0,2635 | 0,2521 | 0,2677 |
| B · moto normalizzato, volatilità e drawdown | 0,2508 | 0,2587 | 0,2634 |
| P · percentili di B | 0,2491 | 0,2556 | 0,2553 |
| C · solo contesto comune | 0,2581 | 0,2540 | 0,2754 |
| D · componente residua, beta e rischio specifico | 0,2536 | 0,2679 | 0,2595 |
| J · contesto, D e interazioni col beta | 0,2642 | 0,2672 | 0,2815 |

P riduce l'errore di B ovunque, ma resta appena sopra la frequenza storica ovunque. C in Europa migliora di 0,0011 sulla frequenza e resta sopra 0,2500. Aggiungere la parte specifica a C peggiora tutti e tre i risultati. Confronti esplorativi.

## E · Affidabilità di J

| Mercato | P media prevista | Rialzi osservati | Sensibilità | Specificità | Accuratezza bilanciata | Errore di calibrazione medio |
|---|---:|---:|---:|---:|---:|---:|
| USA | 47,75% | 56,85% | 39,33% | 56,78% | 48,05% | 11,33 pp |
| EU | 45,81% | 52,59% | 33,98% | 64,68% | 49,33% | 10,78 pp |
| TR | 48,21% | 53,69% | 40,10% | 53,94% | 47,02% | 13,42 pp |

Soglia strettamente sopra 50% per chiamare un rialzo. Calibrazione su dieci fasce fisse pesate per numerosità. J sottostima la quota positiva in tutti e tre i panieri. ET151 in Europa raggiunge il 56,06% di accuratezza bilanciata ma sovrastima i rialzi (59,27% previsti). La qualità delle probabilità resta il criterio primario.

Differenze di Brier J meno riferimento. Valori positivi indicano peggioramento. Intervalli percentili con 5.000 ricampionamenti circolari di blocchi di 21 sedute, mantenendo insieme tutti gli ETF della data, Bonferroni su sei confronti al 5% complessivo.

| Mercato | Contro frequenza | Contro ET151 |
|---|---|---|
| USA | +0,0153 [0,0014 a 0,0297] | +0,0007 [−0,0354 a 0,0302] |
| EU | +0,0120 [−0,0238 a 0,0468] | +0,0151 [−0,0328 a 0,0737] |
| TR | +0,0266 [−0,0025 a 0,0624] | +0,0138 [−0,0464 a 0,0690] |

Solo il peggioramento USA rispetto alla frequenza esclude zero. J perde contro la frequenza in 8 dei 9 periodi annuali (eccezione EU 2025) e 14 dei 15 sfasamenti ogni cinque sedute (eccezione TR, indice 2). Questi controlli condividono dati. Nessuna conferma su date indipendenti.

## Replica e ripresa

Walk forward cumulativo dal 2022, 34 riaddestramenti mensili per paniere. Al primo segnale del mese si usano tutti gli estremi con origine fino a t−6. Frequenza con un successo e un insuccesso aggiunti. Logistica L2 C=0,1 sui casi tecnicamente validi, medie e scale dal training, mancanti alla media e limite a quattro deviazioni standard. Rendimenti logaritmici a 1, 5 e 15 sedute, volatilità e beta su 63 sedute con minimo 42 dati. Contesto dalla mediana dei rendimenti giornalieri e quota positiva. ET151 mantiene il suo aggiornamento giornaliero originale.

Nella directory ET del progetto con input privati verificati, eseguire bash et157/replica.sh. Lo ZIP contiene le probabilità NPZ per mercato (day[t], tick[j], family, valid, g, p e models), codice, coefficienti, verifiche e CSV. Per ricalcolare le metriche dai soli NPZ estratti eseguire python et157/score.py dalla cartella superiore. Gli input storici privati per riaddestrare restano nel progetto.

Prossima ipotesi da preregistrare per L04 soltanto. Verificare se ricalibrare ET151 con intercetta e pendenza stimate sulle sole previsioni passate già mature migliora il Brier rispetto a ET151, frequenza e 50%. Verificare su nuove date prima di qualunque promozione.
