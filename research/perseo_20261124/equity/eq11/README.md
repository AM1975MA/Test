# EQ11 · Trade Republic dal 2020 al 2026

23 dicembre 2026 · [Piano registrato](https://github.com/AM1975MA/Test/blob/395852fb848368693084adb8001cc75fa22b8112/research/perseo_20261124/equity/eq11/PIANO.md) · [Risultati](sintesi.csv) · [Periodi](fasi.csv) · [Confronti](confronti.csv) · [Rapporto interattivo](Perseo_EQ11.html)

**X resta la candidata di ricerca. I quattro anni aggiunti ridimensionano il vantaggio su UNICA.** Nel conto prudente P, dal 2 gennaio 2020 al 2 gennaio 2024, X guadagna il 4,71% annuo contro il 4,04% di UNICA e vince in 44 dei 90 panieri. Nel periodo successivo il vantaggio è molto più frequente, con 83 vittorie. Nell'intero periodo le vittorie sono 85. L’attivazione progressiva dei componenti limita la comparabilità. Nessun cambio operativo.

## 1. Dati recuperati e limiti

Scaricato nuovamente l’archivio privato OLC108 di 477.167.670 byte. Identità [verificata](input.sha256) contro la serie di ET201. Il periodo dei segnali inizia il 1° febbraio 2019. Le 229 sedute del 2019 servono a inizializzare le misure. Il conto percorre 1.742 aperture dal 2 gennaio 2020 al 2 novembre 2026, 82 intervalli mensili e 48 mesi in più di EQ10. Nessun dato successivo alla valutazione finale alimenta il calcolo.

Il catalogo dei segnali ha 1.848 codici. 1.846 hanno serie nominali OLC108. OD7F.DE e OD7L.DE hanno dati di segnale del progetto e non entrano nei piani delle nove strategie. Verificate le serie nominali senza frazionamenti di tutti i 330 strumenti selezionati almeno una volta. Nel 2020 solo 1.072 codici hanno almeno una chiusura nel corso dell'anno, 891 ne hanno almeno 100. Il catalogo è retrospettivo e manca una ricostruzione delle uscite e della disponibilità TR alla data. [Copertura](copertura.csv).

## 2. Come cambia il confronto con l’orizzonte

Capitale iniziale di 10.000 euro. Le prime tre colonne numeriche sono CAGR del catalogo. Il drawdown (DD) è la perdita massima alle aperture, positiva, con un valore minore preferibile. Le mediane riguardano i soli 90 panieri sovrapposti, il resto il catalogo. Le ultime due righe sono controlli supplementari.

### Conto L

|Strategia|2020–23|Dal 2024¹|CAGR totale|DD|Sharpe|Sortino|CAGR mediano|DD mediano|Finale €|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|UNICA|5,86%|63,30%|26,71%|24,37%|1,028|2,401|16,72%|29,05%|50408|
|X|7,84%|69,72%|30,15%|24,37%|1,093|2,641|20,83%|29,54%|60537|
|UO|5,86%|66,77%|27,81%|24,37%|1,043|2,496|17,21%|28,99%|53500|
|D3|0,33%|28,59%|11,21%|28,49%|0,548|1,045|4,72%|36,58%|20666|
|EQ08-A|1,26%|25,38%|10,64%|34,84%|0,535|1,009|5,70%|35,49%|19954|
|EQ09-B|3,50%|35,93%|15,89%|38,74%|0,658|1,199|8,63%|38,87%|27389|
|EQ09-E|2,51%|36,15%|15,32%|30,89%|0,659|1,270|8,25%|37,37%|26480|
|UNICA+E|5,60%|64,16%|26,80%|24,37%|1,027|2,376|16,71%|28,99%|50660|
|X+E|7,68%|69,81%|30,07%|24,37%|1,089|2,614|21,19%|29,41%|60297|
|X23|8,83%|69,55%|30,79%|24,37%|1,111|2,708|20,99%|29,12%|62623|
|UO23|5,46%|66,97%|27,60%|24,37%|1,037|2,481|17,35%|28,84%|52876|

### Conto P

|Strategia|2020–23|Dal 2024¹|CAGR totale|DD|Sharpe|Sortino|CAGR mediano|DD mediano|Finale €|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|UNICA|4,04%|48,50%|20,58%|17,56%|0,961|2,376|13,22%|24,18%|35932|
|X|4,71%|56,60%|23,73%|18,04%|1,065|2,753|16,00%|23,07%|42846|
|UO|4,04%|50,14%|21,13%|17,56%|0,964|2,443|13,53%|24,18%|37064|
|D3|-1,54%|29,61%|10,34%|28,84%|0,594|1,209|5,91%|31,56%|19594|
|EQ08-A|1,02%|28,09%|11,47%|17,78%|0,678|1,623|6,67%|24,46%|21002|
|EQ09-B|0,70%|36,75%|14,33%|24,58%|0,722|1,530|9,31%|31,40%|24966|
|EQ09-E|-0,24%|36,14%|13,49%|26,06%|0,688|1,435|8,81%|31,59%|23739|
|UNICA+E|3,85%|49,18%|20,68%|18,57%|0,960|2,327|13,18%|24,96%|36139|
|X+E|4,64%|56,59%|23,68%|19,14%|1,059|2,701|16,01%|23,68%|42727|
|X23|4,98%|56,47%|23,87%|18,04%|1,072|2,781|16,07%|22,78%|43192|
|UO23|4,99%|49,81%|21,66%|17,56%|0,981|2,495|13,68%|24,60%|38195|

¹ Periodo dal 2 gennaio 2024 al 2 novembre 2026 mantenendo patrimonio, posizioni, distribuzioni e blocchi maturati dal 2020. In EQ10 il conto parte da cassa con 10.000 euro il 2 gennaio 2024. Replicata questa partenza per le nove strategie sui due conti e quattro scenari, con identità a tolleranza numerica dei 72 percorsi mensili e dei relativi ordini. Non si può concatenare il CAGR di due ripartenze indipendenti.

### Rendimenti effettivi nei singoli anni, conto P

|Periodo|UNICA|X|UO|
|---|---:|---:|---:|
|2020|13,09%|13,09%|13,09%|
|2021|1,20%|1,20%|1,20%|
|2022|−8,74%|−6,88%|−8,74%|
|2023|12,19%|12,79%|12,19%|
|2024|24,02%|26,63%|24,02%|
|2025|45,31%|48,23%|43,98%|
|2026 fino al 2 novembre|70,17%|89,88%|77,15%|

Intervalli fra le prime aperture degli anni. L'ultima riga è un rendimento parziale senza annualizzazione. Nei primi quattro anni X porta 10.000 euro a circa 12.021 euro e UNICA a 11.717. Nei 34 mesi successivi X moltiplica quel capitale per 3,56. Il 23,73% annuo complessivo dipende fortemente dalla parte più recente.

## 3. Che cosa era disponibile a ogni data?

- **2020–21.** UNICA, UO e X seguono lo stesso percorso iniziale. I segnali di ET201 sono quelli datati del progetto. I componenti predittivi di X e UO non hanno ancora una storia di stima utilizzabile.
- **2022–23.** X usa i propri meccanismi di protezione e la ripartizione neutra DIN, mentre UO coincide con UNICA. Il confronto in questi anni misura soprattutto le difese e la diversa ripartizione. Il modello X completo manca nella prima parte del test.
- **Dal 2024.** Pesi DIN e allarmi O_7 originali. Nel controllo X23 e UO23 si anticipa l’attivazione a gennaio 2023, con sviluppo sui panieri di addestramento separati. La stima trimestrale DIN usa solo esiti conclusi entro il limite di stima. O_7 viene stimato mensilmente con esiti a cinque sedute già disponibili prima della prima apertura del mese. Ricostruiti integralmente i pesi e gli avvisi del periodo comune. Su P X23 arriva al 23,87%, appena 0,15 punti sopra X a valori non arrotondati. Non costituisce una conferma indipendente. [Calendario DIN](din.csv) · [Calendario O_7](o7.csv).
- Le quattro strategie EQ usano la prima coppia valida del mese dalla seconda apertura in poi. Ricostruite 345 letture settimanali più 82 finali, usando al massimo la chiusura precedente. EQ09-E e le due integrazioni E usano il rapporto di volatilità a 21 e 126 sedute di IE00B5BMR087. E sulle difese resta fissa per episodio. Tetto e shock di X sono applicati fin dall’avvio. [Piani](piani.csv).
- È un walk forward condizionato ai piani e alle serie storiche disponibili. Non si retrodatano i pesi del 2024. Selezioni iniziali e catalogo dipendono dagli archivi precedenti. I dati rettificati e il riuso dei periodi per sviluppare le regole impediscono di qualificare gli 82 mesi come prova fuori campione indipendente.

## 4. Robustezza e decisione

|Conto P|CAGR X|CAGR UNICA|Vittorie di X|
|---|---:|---:|---:|
|Base|23,73%|20,58%|85/90|
|30 pb|20,80%|17,47%|86/90|
|Ritardo di una seduta|20,52%|19,56%|81/90|
|Entrambi|17,55%|16,47%|81/90|

Sul catalogo P X guadagna 3,15 punti di CAGR rispetto a UNICA e peggiora il DD di 0,48 punti. Nei 90 panieri lo scarto mediano appaiato di CAGR è +3,84 punti e il calo migliora in 51. Il saldo cumulato relativo di X sul catalogo diventa −4,16% senza febbraio 2026 e −12,54% senza i tre mesi più favorevoli (febbraio 2026, aprile 2025, giugno 2024). Omissioni a posizioni e decisioni fisse, senza ricalcolo degli ordini. [Dettaglio](omissioni.csv).

L’intervallo simultaneo al 95% dello scarto di CAGR su P va da −7,95 a +14,24 punti. Bootstrap appaiato a blocchi circolari di sei mesi, 12.000 calendari, massimo scarto standardizzato su 18 confronti. Anche a tre e dodici mesi gli intervalli includono zero. Le soglie registrate richiedono anche un vantaggio residuo con l’omissione dei mesi favorevoli. Nessuna alternativa supera l’insieme dei criteri sui due conti. Mantenere UNICA e controllare prospetticamente X senza E. [Intervalli](bande.csv).

## 5. Esecuzione e aperture anomale

Quote intere, liquidità infruttifera, distribuzioni lorde separate, senza cambio, imposte o liquidazione finale. Un euro per eseguito più 15 pb per lato, margine temporaneo 5%. Gli stop costano altri 10 pb, 20 nello stress congiunto. Acquisti fino al 5% su L e all’1% su P del volume mediano precedente a 20 sedute. Su P si aggiungono 50 pb per vendite oltre il 5%. Le vendite sono considerate possibili. Sharpe e Sortino sono annualizzati da 82 mesi con soglia zero.

L’apertura nominale è un'approssimazione Xetra. Il volume finale non filtra gli ordini all’apertura. Su P, X nel catalogo base ha cinque ordini che superano il volume riportato, quattro con volume nullo il 4 dicembre 2023. In un [controllo successivo](https://github.com/AM1975MA/Test/blob/9d8ad5b80c6c7d436ba4d8d12a2bc36ea3fe58d8/research/perseo_20261124/equity/eq11/PIANO_EXTRA.md) si sospendono le sedute in cui meno del 10% delle serie attive evidenzia un’apertura diversa dall’ultima chiusura. Si individuano il 4, 5 e 6 dicembre 2023. Il CAGR di X passa al 24,05%, UNICA al 21,01%, con 85 vittorie su 90. Per X resta un ordine sopra il volume riportato il 2 settembre 2020. La diagnosi non certifica l’eseguibilità su TR. [Sensibilità](sensibilita.csv).

## Replica

[Verifiche](audit.csv) · [Secondo calcolo dei saldi](quadratura.csv) · [Impronte del materiale privato](privato.sha256). 8.008 conti con 3.540.338 ordini, incluse due varianti esplorative. 352 troncamenti del motore e 72 ripartenze di controllo. La diagnosi separata conta 1.638 conti. Usare l’ambiente di [EQ10](../eq10/README.md), gli input ET201, le serie corrette di Perseo e OLC108 in archive. Il pacchetto privato EQ11 contiene ingressi nominali selezionati, pesi, avvisi, saldi mensili ed eseguiti. Gli indici del file NPZ L o P seguono la sequenza dei conti nel CSV del relativo conto, sizes delimita gli ordini.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c eq11/input.sha256
for step in serie segnali maturazione conti misure verifica aperture rapporto
do
  python -B eq11/$step.py
done
```
