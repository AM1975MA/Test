# Perseo U48 · Verifica della capacità di ordinare i ticker

28 novembre 2026

**U44 e il ranking nativo restano il riferimento.** Aumentare la frequenza di addestramento peggiora leggermente la graduatoria nei tre panieri. Addestrare la vittoria fra coppie direttamente nel Top 10 migliora modestamente il Brier nel test condiviso. Non emerge un vantaggio comune nella scelta dei primi due ETF o nel conto.

## Impostazione e periodo

Panieri USA149, Europa165 e Trade Republic1846. Tutti i conti partono il 2 gennaio 2020 e finiscono all'apertura del 1º luglio 2026. Il fit usa soltanto esiti a 21 aperture già maturati. I prezzi precedenti dal 2019 servono al warm-up. Nel primo test le nuove stime iniziano a luglio 2021 negli USA e su Trade Republic e ad agosto 2021 in Europa. Il conto resta U44 nelle date senza stima o senza segnale. I punteggi nativi provengono dai file archiviati prima dell'apertura. USA usa la graduatoria OLC99 e i panieri locali usano le graduatorie U19. L'audit valuta la data disponibile per il nuovo esperimento. Le procedure originarie di generazione dei punteggi restano quelle degli archivi.

La valutazione predittiva tiene ferma la rosa nativa dei dieci migliori, ristretta ai titoli con i dati necessari prima della decisione. Gli esiti osservabili sono usati per la misura. La scelta dei due ETF viene formulata prima della scadenza e la tabella registra i casi in cui una valorizzazione manca. Nei conti viene modificato soltanto il secondo ETF U44 quando il modello supera il criterio prefissato. Il prezzo d'entrata e gli stop restano quelli del motore. I quattro scenari simulano 15 o 30 punti base per lato più un'unità per ordine, il ritardo operativo e lo stress combinato. Le colonne che riportano differenze di conto misurano variazioni rispetto a U44.

## Più date di addestramento a parità di modello

La regressione Ridge apprende differenze di rendimento fra ETF della stessa data. Feature e rendimenti vengono centrati per data. Il peso complessivo di ogni cluster è identico e ogni mese pesa uno. Sommando gli episodi ogni cinque sedute si passa da una mediana di 48 date mensili a 219 negli USA, 223 in Europa e 223 su TR. Rimane la dipendenza tra esiti a 21 sedute sovrapposti. Per la variante con ancoraggio, il punteggio è 75% percentile nativo e 25% percentile del nuovo modello. Percentili e soglie sono fissati prima del test.

| Paniere | Date con ranking misurabile | Spearman nativo | Spearman con fit mensile e ancoraggio | Spearman con fit settimanale e ancoraggio | Δ top 2 settimanale vs nativo |
|---|---:|---:|---:|---:|---:|
| USA | 60 | 0,098 | 0,095 | 0,094 | −0,03 pp log |
| Europa | 49 | 0,085 | 0,077 | 0,060 | −0,46 pp log |
| Trade Republic | 43 | −0,050 | −0,048 | −0,053 | −0,21 pp log |

Il delta Top2 indicato è il differenziale medio appaiato di rendimento log a 21 sedute rispetto alla mediana della stessa rosa. Su TR entrambi i titoli sono valorizzabili in 42 date. Anche limitando la misura alle 40 date con esito Top2 disponibile simultaneamente su tutti e tre i panieri, il fit settimanale ancorato perde contro il nativo. Il fit settimanale puro ha Spearman 0,012, −0,068 e −0,048 rispettivamente su USA, Europa e TR. Il modello addestrato sull'intero universo porta quindi poca informazione aggiuntiva nella rosa già selezionata. Il confronto con il fit mensile evidenzia il costo di cambiare la densità degli esempi a parità delle altre scelte.

Il requisito di almeno 1 punto percentuale logaritmico di vantaggio previsto genera un solo cambio nella variante principale, in Europa a dicembre 2021. Il CAGR aumenta di 0,62 pp sull'intero periodo europeo. Il controllo prende esattamente lo stesso sostituto dai punteggi nativi nella stessa data. Omettendo il cambio, il conto torna a U44. Negli USA e su TR la variante primaria non cambia il portafoglio. Sugli stati appaiati, l'oracle che sceglie a posteriori il miglior sostituto e può lasciare U44 aggiungerebbe in media 3,51 punti log per stato negli USA, 1,54 in Europa e 2,27 su TR. È un limite diagnostico ottenuto con esiti futuri e serve a distinguere la disponibilità di alternative dalla capacità di individuarle.

## Allenare la probabilità di vittoria solo nel Top 10

Protocollo supplementare fissato dopo la prima prova. La regressione logistica prende una coppia di strumenti dello stesso mese. Mantiene il punteggio nativo come prior e stima una correzione regolarizzata da storia prezzi, drawdown e forza del cluster. Si confrontano il fit locale, quello condiviso e quello stimato sui due panieri diversi. I training ridistribuiscono il peso del mese fra i mercati già maturi. Il test condiviso mira a valutare se confronti simili negli altri mercati aiutano, sapendo che i panieri condividono molti shock ed esposizioni.

| Paniere | Date comuni ai fit | Coppie ordinate correttamente, nativo → condiviso | Brier, nativo → condiviso | Vantaggio Top2 vs mediana, nativo → condiviso |
|---|---:|---:|---:|---:|
| USA | 54 | 54,20% → 54,20% | 0,2498 → 0,2486 | +2,72 → +2,71 pp log |
| Europa | 41 | 53,50% → 53,44% | 0,2497 → 0,2488 | +1,09 → +1,02 pp log |
| Trade Republic | 32 | 46,83% → 46,84% | 0,2636 → 0,2609 | +0,87 → +0,87 pp log |

Il Brier scende nei tre panieri, ma i miglioramenti rientrano negli intervalli simultanei. Il modello condiviso modifica il Top2 nativo in 3 date negli USA, 3 in Europa e 2 su TR. Sul calendario identico dei tre panieri (30 date, di cui 29 con esito Top2 per tutte le varianti) migliora il Brier e lascia il rendimento Top2 sostanzialmente invariato su TR, con un lieve peggioramento negli altri due. Su Trade Republic il Brier del modello resta superiore a 0,25, il valore che si ottiene assegnando probabilità 50% a ogni confronto. Il fit sui soli altri due panieri raggiunge un Top2 medio relativo di +3,21 punti log negli USA, rispetto a +2,72 del nativo. La tendenza è locale e l'intervallo include zero. Su TR lo Spearman resta negativo nel sottoinsieme di titoli. Le misure di probabilità stimata, ordinamento medio e profitto dei primi due catturano aspetti diversi.

### Dal ranking al conto

Lo scenario ordinario esegue i cambi mensili quando la probabilità di battere il secondo ETF U44 raggiunge il 55%.

| Paniere | U44 CAGR / MaxDD | Δ CAGR fit condiviso | Δ CAGR fit locale | Cambi condiviso / locale |
|---|---:|---:|---:|---:|
| USA | 47,16% / −22,35% | −2,17 pp | −0,06 pp | 12 / 11 |
| Europa | 26,52% / −25,64% | −3,25 pp | −3,02 pp | 10 / 9 |
| Trade Republic | 28,71% / −26,95% | −0,04 pp | +0,69 pp | 29 / 27 |

Su TR il fit locale migliora il MaxDD di 0,57 pp nello scenario ordinario. Il vantaggio sul CAGR scende a +0,10 pp a 30 punti base, +0,03 pp con una seduta di ritardo e diventa −0,12 pp nello stress combinato. Gli intervalli includono zero e la media log annualizzata cambia segno omettendo i tre mesi migliori. Il fit condiviso può superare il sostituto nativo sulle stesse date negli USA, ma entrambi perdono rispetto a lasciare U44 agire. Su Europa il sostituto nativo sulle stesse date ha CAGR 23,69%, contro 23,27% del condiviso e 26,52% di U44. La selezione delle date resta decisiva quanto l'ordine degli ETF.

## Verifiche e conclusione

Sono stati ricontrollati 88 conti del primo esperimento e 27 del secondo. Il primo include 1.116 rami economici dallo stesso stato e sei confronti che alterano il presente e tagliano il futuro per verificare feature e fit. Nei due esperimenti rispettivamente 322 e 381 stime riportano l'ultima maturità usata. Le curve U44 a costi ordinari e raddoppiati coincidono con l'archivio. Gli intervalli sui risultati dei conti campionano gli stessi blocchi di sei mesi sui 78 mesi di analisi. Le misure predittive mantengono i mesi mancanti nel calendario comune. Lo storico è già noto alla ricerca e il confronto comune si ferma al 1º luglio 2026.

**Risultato operativo della ricerca.** Conservare il ranking nativo e il conto U44. La logistica sulle coppie è da considerare un possibile stadio di confidenza, dato il piccolo guadagno di Brier. Prima di usarlo per aumentare il numero dei cambi serve mostrare che riconosce i mesi in cui il secondo ETF è battibile al netto dei costi e che mantiene il risultato sulle nuove date dei tre panieri. Le due prove U48 motivano un test mirato della qualità del segnale con dati nuovi, senza abbassare le soglie sulla base delle operazioni appena osservate.
