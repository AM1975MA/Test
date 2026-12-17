# ET121B · Come cambia la scelta dei due a parità di rosa

17 dicembre 2026 · [Scheda](https://github.com/AM1975MA/Test/commit/758fbddd4b71cdec7ad33fc89973d2aa50496dde) · [Scelte congelate](https://github.com/AM1975MA/Test/commit/29259b237a0798af4fb2d67ab00cbc2df1bd029f) · [Tabelle](out/summary.csv) · [Intervalli](out/bands.csv)

**Esito locale.** Su TR il modello esteso può essere utile per formare la rosa. La volatilità da sola restituisce quasi lo stesso risultato. Non è provata la capacità di scegliere meglio la direzione o la convenienza economica.

Il primo codice costruisce dieci nominativi. Il secondo sceglie i due tra questi. O usa la graduatoria ORIG, P la probabilità di forte rialzo ET90, V la volatilità relativa, S la probabilità di segno positivo condizionata a un movimento estremo. Non sono regole di U109 o F7. Ogni cella indica rialzi / ribassi di almeno cinque punti dalla mediana su 100 posti nei 50 mesi comuni.

| Rosa e scelta | USA | EU | TR |
|---|---:|---:|---:|
| OO | 29 / 16 | 25 / 11 | 30 / 19 |
| OP | 29 / 32 | 15 / 22 | 37 / 21 |
| OS | 21 / 16 | 14 / 15 | 11 / 15 |
| PO | 29 / 23 | 21 / 15 | 48 / 29 |
| PP | 32 / 33 | 16 / 17 | 41 / 41 |
| PS | 27 / 18 | 13 / 14 | 40 / 25 |
| VO | 27 / 25 | 23 / 12 | 47 / 28 |
| VP | 32 / 32 | 14 / 19 | 40 / 40 |
| VS | 26 / 24 | 14 / 16 | 36 / 25 |

Con scelta finale S in TR, la rosa P porta la quota di rialzi dall’11% al 40%. Differenza +29 punti, intervallo simultaneo [4,95, 53,05] su 48 confronti. L’aumento rimane con blocchi di 3 e 12 osservazioni. Contro V è +4 [−9,50, 17,50]. Il saldo rialzi meno ribassi migliora di 19 punti contro O ma l’intervallo copre zero. Con la stessa rosa P, scegliere per O dà 48 rialzi e 29 ribassi, scegliere per P ne dà 41 e 41. Nessuna interazione fra i criteri esclude zero. Sono dati esplorativi, senza misure della dimensione dei guadagni.

Dal 2024 in TR, sui 33 mesi disponibili, PO intercetta 33 rialzi e 22 ribassi su 66, VO 33 e 19 su 66, PP 30 e 29 su 66. Le tre rose usano lo stesso universo con copertura comune. Per ORIG un posto fra i dieci cambia in EU a luglio 2022 e settembre 2023 e in TR a ottobre 2024. Nessuna variazione dei primi due O o P rispetto a ET121. Nessun recupero dopo la lettura degli esiti. Sulla griglia gennaio 2022 – ottobre 2026 il campione appaiato esclude maggio e giugno 2022, novembre e dicembre 2023, gennaio, aprile e giugno 2025 e ottobre 2026. I blocchi possono attraversare queste lacune. Replicare con bash et121b/replica.sh da et.
