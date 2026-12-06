# U110 · Rientri dopo uno stop

Tre regole definite nel [protocollo](PROTOCOLLO.md) sono state confrontate con U109 su 82 rotazioni, dall'apertura del 2 gennaio 2020 all'apertura del 2 novembre 2026. Per USA ed Europa il controllo usa i sostituti locali di U109. Per Trade Republic usa la coppia aggiornata dopo un acquisto intramensile di U90. Capitale iniziale 10.000, 15 punti base per lato più 1 per ordine, prima delle imposte. Pesi mensili, coppie di ETF e soglie protettive sono quelli del controllo.

| Regola | CAGR USA | DD massimo USA | CAGR Europa | DD massimo Europa | CAGR TR | DD massimo TR |
|---|---:|---:|---:|---:|---:|---:|
| U109 | 44,53% | −27,79% | 19,85% | −27,12% | 25,57% | −25,96% |
| RANGE | 40,92% | −26,29% | 19,98% | −22,89% | 20,39% | −30,88% |
| SUPERSTITE | 42,22% | −27,79% | 20,32% | −25,17% | 23,35% | −26,39% |
| RIPRESA_UTILI | 44,53% | −27,79% | 19,85% | −27,12% | 25,57% | −25,96% |

In Europa SUPERSTITE cambia i titoli, il verso o il tipo degli ordini in dieci sedute, tutte nel 2020. A partire dal 2024 il CAGR è 27,5541% per la variante e 27,5459% per il controllo. A costi variabili raddoppiati il vantaggio complessivo è circa mezzo punto annuo, con un'apertura di ritardo è 0,29 punti. RANGE migliora maggiormente il drawdown europeo sul periodo completo, ma dal 2024 rende il 25,95% contro il 27,55% del controllo.

Negli USA e su TR ciascuna delle due regole attive riduce il CAGR. Lo stesso accade raddoppiando i costi e ritardando di una seduta i segnali. Ponendo in cassa la quota dei prodotti dedicati ai semiconduttori, TR rende 17,06% con U109, 13,88% con RANGE e 15,29% con SUPERSTITE. RIPRESA_UTILI produce la stessa serie di ordini e NAV di U109 su tutti i panieri. Una gamba risultava ancora sospesa per presa di profitto dopo almeno una seduta in 65 sedute USA, 39 europee e 10 TR. In nessuna era anche l’unica famiglia detenuta da U90 alla chiusura precedente. Nessun vantaggio misurato supera l'incertezza della differenza mensile con intervalli simultanei al 95% sui nove confronti. Il periodo era già stato utilizzato dal progetto.

## Esecuzione e controlli

RANGE richiede una chiusura successiva alla seduta di stop per sbloccare sopra il massimo. Sotto il minimo rinvia la scadenza ordinaria, conservando la possibilità di una conferma ordinaria. SUPERSTITE può usare la chiusura della seduta di stop per il primo acquisto dall'apertura seguente. La famiglia deve essere unica nel portafoglio di fine seduta di U90, secondo le quantità ricostruite dagli ordini. Se U90 ha una famiglia diversa e la chiusura è inferiore al prezzo di stop, il rientro è rimandato. RIPRESA_UTILI richiede che la gamba fosse già sospesa all'apertura precedente e che la chiusura superi tutte e cinque le chiusure anteriori. L'eventuale ripristino usa la stessa formula dei pesi di U93. Sui test con ritardo aggiuntivo anche queste informazioni vengono ritardate.

Le NAV del controllo riproducono U109 con errore assoluto massimo inferiore a 0,000001 unità di conto. Il confronto degli ordini di base verifica data, ticker, tipo, prezzo, controvalore e costo. Per tutte le regole e gli stress si sono ricostruiti separatamente piani, segnali, NAV e ordini utilizzando dati fino al 14 giugno 2024. Le NAV e gli ordini del periodo comune coincidono entro la tolleranza numerica. Il motore riconcilia ogni conto con il registro degli scambi.

Una seduta con ordini diversi si conta confrontando ticker, tipo e verso di ogni ordine fino all'ultima apertura di valutazione esclusa. Le differenze di importo dovute al capitale accumulato vengono ignorate in questo conteggio. Le sedute di segnale contano invece l'intervento della regola sulla disponibilità di una gamba con peso positivo. La prova senza semiconduttori usa un replay distinto per entrambi i conti. La vista VanEck TR attribuisce ogni intervallo apertura-apertura in base alle posizioni di U90 note alla chiusura precedente la prima apertura. L'incertezza usa 12.000 ricampionamenti appaiati per blocchi di sei mesi, sincroni fra i tre panieri, con intervalli simultanei.

[Metriche e stress](risultati/sintesi.csv) · [Confronti per periodo](risultati/periodi.csv) · [Sedute con ordini diversi](risultati/ordini_diversi.csv) · [Incertezza](risultati/incertezza.csv) · [Intervalli VanEck su TR](risultati/vanEck_TR.csv)

## Riproduzione

Dalla directory U110, con gli archivi storici originali U92 e U30 raccolti in una cartella, impostare INPUT_PERSEO al percorso assoluto di quella cartella e PERSEO_WORK a una directory di lavoro. I file giornalieri e gli ordini sono disponibili anche nella directory risultati.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$PERSEO_WORK"
python ../u92/bars.py "$INPUT_PERSEO" "$PERSEO_WORK/barre"
python ../u109/quotazioni.py "$PERSEO_WORK/barre" "$PERSEO_WORK" "$PERSEO_WORK/corrette" --snapshot
for mercato in USA EU TR; do
  python prepara.py "$mercato" "$INPUT_PERSEO"
  python rientri.py "$mercato" "$INPUT_PERSEO" "$PERSEO_WORK/risultati"
done
python confronta.py "$PERSEO_WORK/risultati"
```
