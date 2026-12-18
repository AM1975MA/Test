# ET134B · Verifica indipendente dell’ordine e dell’accesso

18 dicembre 2026 · Da `research/perseo_20261124/et` eseguire `OPENBLAS_NUM_THREADS=1 python -B et134/review_b.py`.

**Tutte le 1.740 posizioni I sono riprodotte** calcolando il rango di ORIG fra i dieci nomi di R per ogni piano. La verifica ricostruisce le date osservabili dagli esiti individuali. Corrispondono i conteggi mensili, le 144 sintesi, le 18 scomposizioni e le 252 bande simultanee. La scomposizione segue il passaggio da R a I e poi a ORIG. Il primo passaggio misura l’ordine interno, il secondo l’accesso a nomi esterni alla decina.

| Paniere | Mesi dal 2024 | Δ T2 ORIG − R | Ordine I − R | Accesso ORIG − I | Mesi con esclusioni | Occorrenze escluse su posti ORIG |
|---|---:|---:|---:|---:|---:|---:|
| USA | 33 | +0,1535 | +0,1281 | +0,0254 | 8 | 10 su 66 |
| EU | 34 | +0,0588 | +0,0408 | +0,0180 | 7 | 7 su 68 |
| TR | 28 | +0,1395 | +0,0219 | +0,1176 | 23 | 42 su 56 |

In ciascun paniere le occorrenze escluse dai dieci di R fra le prime due di ORIG sono anche fuori dai primi venti di ET90. Le 42 occorrenze escluse in TR comprendono 8 rialzi forti e 5 ribassi. Al loro posto I inserisce 14 rialzi e 16 ribassi. Su TR la componente di accesso scende a +0,0283 se si includono i quattro mesi aggiuntivi con primi due posti osservati. La prevalenza dell’accesso sul riordino è quindi sensibile al campione.

La verifica delle bande usa le molteplicità mensili di ciascun ricampionamento. Sette bande escludono lo zero, tutte a 12 mesi. Nessuna di queste riguarda i tre confronti diretti tra ORIG, I e R. La scomposizione è descrittiva e dipende dall’ordine dei passaggi.
