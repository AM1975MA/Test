# Perseo ETF · Kronos e FinText

**Esito al 1° gennaio 2027.** Kronos-mini è integrato nella ricerca di Perseo. Restano invariati i portafogli Z e I150. Nessuna delle 48 combinazioni di modello, funzione e orizzonte soddisfa il criterio di conferma comune a TR, USA ed EU.

## Dove si concentra il segnale a 21 sedute

Accuratezza bilanciata, pari alla media fra la percentuale di rialzi riconosciuti e quella di ribassi riconosciuti. Il confronto neutro è 50%. Le colonne sul paniere e sulla performance relativa sono esplorative e sono state calcolate dopo l’analisi primaria.

| Area | Date | Kronos sui singoli ETF | Chronos sui singoli ETF | TimesFM sui singoli ETF | Kronos sulla media del paniere | Kronos sulla direzione relativa |
|---|---:|---:|---:|---:|---:|---:|
| TR | 119 | 52,01% | 49,17% | 49,67% | 55,36% | 49,98% |
| USA | 115 | 53,74% | 53,99% | 50,47% | 57,99% | 50,93% |
| EU | 114 | 53,86% | 47,00% | 48,69% | 60,56% | 50,38% |

Per Kronos l’accuratezza sui singoli ETF aumenta nel sottoinsieme successivo alla pubblicazione dei tre pesi, fino al 55,27%, 55,21% e 60,50%. Restano appena 44, 42 e 44 date, con sovrapposizione fra rendimenti. Le percentuali rappresentano una verifica retrospettiva. Negli USA Chronos Tiny a 21 sedute supera la soglia per il segno con p corretto entro l’area di 0,0456 e 0,0228 sui due blocchi. Il dato statunitense dopo la pubblicazione è 52,48%. Il confronto locale non qualifica il modello negli altri mercati.

**Il risultato sul paniere merita una verifica su date nuove.** Si confronta il segno del rendimento medio previsto con il segno della media realizzata. Sottraendo invece le medie di data a ogni singolo ETF, il vantaggio di Kronos è minimo. Sul paniere l’incremento di accuratezza rispetto all’inversione delle ultime 21 sedute è di 3,70, 4,94 e 4,05 punti percentuali. Nessuno dei tre incrementi è conclusivo. Anche il 61,84% sul paniere USA di Chronos perde significatività dopo la correzione per i confronti esplorativi.

## Quattro domande

1. **Segno.** Accuratezza bilanciata di Kronos da 47,51% a 53,86% a seconda di area e orizzonte. Gli intervalli simultanei a 21 sedute includono il 50% in tutte le aree. La direzione comune è un’ipotesi da approfondire.
2. **Ranking.** A 21 sedute l’IC medio di Kronos è 0,0054 su TR, 0,0475 negli USA e 0,0087 in EU. L’IC è la correlazione di rango tra previsione e rendimento futuro.
3. **Contributo a Perseo.** Aggiungere Kronos alla continuità X6 peggiora il ranking in 11 casi su 12. L’unico miglioramento è USA a 21 sedute, con un incremento di 0,0229. Un secondo confronto con il punteggio direzionale di X6 a 5 e 21 sedute trova un incremento solo negli USA a 21 sedute, pari a 0,0137.
4. **Rischio.** Nelle 36 combinazioni di modello, area e orizzonte la volatilità storica a 21 sedute ordina meglio gli ETF per ampiezza futura del movimento. Il confronto specifico riguarda il valore assoluto del rendimento. Non è un test di perdita estrema o di drawdown.

## Evidenze e replica

- [Protocollo](PIANO.md), [metodo e comandi di replica](METODO.md), [verifiche aggiuntive](DIAGNOSI.md), [controlli dei dati](out/controlli.csv), [copertura](out/copertura.csv) e [controllo sintetico](out/rumore.csv).
- [Misure complete per periodo](out/misure.csv), [intervalli](out/intervalli.csv) e [decisioni](out/decisioni.csv). Frequenza ogni cinque sedute, orizzonti di 1, 2, 5 e 21 sedute dal 3 giugno 2024. Dati fino al 2 novembre 2026. Totale di 7.074 coppie data–ETF e 27.709 esiti per modello, con massimo 20 titoli per data.
- [Replica numerica](out/replica_metriche.csv), [verso X6](out/X6.csv), [misure secondarie](out/secondarie.csv), [direzione comune e relativa](out/componente.csv), [cinque calendari](out/fasi.csv) e [confronto con inversione](out/paniere.csv).
- I dati privati sono in Perseo_Kronos.zip. Il comando `bash run.sh replay` ricalcola gli esiti dai percorsi archiviati. Le versioni dei pesi e del codice di base sono in fetch.py. La riproduzione delle tabelle è un autocontrollo. Manca una replica esterna su dati non esaminati.

I due confronti FinText sono le versioni Global 2023 di Chronos Tiny e TimesFM 8M. Le predizioni sono su rendimenti fra chiusure, usati per approssimare il periodo fra aperture. Le serie disponibili non sottraggono il rendimento privo di rischio. I pesi di FinCast superano lo spazio disponibile durante il test. Il modello non è classificato. Nessun ordine né modifica operativa.
