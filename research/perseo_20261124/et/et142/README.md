# ET142 · Le variazioni dei quantili aiutano negli USA su poche date

18 dicembre 2026 · [Protocollo](../../../../docs/perseo/esperimenti/2026-12-18_ET142ABCDE_v1.md) · [Misure complete](summary.csv) · [Cambi di decisione](switches.csv) · [Bande](bands.csv)

**Nessuna promozione.** D è la sola aggiunta che migliora l’accuratezza bilanciata degli USA su entrambi i riferimenti principali. Corregge un mese sul riferimento completo e due su ET140B, con date diverse. Nell’analisi per componente il 90° percentile merita una verifica futura. Nessun vantaggio generalizzabile fra i mercati.

## Disegno

Si prevede se nei dieci di R prevalgano i forti rialzi o i forti ribassi relativi. Soglia ±5 punti percentuali dalla mediana P01 fra aperture mensili. I neutri non votano. Esclusi pareggi e mesi senza dieci esiti validi. Gennaio 2024–ottobre 2026, 26 mesi USA (18 positivi e 8 negativi), 29 EU (17 e 12), 31 Trade Republic (20 e 11). Storico già usato. Nessun cambiamento ai nomi R, ai segnali P e q, agli altri layer o al conto. Non si simulano rendimenti di portafoglio.

La BA è la media fra percentuali di maggioranze positive e negative riconosciute. Una previsione costante vale 50%. Ogni riga aggiunge solo la variabile indicata o, per D, un blocco di tre variazioni. M è la media dei logit di P pesata per probabilità di estremo q. D nella formula di dispersione è la deviazione standard non ponderata dei dieci logit. Le variazioni confrontano piani mensili consecutivi, anche quando cambiano i nomi.

| Prova | Variabile aggiunta |
|---|---|
| A | Prodotto fra variazione di M e variazione della dispersione |
| B | Variazione di M divisa per dispersione corrente più 0,000001 |
| C | Distanza Wasserstein-1 fra i dieci logit di due mesi consecutivi con segno della variazione di M |
| D | Variazioni di Q10, Q50 e Q90, quantili dei dieci logit con interpolazione lineare |
| E | Variazione di Q90 − 2Q50 + Q10, combinazione lineare dei tre segnali di D |

## Quanto aggiunge ogni prova?

Variazioni in punti percentuali. Il riferimento completo F include ET140B e i sette indicatori ET141, contando la velocità una volta sola. F è un controllo sperimentale con 15 variabili rispetto a pochi mesi. Il confronto con ET140B mostra la sensibilità alla scelta di riferimento.

| Prova | F USA | F EU | F TR | ET140B USA | ET140B EU | ET140B TR |
|---|---:|---:|---:|---:|---:|---:|
| BA iniziale | 46,53% | 48,53% | 34,55% | 55,56% | 48,04% | 43,18% |
| A | 0,00 | −5,88 | +4,55 | −6,25 | −7,11 | +0,45 |
| B | −6,25 | −2,94 | 0,00 | 0,00 | +7,11 | 0,00 |
| C | −6,25 | 0,00 | −2,50 | +6,25 | −1,23 | 0,00 |
| D | +6,25 | −2,94 | −7,05 | +9,03 | 0,00 | +4,55 |
| E | −12,50 | 0,00 | +4,55 | −2,78 | 0,00 | 0,00 |

**USA.** D su ET140B sale al 64,58%. Riconosce 12/18 maggioranze positive e 5/8 negative contro 11/18 e 4/8. Corregge maggio e luglio 2026. AUC da 0,528 a 0,569 e Brier da 0,282 a 0,272. Su F migliora solo febbraio 2026, da 3 a 4 maggioranze negative corrette. Sul controllo ET140B con W1 senza segno perde 2,78 punti. La conclusione dipende dalla base.

**Europa.** B su ET140B porta la BA al 55,15% correggendo giugno 2025 e giugno 2026, un mese per direzione. Su F scende al 45,59%. C aggiunta a ET140B già con W1 vale +4,17 punti, ma su F non sposta alcuna classificazione.

**TR.** D su ET140B porta la BA al 47,73%, sotto il riferimento costante. Su F perde l’unica maggioranza negativa riconosciuta. A ed E su F salgono entrambe al 39,09% e peggiorano il Brier. Nessuna delle cinque varianti supera il 50% su nessuno dei due riferimenti principali.

## Controllo descrittivo sui quantili separati

| Singola variazione | F USA | F EU | F TR | ET140B USA | ET140B EU | ET140B TR |
|---|---:|---:|---:|---:|---:|---:|
| Q10 | −6,25 | +4,17 | +2,50 | 0,00 | −4,17 | 0,00 |
| Q50 | 0,00 | −2,94 | 0,00 | +2,78 | −2,94 | +2,50 |
| Q90 | +6,25 | 0,00 | −2,50 | +15,28 | −4,17 | 0,00 |

Il segnale USA emerge dalla parte alta. Q90 su ET140B raggiunge 70,83% con 12/18 maggioranze positive e 6/8 negative. Corregge solo luglio 2024, maggio 2026 e luglio 2026. Nel 2025 nessuna decisione cambia. Nel 2022–23 nessun guadagno di BA. Il Brier scende a 0,260, ancora sopra 0,250 della previsione al 50%. Il guadagno su F deriva da un solo mese. Q90 riguarda il punteggio dei dieci, non il quantile dei rendimenti futuri. La prova non dimostra che la coda superiore anticipi sistematicamente il deterioramento.

## Incertezza, replica e ripresa

Sei dei 30 contrasti principali non cambiano alcuna decisione. Per gli altri 24 le bande simultanee al 95% comprendono zero a tutte le durate. Per D USA contro ET140B l’inviluppo va da −12,86 a +30,92 punti. Bootstrap sincronizzato su 34 mesi di calendario con 12.000 repliche per durata di 3, 6 e 12 mesi. Due repliche a 3 mesi escluse per classe assente. I singoli quantili e il controllo con W1 sono diagnostici, fuori dalla famiglia principale.

Da research/perseo_20261124/et eseguire `bash et142/replica.sh`. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. ET141 fornisce i dati derivati congelati. Allenamento locale crescente dal 2022, con soli piani terminati prima della previsione. Riprodotti ET140B e il controllo con W1. Verifica diretta di formule, etichette, BA e AUC. Secondo solutore sulle 2.448 previsioni delle varianti 2024–26, scarto massimo assoluto inferiore a 0,0000003. Replica interna con cinque CSV identici.

[Registrazione](https://github.com/AM1975MA/Test/commit/c896869c2e5813d9b3b92a203ab0b8fe0ef54334) · [Previsioni](https://github.com/AM1975MA/Test/commit/aa8120f64c61c2d76d27339354c3de7535ec3f13) · [Risultati](https://github.com/AM1975MA/Test/commit/ad7bba2fe8b09fe466c665635b8f31877e047e28) · [Variabili](features.csv) · [Punteggi](predictions.csv)

Proposta di riesame su date nuove, tenere fisso ET140B e confrontare Q90 e D sulle stesse date, contando separatamente maggioranze negative corrette ed errori introdotti. Nessuna modifica a UNICA, E14 o V01.