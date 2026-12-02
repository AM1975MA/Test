# Perseo · Quantile di perdita a cinque aperture

Protocollo fissato prima del calcolo dei punteggi. Questa prova misura la previsione del rischio sul portafoglio ombra U44 dei tre panieri. Il periodo 2022–26 è già stato utilizzato in altre ricerche Perseo.

## Osservazione

Usare il campo `core` per USA, EU e TR in `../u86/results/BASE_RISERVA.csv.gz`, con `bps=15`. In `../u86/source75.py` questo campo è il valore del portafoglio U44 alle aperture locali, già comprensivo dei costi della sua strategia. La riserva di confronto è liquidità a rendimento zero. Alcune riserve effettive di U75 investono in un indice. Il confronto con cash riguarda tutti i giorni del conto ombra e non misura la convenienza di liquidare o di rientrare.

Per un ordine ipoteticamente eseguibile all’apertura locale E, il bersaglio è il logaritmo di `core[E+5] / core[E]`, con indici di seduta separati per ciascun paniere. La decisione è datata alla chiusura della seduta locale precedente. A quel punto si osserva il valore dell’apertura precedente, senza usare l’apertura di esecuzione. Come controllo di coerenza con il replay esistente, il bersaglio deve coincidere con il campo originario `outcome_cash` del file U86 `RIENTRO_PREVISIONI.csv.gz` entro 1e-12.

## Modello e confronto

Stimare separatamente per ogni paniere il quantile 10% con una regressione quantilica lineare, intercetta e due variabili. La prima è il log-rendimento cumulato delle ultime cinque sedute. La seconda è la radice della media dei quadrati delle parti negative degli ultimi venti log-rendimenti giornalieri, includendo uno zero per ogni rendimento non negativo. Entrambe le finestre terminano all’apertura precedente E. Usare il risolutore HiGHS, senza penalizzazione, selezione di feature, ottimizzazione delle finestre o delle soglie. Il controllo è il decimo percentile empirico dei medesimi bersagli di addestramento (interpolazione lineare).

Riaddestramento mensile espansivo. Prima apertura valutabile da gennaio 2022, ultima apertura di esecuzione con cinque successive osservate nel file. Al fit entrano esclusivamente righe complete con apertura terminale strettamente anteriore al primo giorno di calendario del mese di E. Si accettano le date locali presenti, senza riempire giorni mancanti. Gli ultimi cinque segnali senza esito restano nell’archivio delle previsioni con bersaglio vuoto.

## Misura e verifiche

Misura primaria per paniere è la perdita quantilica media, `max(0.1*(y-q), -0.9*(y-q))`, sulle medesime righe dei due modelli. Un valore inferiore è migliore. Salvare numerosità, copertura della coda inferiore (quota di esiti strettamente sotto q, nominale 10%), differenza della perdita e riduzione percentuale. Per descrivere l’incertezza della differenza modello meno controllo fare un bootstrap circolare appaiato di blocchi di venti sedute, 2.000 replicazioni, seed 20261202 separatamente per ciascun mercato. Gli orizzonti sovrapposti e l’affinità EU/TR impediscono di sommare le righe come scommesse indipendenti.

Il solo segnale descrittivo vale uno quando il quantile stimato scende sotto quello storico. Ricalcolare l’intera serie con taglio al 15 giugno 2023 e confrontare sul prefisso tutti i quantili e segnali, inclusi quelli privi di esito al taglio. Nessun ordine né performance di trading. Un miglioramento predittivo condiviso richiede una perdita media inferiore in tutti e tre i panieri; la copertura e gli intervalli descrivono solidità ed eventuali limiti.

## Riproduzione

Dalla radice del repository, con Python, NumPy, pandas, SciPy e scikit-learn, eseguire:

```bash
python research/perseo_20261124/forecast_quantile/studio.py
```

Il comando verifica bersagli, date di disponibilità e prefisso prima di scrivere `SINTESI.csv` e `PREVISIONI.csv.gz`. Ambiente verificato con NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 e scikit-learn 1.8.0.

| Input dal ramo U86 | SHA-256 |
|---|---|
| `BASE_RISERVA.csv.gz` | `9c2c667966ba2480e788276886248c2590b98a6ead38c9a31c518a7eee579f61` |
| `RIENTRO_PREVISIONI.csv.gz` | `e3f09ddd260dc0199d42a68f5d37eb754abe9e235297a2dac842fb51ba3a693d` |

**Diagnostica aggiunta in revisione dopo il primo calcolo.** Dividere le origini in cinque gruppi secondo l’offset di seduta. All’interno di ciascun gruppo le finestre da cinque sedute sono disgiunte. Riportare quanti gruppi favoriscono il modello e i valori estremi del differenziale di pinball. Il criterio primario resta quello fissato sopra.
