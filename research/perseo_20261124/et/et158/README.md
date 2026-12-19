# Perseo · ET158 A–E · 19 dicembre 2026

**Solo L04. La ricalibrazione di ET151 non dimostra un vantaggio direzionale.** Nessuna promozione. ET151 resta il riferimento sperimentale, gli altri layer e UNICA restano invariati.

[Protocollo preventivo](https://github.com/AM1975MA/Test/blob/7c0f8a4658eba6422e2594904e367a3dc347e993/docs/perseo/esperimenti/2026-12-19_ET158ABCDE_v1.md) · [Probabilità congelate prima della misura](https://github.com/AM1975MA/Test/blob/6732b4c40b6e2e921e13ecea32ffe8fa0b73743e/research/perseo_20261124/et/et158/locked.sha256)

## A · Domanda e dati

Qual è la probabilità che il singolo ETF salga, dato che il rendimento semplice dalla prossima apertura alla quinta chiusura raggiungerà almeno il 4% in valore assoluto? Per ogni ETF idoneo P01 e data si produce una probabilità prima di conoscere il movimento. Si valuta il segno solo sugli estremi osservati. Nessuna coppia o selezione.

| Paniere | Ticker distinti | Segnali | Esiti validi | Estremi | Rialzi |
|---|---:|---:|---:|---:|---:|
| USA | 72 | 50.481 | 50.481 | 5.094 | 2.896 |
| Europa | 124 | 75.010 | 70.458 | 3.828 | 2.013 |
| TR | 1.308 | 668.083 | 565.074 | 41.753 | 22.418 |

Gennaio 2024–ottobre 2026. Dei 793.574 segnali, 107.561 hanno un percorso futuro non valido, soprattutto in TR. Possibile distorsione da dati mancanti. Per 90.423 segnali senza dati tecnici sufficienti resta la frequenza sostitutiva di ET157. Fra questi 267 estremi valutabili (13 EU, 254 TR). Le probabilità originali ET151 full e le metriche dei controlli coincidono con ET157. Finestre sovrapposte e possibili ETF comuni ai panieri.

## B e C · Come cambia la previsione

B stima un'intercetta e mantiene pendenza uno. C stima anche la pendenza, libera di assumere valori negativi. Si applica la logistica a intercetta più pendenza per il logit della probabilità ET151. Le stime usano la massima verosimiglianza, separatamente per mercato. Ogni mese si includono tutte le previsioni ET151 tecnicamente valide dal 2022 con estremo già maturo, origine entro t−6 al primo segnale del mese. Nessuna finestra mobile di addestramento. Verificati 34 aggiornamenti per mercato e variante.

| Brier sugli estremi, inferiore è meglio | USA | Europa | TR |
|---|---:|---:|---:|
| Costante 50% | 0,25000 | 0,25000 | 0,25000 |
| Frequenza cumulativa ET157 | 0,24898 | 0,25514 | 0,25487 |
| ET151 | 0,26354 | 0,25209 | 0,26769 |
| B · intercetta | 0,26474 | 0,25182 | 0,27110 |
| C · intercetta e pendenza | 0,24889 | 0,26292 | 0,25765 |

La sola intercetta in Europa avvicina la media prevista dal 59,27% al 53,32% rispetto al 52,59% osservato. Il Brier scende appena. Negli USA C supera di 0,000095 la frequenza. In TR migliora rispetto a ET151 ma perde contro i due riferimenti semplici.

| Paniere | Rialzi reali | Media C | ECE ET151 → C | Accuratezza bilanciata ET151 → B → C |
|---|---:|---:|---:|---:|
| USA | 56,85% | 51,49% | 11,52 → 5,36 pp | 52,53 → 52,09 → 50,87% |
| Europa | 52,59% | 44,55% | 10,88 → 8,55 pp | 56,06 → 55,65 → 49,42% |
| TR | 53,69% | 46,68% | 10,14 → 8,22 pp | 51,94 → 51,41 → 47,50% |

L'ECE è la media degli scarti assoluti tra probabilità e frequenze osservate in dieci fasce fisse pesate per numerosità. Può diminuire quando le probabilità si concentrano in poche fasce. La soglia di rialzo è strettamente superiore al 50%.

## D · Stabilità e costo degli errori

| Paniere | Pendenze negative su 34 | Intervallo pendenze | Rialzi riconosciuti ET151 → C | Falsi positivi ET151 → C |
|---|---:|---:|---:|---:|
| USA | 8 | −0,013 a 0,069 | 2.235 → 2.248 | 1.585 → 1.668 |
| Europa | 16 | −0,149 a 0,097 | 1.473 → 31 | 1.108 → 49 |
| TR | 32 | −0,150 a 0,003 | 16.811 → 4.119 | 13.747 → 4.519 |

In Europa dal 5° al 95° percentile le probabilità sugli estremi passano da 28,09–92,37% a 38,95–48,82%. C segnala appena 80 rialzi e ne perde 1.982. B ne riconosce 1.159 con 840 falsi positivi. La pendenza vicina a zero attenua le differenze individuali e quella negativa inverte il verso del segnale entro il mese.

C batte la frequenza in 2 periodi annuali su 3 negli USA, 0 in Europa e 1 in TR (2026 fino a ottobre). Nei cinque sfasamenti ogni cinque sedute i conteggi sono 4, 0 e 1. I controlli condividono dati. Escludere gli estremi con frequenza sostitutiva non cambia il verso del confronto con ET151 o frequenza.

## E · Incertezza

Differenza Brier C meno riferimento, valori negativi favorevoli. Intervalli percentili da 5.000 ricampionamenti circolari di 21 sedute, mantenendo insieme tutti gli ETF della data. Bonferroni su nove confronti al 5% complessivo.

| Mercato | ET151 | Frequenza | Costante 50% |
|---|---|---|---|
| USA | −0,01466 [−0,05453 a 0,01501] | −0,00010 [−0,00152 a 0,00131] | −0,00111 [−0,00547 a 0,00243] |
| EU | +0,01083 [−0,05786 a 0,08621] | +0,00778 [−0,00075 a 0,01837] | +0,01292 [−0,00822 a 0,03678] |
| TR | −0,01004 [−0,07711 a 0,03437] | +0,00277 [−0,00240 a 0,00934] | +0,00765 [−0,00485 a 0,02191] |

Tutti gli intervalli includono zero. Lo storico è già stato esplorato. La conferma richiede nuove date. Prossima ipotesi per L04 da preregistrare, verificare se una pendenza vincolata verso uno conserva più informazione direzionale rispetto alla stima libera.

## Replica

Dalla directory ET con gli input del progetto eseguire bash et158/replica.sh. Per ricalcolare i risultati dai soli file NPZ dello ZIP eseguire python et158/score.py e python et158/diagnosis.py dalla directory superiore. Nei file NPZ ogni riga usa day[t], tick[j], family, valid, g e p con nomi in models. Il controllo completo richiede gli archivi precedenti elencati in inputs.sha256. I file CSV riportano coefficienti, copertura, calibrazione, metriche, errori e intervalli.