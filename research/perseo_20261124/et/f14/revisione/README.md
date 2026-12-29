# F14 · Verifica indipendente delle previsioni

Il verificatore ricostruisce le settimane ISO dai calendari di ciascun mercato e ricalcola le stime senza importare lo stimatore principale. Usa i saldi c1 congelati di F13 Z, del passivo I e di EJ H. Per ogni revisione h le variabili e la fascia di volatilità usano prefissi che terminano all'apertura h−1. La fascia resta fissa per classificare lo stato a fine orizzonte.

Una coda rende disponibili i rendimenti da h+1 a h+22 soltanto a partire da h+27. Dopo 26 etichette mature la replica prevede le quattro classi dell'indice, la perdita di Z, il guadagno di H di almeno il 10% e il rendimento non positivo di I. Quest'ultimo evento è stimato su tutte le settimane e consultato in presenza di un rimbalzo, definito da I positivo a cinque sedute e non positivo a 21. Il veto al taglio usa un recupero assoluto di H a cinque sedute o una probabilità di forte rialzo superiore alla frequenza cumulativa.

La selezione delle quattro memorie usa una seconda coda con il punteggio di Brier delle ultime 52 previsioni maturate. Fino a 12 errori disponibili resta valida la media cumulativa. La scelta avviene separatamente per il regime e per i tre obiettivi binari. A stime concluse il verificatore controlla anche date, classi realizzate, probabilità e segnali nei diari CSV. Per i segnali a soglia usa le probabilità a piena precisione dell'archivio NPZ verificato, evitando decisioni basate sull'arrotondamento del CSV.

Dalla radice della replica, con le asserzioni attive e la variabile DEST impostata sulla cartella di uscita, eseguire il comando seguente.

```bash
python3 -B f14/revisione/verifica.py sim3 sim13r sim14 "$DEST"
```

| Controllo sulle 93 composizioni | Esito |
|---|---:|
| Revisioni settimanali | 31.899 |
| Revisioni con stima | 29.016 |
| Revisioni con almeno 13 errori maturi | 27.342 |
| Assegnazioni di memoria sui quattro obiettivi | 116.064 |
| Assegnazioni diverse dalla media cumulativa | 72.677 |
| Margine minimo sulla scadenza delle etichette | 5 sedute |
| Scarto massimo sulle probabilità | < 7 × 10⁻¹⁶ |
| Scarto massimo sul punteggio di Brier | < 8 × 10⁻¹⁶ |
| Difformità | 0 |

La prima stima cade il 9 novembre 2020, la prima selezione interna il 15 marzo 2021. Il confronto richiede uguaglianza per date, stati, numerosità e scelte, con tolleranza assoluta di 2 × 10⁻¹³ sui decimali.

Le settimane hanno orizzonti sovrapposti, così come i panieri condividono titoli. I conteggi misurano il volume dei controlli tecnici. L'esito dipende dai saldi in ingresso e non prova la disponibilità in tempo reale dei prezzi, delle rettifiche o delle composizioni storiche. Contabilità e selezione mensile delle strategie sono verificate separatamente.
