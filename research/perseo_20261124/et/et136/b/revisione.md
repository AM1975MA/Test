# ET136B · Controprova indipendente sulle posizioni estreme

**Nessun saldo tra primi e ultimi due esclude zero nelle bande simultanee.** Per ciascun metodo i conteggi riguardano il destino dei due nomi scelti entro la stessa decina di R. Ogni mese compare due volte nel denominatore dei conteggi. Le bande ricampionano mesi interi.

| Paniere | Ordine | Posti 1–2 | Posti 3–8 | Posti 9–10 | Saldo in punti percentuali |
|---|---|---:|---:|---:|---:|
| USA | R | 20 | 29 | 17 | +4,55 |
| USA | I | 16 | 38 | 12 | +6,06 |
| USA | A | 11 | 50 | 5 | +9,09 |
| EU | R | 17 | 39 | 12 | +7,35 |
| EU | I | 17 | 41 | 10 | +10,29 |
| EU | A | 13 | 41 | 14 | −1,47 |
| TR | R | 15 | 30 | 19 | −6,25 |
| TR | I | 16 | 34 | 14 | +3,13 |
| TR | A | 17 | 31 | 16 | +1,56 |

In USA R colloca il 30,30% dei prescelti nei primi due ma anche il 25,76% negli ultimi due. Negli stessi mesi A perde nove vincitori e riduce di dodici il numero di ultimi rispetto a R. In TR le frequenze di A ai due estremi sono quasi uguali. Nessun vantaggio direzionale robusto risulta da queste differenze. Gli ultimi due della decina possono avere rendimenti positivi, così come i primi due possono avere rendimenti negativi.

L’unico scostamento dall’attesa che esclude zero a ogni lunghezza di blocco riguarda Q negli USA, con minori frequenze sia negli ultimi due (4/66), sia nelle due code complessive (11/66). La minore esposizione agli ultimi posti si accompagna a soli sette vincitori interni. La diagnosi nasce dopo la lettura di ET136 e non modifica il suo esito.

## Riproduzione

Eseguire `OPENBLAS_NUM_THREADS=1 python -B et136/review_b.py` da `research/perseo_20261124/et`. La verifica ricalcola posizioni e rendimenti con la replica indipendente ET136. Ricava il credito degli ultimi due invertendo il segno dei rendimenti. Controlla le 792 righe mensili, le 24 sintesi, i 240 profili per posizione e i 360 risultati delle bande simultanee su 120 contrasti. Le bande che escludono zero sono 2, 4 e 9 con blocchi rispettivamente di 3, 6 e 12 mesi.
