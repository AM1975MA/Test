# U87 · Esecuzione della riserva TR per singolo ETF

Questa pagina documenta il primo riscontro sulla coda TR con capitale inizializzato dal conto aggregato. Il confronto successivo con capitale e posizioni continui dal 2020 è disponibile per tutti e tre i panieri. [Risultati completi](RAPPORTO_STORIA.md)

**Sulle 98 aperture dal 1º luglio al 13 novembre 2026 entrambe le regole mensili migliorano il rendimento cumulato e il massimo drawdown di U75 anche ricalcolando gli ordini per ISIN.** L'anticipo settimanale del rientro riduce quasi a zero entrambi i vantaggi. Questo riscontro copre quattro cicli mensili completi e l'inizio di novembre, con due stop. Il confronto integrale dal 2020 resta quello dei portafogli aggregati.

| Regola | Rendimento cumulato | MaxDD alle aperture | Δ rendimento vs U75 | Δ MaxDD vs U75 | Ordini per ISIN | Costi in euro |
|---|---:|---:|---:|---:|---:|---:|
| U75 con conferma locale | −0,62% | −12,91% | — | — | 38 | 862,35 |
| Riserva mensile | +1,01% | −10,72% | +1,63 punti | +2,19 punti | 39 | 778,83 |
| Riserva con conferma mensile | +1,31% | −11,22% | +1,93 punti | +1,69 punti | 39 | 873,99 |
| Conferma con rientro settimanale | −0,48% | −12,79% | +0,14 punti | +0,12 punti | 42 | 911,56 |

A parità di conferma mensile, anticipare il rientro costa 1,79 punti di rendimento cumulato e aggrava il drawdown di 1,57 punti. Il 1º ottobre entrambi i conti destinano il 25% alla coppia U44 e il 75% all'ETF ampio. Il rientro anticipato del 12 ottobre, calcolato con dati disponibili il 9, ripristina le quote del 50% e 50%. Vende 15.121,14 euro di `IE00B5BMR087`, compra 7.634,50 euro di `IE00B1XNHC34` e 7.438,35 euro di `IE00BM8QRZ79`, con 48,29 euro di costi complessivi. La regola mensile con conferma attende il 2 novembre per ripristinare il 100% U44. Le due regole mensili differiscono a novembre: quella priva del filtro di conferma conserva il 50% in liquidità. Il massimo drawdown del mensile senza filtro cade dal 1º al 20 luglio; quelli degli altri tre conti dal 28 agosto al 6 novembre. [Misure e date](SINTESI.csv) · [Operazioni](ORDINI.csv)

Nel corrispondente simulatore aggregato, i rendimenti cumulati sono −0,92% U75, +0,80% mensile, +0,94% conferma mensile e −0,78% rientro settimanale. Per i due metodi mensili il passaggio agli ordini per ISIN conferma il segno dei due miglioramenti in questa finestra. I quattro conti ereditano il proprio capitale storico al 1º luglio, fra 56.165 e 56.898 euro. Il rendimento è misurato dal capitale di apertura di ciascuno; il ticket fisso ha quindi un'incidenza percentuale leggermente diversa. I costi in tabella includono anche rotazioni e stop della strategia sottostante. [Patrimonio, liquidità e quote di riserva](NAV.csv.gz)

## Ordini, prezzi e verifica

La fonte U59 registra cambi di portafoglio, ISIN, controvalori e prezzi di stop. Alle aperture usiamo i prezzi rettificati in euro dell'archivio OLC108, escludendo barre in quarantena e quotazioni prive dei requisiti U75. L'ETF ampio è `IE00B5BMR087`. I segnali sono quelli già fissati in U87, con esecuzione ordinaria e costo di 15 pb per lato più 1 euro per singolo ordine. Per una rotazione o una variazione della riserva si determina il controvalore finale di ogni ISIN, si compensa l'eventuale posizione già presente, e si addebita il costo sul controvalore netto effettivo. Gli stop ereditano il prezzo di esecuzione simulato di U59 e si applicano alle quantità di quel conto nella gamba U44. Il NAV giornaliero è misurato all'apertura prima degli ordini della seduta. [Regole di base](../u87/riserva.py) · [Regole con conferma](../u87/conferma_locale.py) · [Motore U75](../u75/audit_etf.py)

La replica di U75 coincide con le 98 valorizzazioni e con tutti i 38 ordini, inclusi i due stop, su 11 ISIN. Il massimo scarto sul NAV è inferiore a 0,000001 euro. Per ricostruire il portafoglio U44 ricevuto al 1º luglio bastano le coppie già note a giugno e per luglio, la vendita della posizione uscente all'apertura, il saldo iniziale pubblicato e il fatto che il conto era pienamente investito. La ricostruzione coincide con l'inventario iniziale di U75. Per ogni regola si verifica l'apertura successiva usando i titoli effettivamente detenuti dopo gli stop e il saldo in contanti. [Replica numerica](REPLICA_U75.csv) · [Posizioni per ISIN](POSIZIONI.csv.gz)

Prima di luglio, U60 pubblica i NAV storici U44. Il nastro U59 verificato in U75 contiene ordini e stop dal luglio 2026. La cache integrale U84 è relativa al portafoglio U83/U76, che seleziona e pesa gli ETF diversamente. Questi dati non dimostrano l'eseguibilità delle differenze di CAGR o drawdown dell'intero periodo. Il replay usa quantità frazionarie e prezzi storici rettificati, senza imposte personali, spread o slippage aggiuntivi rispetto ai 15 pb modellati. La disponibilità puntuale sul broker e il prezzo di un'esecuzione reale restano da accertare.

Per riprodurre le tabelle dalla radice di Perseo, con Python, NumPy e pandas, passare il percorso dell'archivio quotazioni originale. Il codice controlla il suo SHA-256 prima del replay.

```bash
python research/perseo_20261124/u87_esecuzione/replay_tr.py /percorso/OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip
```
