# Perseo U87 · Confronto sui singoli ETF dal 2020 al 2026

**Su Trade Republic la revisione mensile dimezza la quota U44 durante le fasi di debolezza relativa e recupera 4,34 punti di massimo drawdown con 0,30 punti di CAGR in più.** In Europa recupera 7,50 punti di drawdown e cede 1,27 punti di CAGR. Negli Stati Uniti cede 12,61 punti di CAGR e peggiora anche il drawdown. Manteniamo U75 come riferimento comune. La riserva mensile TR resta candidata a una verifica prospettica.

## Stesso periodo, titoli e costi per ogni confronto

CAGR netto dei costi simulati e massimo drawdown alle aperture locali, dal 2 gennaio 2020 al 13 novembre 2026. Si parte da 10.000 unità per conto, con commissione di 15 pb per lato più una unità per ordine netto sul singolo strumento, senza remunerazione della cassa e prima delle imposte. Le quantità sono frazionarie. Gli stop del genitore conservano i prezzi simulati dal relativo motore. Un nuovo trasferimento attende se manca un'apertura osservata per una gamba da eseguire.

| Metodo | USA · CAGR / MaxDD | Europa · CAGR / MaxDD | TR · CAGR / MaxDD |
|---|---:|---:|---:|
| U44 | 44,95% / −22,35% | 25,34% / −25,64% | 24,85% / −26,95% |
| U75 | 44,95% / −22,35% | 25,32% / −25,64% | 28,63% / −21,55% |
| Riserva mensile | 32,34% / −22,61% | 24,05% / −18,14% | 28,93% / −17,22% |
| Riserva settimanale | 33,22% / −21,71% | 22,98% / −20,43% | 23,05% / −24,87% |
| Mensile con filtro Top10 | 44,95% / −22,35% | 23,21% / −25,66% | 29,38% / −20,66% |
| Stesse uscite con filtro, primo rientro settimanale | 44,95% / −22,35% | 24,22% / −25,65% | 28,45% / −21,15% |
| Adozione in base ai 36 mesi precedenti | 44,95% / −22,35% | 25,26% / −21,40% | 28,93% / −21,55% |

Il mensile e il settimanale usano lo stesso segnale. All'apertura di controllo trasferiscono metà della quota U44 residua quando U44 perde a 20 sedute ed è più debole della riserva su 5 e 20 sedute. La riserva va nell'ETF ampio se la sua tendenza locale a 20 sedute è positiva, altrimenti in liquidità. Il rientro richiede un recupero positivo a 5 sedute superiore alla riserva. Tutti gli input di questa decisione terminano entro l'apertura precedente. Il filtro Top10 permette la nuova difesa solo quando entrambe le esposizioni U44 mancano dalla graduatoria locale. [Regole e conti aggregati](../u87/README.md) · [Sintesi e sottoperiodi per singolo ETF](SINTESI_STORIA.csv)

![Drawdown di U75 e delle revisioni mensile e settimanale nei tre panieri](DRAWDOWN_STORIA.png)

## Quanto vale anticipare il rientro?

Abbiamo congelato le date di uscita del mensile con filtro Top10. Il ramo settimanale può riacquistare una sola volta durante lo stesso episodio e deve attendere che l'episodio originario termini prima di poter alleggerire di nuovo. La variante U87 precedente permetteva di riaprire la protezione alla rotazione successiva e su TR generava due difese in più. [Protocollo del confronto ad uscite identiche](../u87_rientro/PROTOCOLLO.md)

| Paniere | Rientri anticipati | Episodi in cui ha aiutato | Δ CAGR rispetto all'attesa | Variazione del MaxDD, positiva se migliora |
|---|---:|---:|---:|---:|
| USA | 0 | — | 0,00 punti | 0,00 punti |
| Europa | 3 | 3 | +1,01 punti | +0,01 punti |
| TR | 7 | 2 | −0,93 punti | −0,49 punti |

In Europa gli episodi risalgono ad agosto 2020, novembre 2020 e ottobre 2021. Anche dopo i tre rientri favorevoli il CAGR rimane sotto U75. Su TR il riacquisto del 12 agosto 2024 vale +8,48% relativo fra quell'apertura e la fine dell'episodio. Quelli del 10 febbraio 2025 e del 12 ottobre 2026 valgono −4,11% e −1,77%. Questi numeri confrontano due capitali normalizzati alla stessa apertura di rientro, fino all'apertura conclusiva prima degli ordini di quella seduta. Entrambi i conti includono le commissioni effettivamente simulate. [Episodi](../u87_rientro/EPISODI.csv) · [NAV per ricalcolare i differenziali nativi](NAV_STORIA.csv.gz)

Sul TR l'intervallo marginale al 95% della differenza di CAGR **mensile meno U75** è da −5,08 a +5,29 punti sugli 82 mesi interi. Per il **settimanale meno U75** è da −10,98 a −1,21 punti. Gli intervalli usano 5.000 ricampionamenti appaiati a blocchi di sei mesi. Le differenze di periodo fino al 13 novembre comprendono anche il mese incompleto finale. Nel simulatore aggregato, ritardare il nuovo segnale di una seduta porta il vantaggio di CAGR TR del mensile da +0,21 a −1,04 punti, mantenendo un drawdown meno profondo. Gli stress a 30 pb e a una seduta sono aggregati. Il replay per singolo ETF è a 15 pb. [Intervalli sui singoli ETF](INTERVALLI_STORIA.csv) · [Stress aggregati](../u87/SINTESI.csv)

## Una regola comune che decide se attivare la riserva

Prima di ogni uscita mensile abbiamo confrontato due conti ombra dello stesso mercato sui soli tre anni già trascorsi. Il conto attiva la difesa se il mensile ha prodotto sia più rendimento netto sia un drawdown meno profondo. La scelta vale per l'intero episodio. Dal 2023 questa regola ha accettato 0 delle 7 uscite USA, 3 delle 5 europee e 1 delle 6 TR. [Protocollo](../u87_adozione/PROTOCOLLO.md) · [Decisioni e dati disponibili alla data](../u87_adozione/USCITE.csv)

| Dal primo giorno di borsa del 2023 | U75 · CAGR / MaxDD | Adozione · CAGR / MaxDD | Δ CAGR / punti di MaxDD recuperati |
|---|---:|---:|---:|
| USA | 53,04% / −20,76% | 53,04% / −20,76% | 0,00 / 0,00 |
| Europa | 38,26% / −25,64% | 38,14% / −18,50% | −0,12 / +7,14 |
| TR | 56,12% / −19,06% | 56,78% / −19,06% | +0,66 / 0,00 |

Il criterio prefissato richiedeva due punti di drawdown recuperati in ciascun conto e nessuna perdita di CAGR. Il risultato lascia aperta una pista per l'Europa. Le tre attivazioni e la conoscenza delle differenze storiche tra i panieri al momento in cui abbiamo proposto il filtro limitano l'inferenza fuori campione. [Conti aggregati e stress](../u87_adozione/SINTESI.csv) · [Conti sui singoli strumenti](SINTESI_STORIA.csv)

## Come sono stati verificati i conti

La ricostruzione copre 1.727 aperture USA, 1.761 europee e 1.751 TR. Le differenze dipendono dai calendari locali. Il controllo U44 riproduce 702 ordini USA, 534 europei e 646 TR. Il massimo errore assoluto sul patrimonio rispetto ai nastri nativi continui è inferiore a 0,000001 unità. Una seconda implementazione parte da 10.000 in cassa e rilegge solo quantità ricavate da prezzo e controvalore, commissioni e aperture. Riproduce 41.912 saldi giornalieri e verifica 15.891 ordini degli otto scenari, con errore inferiore a 0,000001. Sono scenari sovrapposti, perciò il numero di ordini non rappresenta osservazioni indipendenti. [Confronto con il genitore](AUDIT_STORIA.csv) · [Verifica per cassa e quantità](VERIFICA_CONTI.csv) · [Ordini](ORDINI_STORIA.csv.gz)

Nessun ordine registrato usa l'apertura riportata da una seduta precedente. Su TR il trasferimento mensile ha dovuto attendere in cinque sedute, il settimanale in 26. Per valorizzare una posizione già detenuta il nastro può riportare l'ultima quotazione disponibile. Il modello considera eseguibile l'ordine all'apertura osservata della prima seduta comune ai titoli interessati. Orario effettivo, spread, riempimenti parziali, imposte e disponibilità storica del singolo ETF sul broker restano limiti della simulazione. I prezzi del minimo intragiornaliero non entrano nella misura del MaxDD alle aperture.

Per luglio 2026 il conto riporta quantità e liquidità dalla seduta precedente. La versione storica pubblicata di U44 USA collegava le performance di due simulazioni normalizzate in modo distinto il 1º luglio. Abbiamo replicato separatamente il secondo ramo originale e controllato l'andamento del conto con inventario continuo. Sul portafoglio U44 USA la massima differenza relativa fra le due serie è **0,0041%**. In Europa il raccordo coincide entro l'errore numerico. Questi scarti riguardano il solo controllo U44. La compensazione degli ordini e i costi per titolo spiegano ulteriori differenze tra conti aggregati U75 e replay. [Raccordo USA](RACCORDO_USA.csv) · [Raccordo Europa](RACCORDO_EU.csv)

## Riproduzione

Dalla radice del repository, con Python, NumPy e pandas, i quattro comandi seguenti usano i nastri inclusi. Matplotlib serve per rigenerare il grafico con `grafico_storia.py`.

```bash
python -B research/perseo_20261124/u87_rientro/rientro.py
python -B research/perseo_20261124/u87_adozione/adozione.py
python -B research/perseo_20261124/u87_esecuzione/storia.py
python -B research/perseo_20261124/u87_esecuzione/verifica_storia.py
```

Per ricostruire anche i nastri iniziali, usare il workspace U47 predisposto con le directory sorgenti U45/U46/U47 e i pacchetti originali in `inputs/`. Da quella directory avviare `estrai_storia.py` e poi `estendi_usa_eu.py` per percorso assoluto. Il secondo script utilizza il codice e le graduatorie U55/U56 presenti nel repository. L'opzione `storia.py --archivio-coda /percorso/OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip` rigenera anche la parte finale del nastro TR e verifica l'impronta dell'archivio. I tre esperimenti utilizzano lo stesso storico già esaminato in Perseo.
