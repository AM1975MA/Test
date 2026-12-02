# U87 · L’inversione della volatilità segnala pochi episodi

Sul periodo comune 2 gennaio 2020–13 novembre 2026 la pendenza VIX/VIX3M ha individuato cinque episodi di protezione, condivisi dai tre panieri. Ridurre temporaneamente del 25% l’investimento in U75 migliora il massimo drawdown USA ed europeo e costa CAGR in tutti e tre i conti. Il massimo drawdown di TR resta quello di U75. L’allerta fallisce quindi il criterio di beneficio comune.

| Paniere | U75 CAGR / MaxDD | Cboe settimanale | Medesimo segnale mensile | Cboe settimanale con ritardo di un’apertura |
|---|---:|---:|---:|---:|
| USA | 44,95% / −22,35% | 44,18% / −20,76% | 44,11% / −21,05% | 44,17% / −21,16% |
| Europa | 25,15% / −25,64% | 25,04% / −24,66% | 24,61% / −25,64% | 24,77% / −24,66% |
| TR | 28,53% / −21,55% | 28,05% / −21,55% | 27,78% / −21,55% | 27,71% / −21,55% |

Il controllo settimanale ha attivato la protezione in 14 settimane su 359, per cinque fasi di mercato distinte e dieci ordini per conto. Fra il 2 marzo e il 27 aprile 2020 U75 USA perde il 9,07%: il taglio di un quarto del conto evita circa 2,15 punti, dopo i costi della vendita e del riacquisto. Fra il 2 e il 9 novembre 2020 U75 USA guadagna invece il 13,67% e la protezione perde circa 3,54 punti rispetto a mantenere U75. Dal 2024 il segnale settimanale costa 1,56 punti di CAGR USA, 0,12 Europa e 0,76 TR. Nei tre conti il MaxDD della stessa finestra cambia rispettivamente di 0,00, +0,98 e +0,37 punti (positivo = minore perdita). Gli intervalli bootstrap marginali per il differenziale di CAGR degli 82 mesi completi attraversano zero in ciascun paniere. Sono descrittivi del passato già utilizzato per ricerca.

I conti settimanali mantengono in media circa il 99% di esposizione a U75, incluse le settimane senza protezione. Applicando il confronto di due orizzonti alla volatilità realizzata dell’indice USA, il controllo vende molto più spesso e genera 61 ordini per conto. Parte della differenza dipende quindi dall’esposizione. Nella specifica primaria 33 controlli settimanali non dispongono di cinque date consecutive accoppiate nei due listini Cboe. La sensibilità con le ultime cinque sedute comuni rende validi tutti i 359 controlli e restituisce lo stesso percorso di patrimonio per ogni paniere.

Il NAV e il MaxDD sono misurati prima degli ordini all’apertura. Lo stress raddoppia i costi sia di U75 sia delle operazioni aggiuntive, incluso il ticket. Il benchmark di volatilità è l’S&P 500 anche per gli investimenti europei, settoriali e multi-asset. Gli input storici sono uno snapshot del 2026; il timestamp di prima pubblicazione di eventuali revisioni non è disponibile. Cboe descrive l’informazione ricavata dalle opzioni alle diverse scadenze. Il vantaggio economico della nostra regola viene misurato nel replay. [Cboe](https://www.cboe.com/tradable_products/vix/term_structure) · [Dati e manifest Cboe nel precedente OLC111](https://github.com/AM1975MA/Test/blob/26f962502db9fa3eb527423720fdea65f7698ee2/research/olc111/data/CBOE_SOURCE_MANIFEST.json)

## Riproduzione

Dalla radice del repository, con Python, NumPy e pandas, eseguire `python -B research/perseo_20261124/u87_allerta/allerta.py`. `INVERSIONE.csv.gz` contiene solo la data e l’indicatore se VIX supera VIX3M, con valore mancante se una sola delle due serie ha un’osservazione. I prezzi U75 e del benchmark sono quelli in `../u86/results`. Per ricostruire anche l’indicatore dalla fonte aggiungere `--archivio-cboe /percorso/OLC111_DATI_CBOE_20261116.zip`. Lo script controlla l’hash SHA-256 atteso `0f47af693f32aa0ccf8026f1f46bdfa61e2576215871a6ed8ffab77371ba3b13`.

`SINTESI.csv` riporta ogni variante, costo e finestra; `sum_avoided`, `sum_missed`, `sum_fees` sono somme di differenze di rendimenti giornalieri semplici, non contributi in punti di CAGR. `SEGNALI.csv.gz` e `ORDINI.csv.gz` documentano ogni data e `NAV.csv.gz` conserva i percorsi a costi nominali. `AUDIT.csv` verifica i prefissi fino al 15 giugno 2023. [Protocollo](PROTOCOLLO.md) · [Risultati](SINTESI.csv) · [Intervalli](INTERVALLI.csv)
