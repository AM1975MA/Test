# EQ10 · Quale strategia tenere per Trade Republic?

23 dicembre 2026 · [Piano registrato](https://github.com/AM1975MA/Test/blob/1f788c511457bae592b0fa521934398969827a7e/research/perseo_20261124/equity/eq10/PIANO.md) · [Rapporto interattivo](Perseo_EQ10.html) · [Sintesi](sintesi.csv) · [Confronti](confronti.csv) · [Verifiche](quadratura.csv)

**X senza modulazione è la prima candidata di ricerca. UNICA resta il riferimento.** Nessuna alternativa supera i criteri economici su entrambi i conti. La modulazione E aggiunge poco a UNICA e nulla a X sul catalogo nello scenario base. Non applicarla alle due strategie sulla base di EQ10.

## 1. Sette strategie a parità di esecuzione

Catalogo TR di 1.848 ETF e 90 sottoinsiemi sovrapposti, 2 gennaio 2024 – 2 novembre 2026. Partenza con 10.000 euro. Le mediane riguardano i soli sottoinsiemi. Le altre colonne riguardano il catalogo intero. DD è la massima perdita dal picco alle aperture, espressa in valore positivo. Sharpe e Sortino annualizzati su 34 rendimenti mensili, soglia zero e semideviazione su tutti i mesi. Costi di negoziazione cumulati, scivolamento degli stop già incluso nei prezzi.

### Conto L

|Strategia|CAGR|DD|Sharpe|Sortino|CAGR mediano|DD mediano|Ordini|Stop|Costi €|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|UNICA|64,52%|20,17%|1,848|5,646|43,11%|20,24%|231|28|2784|
|X|72,99%|19,26%|1,954|6,122|55,06%|21,01%|216|17|2600|
|UO|68,00%|20,17%|1,861|5,940|44,48%|20,20%|243|28|2972|
|D3|32,35%|19,73%|1,230|3,427|21,82%|23,93%|125|0|899|
|EQ08-A|29,38%|16,83%|1,142|3,180|21,63%|16,66%|125|0|766|
|EQ09-B|40,23%|21,07%|1,344|3,692|28,51%|24,57%|125|0|1083|
|EQ09-E|40,27%|18,77%|1,346|3,708|28,71%|23,18%|125|0|1069|
|UNICA+E|65,17%|20,17%|1,865|5,690|43,34%|20,18%|233|28|2781|
|X+E|72,99%|19,26%|1,954|6,122|55,08%|21,05%|216|17|2600|

### Conto P

|Strategia|CAGR|DD|Sharpe|Sortino|CAGR mediano|DD mediano|Ordini|Stop|Costi €|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|UNICA|49,71%|17,28%|1,573|4,860|33,17%|18,80%|230|28|1970|
|X|57,63%|17,13%|1,738|5,561|43,13%|18,61%|218|17|1804|
|UO|51,49%|17,28%|1,576|5,039|33,93%|18,80%|242|28|2054|
|D3|32,72%|13,66%|1,293|4,756|21,16%|21,03%|125|0|747|
|EQ08-A|30,47%|12,62%|1,225|4,763|20,61%|14,90%|124|0|630|
|EQ09-B|39,38%|14,28%|1,384|4,831|27,06%|21,61%|125|0|872|
|EQ09-E|38,99%|13,75%|1,376|4,843|26,49%|21,51%|125|0|855|
|UNICA+E|50,24%|17,28%|1,589|4,896|33,84%|19,05%|230|28|1965|
|X+E|57,63%|17,13%|1,738|5,561|42,90%|18,66%|218|17|1804|

Sul conto prudente P, X chiude a 36.314 euro contro 31.377 di UNICA con 218 ordini e 17 stop contro 230 e 28. Migliora il CAGR in 83/90 panieri e il DD in 50/90. La mediana degli scarti individuali di CAGR vale +10,82 punti. Sul conto L le vittorie sono 85/90 e 40/90. EQ08-A è l’alternativa difensiva più chiara su P, con calo migliore di UNICA in 83/90 e CAGR migliore in 3/90. EQ09-B ed E battono UNICA per CAGR in 13/90 ciascuna.

Le EQ iniziano liquide fino al primo piano mensile e non hanno stop. UNICA, UO e X possono riprendere la selezione già attiva e dispongono delle proprie difese. La differenza fra famiglie non identifica il contributo di un singolo componente. I confronti delle due integrazioni E con i rispettivi genitori isolano la modifica alla regola, incluse le conseguenze sul percorso.

## 2. Perché E non migliora X?

In ogni episodio di difesa si calcola λ alla prima attivazione, usando la volatilità fino alla vigilia del segnale. La quota dopo la protezione aggregata è 1−λ(1−f), prima dei vincoli sui singoli strumenti. λ è il minimo fra uno e metà del quadrato del rapporto delle volatilità a 21 e 126 sedute. Tetto, shock e attesa restano attivi. Stop individuali, blocchi, rientri e segnalazioni settimanali seguono le regole originali.

- **X+E.** I due episodi del catalogo base cominciano il 4 e il 22 aprile 2025. λ è uno in entrambi. Tutte le nove sedute di difesa restano invariate. I risultati identici hanno origine meccanica. Nei panieri P l’integrazione batte X per CAGR in 43/90. Con una seduta di ritardo sul catalogo costa 1,12 punti rispetto a X.
- **UNICA+E.** E modifica 12 sedute su 21 in tre dei cinque episodi del catalogo base. Le intensità iniziali sono 59,51% il 6 febbraio 2026, 40,04% il 18 febbraio e 18,61% il 13 maggio. Su P il vantaggio di CAGR è +0,53 punti, con 58 vittorie su 90. Diventa −0,91 punti con ritardo e −1,14 con ritardo e costi maggiorati. Su L passa da +0,65 a −1,42 punti nello stress congiunto. [Episodi](episodi.csv).

## 3. Concentrazione e robustezza

|Scarto di CAGR del catalogo contro UNICA, punti|L base|P base|P costi|P ritardo|P entrambi|
|---|---:|---:|---:|---:|---:|
|X|+8,47|+7,92|+8,43|+0,97|+1,36|
|UO|+3,48|+1,78|+1,50|+1,44|+1,17|
|UNICA+E|+0,65|+0,53|+0,64|−0,91|−1,14|
|X+E|+8,47|+7,92|+8,43|−0,15|+0,36|

X batte UNICA in 21/23 partenze annuali su P, incluse 12/14 finestre senza febbraio 2026. Su L vince 17/23. Sul percorso continuo P, a scelte ferme, omettere il solo rendimento di febbraio 2026 porta il saldo relativo finale a −6,99%, togliere i tre mesi più favorevoli a −15,00%. I tre mesi sono febbraio 2026, aprile 2025 e giugno 2024. Queste percentuali sono rapporti di capitale cumulati. Le partenze ricominciano da liquidità con storia dei segnali preservata e producono posizioni diverse. UO conserva +3,38% senza febbraio e scende a −0,75% senza i tre mesi migliori. [Omissioni](omissioni.csv) · [Partenze](finestre.csv).

La soglia di permanenza del vantaggio senza i mesi migliori è vincolante. Il [piano](PIANO.md) richiede anche +1 punto di CAGR sul catalogo, nessun arretramento nei tre stress, al massimo un punto di DD in più in ogni scenario e almeno 46 successi su 90, per L e P. Intervallo simultaneo del vantaggio annuo di X su P da −27,25 a +43,10 punti. Bootstrap di 12.000 calendari appaiati a blocchi circolari di 6 mesi, controllo a 3 e 12, massimo scarto standardizzato sui 18 confronti. Nessun aggiustamento per le precedenti ricerche sul periodo. L’intervallo nullo X+E contro X sul catalogo base dipende dall’identità dei percorsi osservati. [Bande](bande.csv).

## 4. Cronologia e operatività

- I piani datati ET201 sono congelati. Verificati 43 piani ET dal 2024 e la cronologia trimestrale DIN. I 92 possibili riesami O_7 usano le chiusure precedenti e rispettano il calendario di maturazione. Per le EQ sono state ricalcolate le 142 letture settimanali più 34 letture finali con i dati fino a ciascuna chiusura. Pesi e coppie coincidono con EQ08 corretta ed EQ09. I controlli sui prefissi riguardano l’esecuzione, non un riaddestramento da zero dei modelli a monte.
- Conti L e P con quote intere, liquidità infruttifera, distribuzioni lorde non reinvestite, nessuna imposta o vendita finale. Un euro per ordine, 15 pb per lato, 10 pb ulteriori sugli stop. Stress 30 pb, ritardo una seduta, oppure entrambi con 20 pb sugli stop. Margine temporaneo 5%. L ammette acquisti fino al 5% della mediana dei volumi delle 20 sedute precedenti, P all’1% con 50 pb extra per vendite oltre il 5%. Le vendite sono considerate possibili.
- Per evitare di convalidare l’apertura con il volume a fine giornata, il metodo principale usa l’apertura positiva e una chiusura precedente valida. Il minimo giornaliero serve per gli stop preimpostati. La replica diagnostica conserva i controlli giornalieri ET201. Sul catalogo base i risultati sono invariati. Nei 6.552 conti principali, su 1.190.060 eseguiti simulati, 2.948 coincidono con volume giornaliero zero e 7.681 eccedono il volume riportato, inclusi i primi. Sul catalogo P base nessuna di queste anomalie. Si tratta di proxy Xetra, senza conferma di quotazioni ed eseguiti TR. Il campione ha composizione retrospettiva e prezzi storici rettificati per i segnali. Non è una validazione indipendente.
- [Audit](audit.csv). 2.184 repliche esatte di conti ET201, 216 confronti su prefissi, 414 partenze annuali aggiuntive. Un secondo calcolo ricostruisce i 6.552 conti principali da quantità e variazioni dei prezzi, con errore massimo inferiore a un milionesimo di euro. Le prove di esecuzione richiedono dati contemporanei di negoziabilità, quantità, prezzo e orario TR. Mantenere X, UO e UNICA congelate per una verifica prospettica.

## Replica locale

Usare la radice lab con gli input privati di [ET201](../../et/et201/RIPRISTINO.md), [EQ08](../eq08/README.md) ed [EQ09](../eq09/README.md) e i relativi prerequisiti. L’archivio EQ10 conserva i risultati dettagliati e gli eseguiti simulati. I file NPZ seguono l’ordine paniere, modello e scenario del file conti.csv. sizes delimita le sequenze di ordini. Gli identificativi di paniere sono quelli di ET201, con zero per il catalogo.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p tmp10
sha256sum --quiet -c eq10/input.sha256
for step in segnali conti misure verifica rapporto
do
  python -B eq10/$step.py
done
```
