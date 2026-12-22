# EQ09 · Intensità della protezione sulle coppie di Perseo

22 dicembre 2026 · [Piano antecedente alle simulazioni](https://github.com/AM1975MA/Test/blob/38811275e5dc8c764902fac6dc3b78cf0e0e3579/research/perseo_20261124/equity/eq09/PIANO.md) · [Rapporto interattivo](Perseo_EQ09.html) · [160 risultati](sintesi.csv) · [Differenze appaiate](confronti.csv) · [Controlli](audit.csv)

**Conservare EQ08-B piena sulle azioni. Per TR portare E e B al confronto successivo.** Fra le regole ammesse prevalgono D in Europa e B negli ETF USA. E è l’unica ammessa in tutti e tre gli universi ETF. La scelta cambia con l’universo e il ritardo. UNICA resta il riferimento operativo. Nessuna promozione o esecuzione reale.

## 1. Le azioni richiedono un taglio minore?

Nessuna delle sei regole supera i criteri, sia con quote uguali (AZ) sia con la ripartizione EQ08-B (AZB). In AZB il 75% del taglio (C) alza il CAGR mediano di 0,12 punti, ma vince solo in 9/20 confronti e aumenta il calo mediano dal 37,64% al 39,95%. Con EQ08-B intatta il catalogo chiude a 47.631 USD da 10.000, con CAGR 73,47% e perdita massima 29,90%. Nel 2026 parziale perde il 13,21%. I rendimenti elevati sono sensibili alla composizione del catalogo.

## 2. Cosa si recupera su Trade Republic?

E modula il taglio con la volatilità. Sul catalogo interviene in 16 mesi su 34, investe in media l’84,72% e chiude a 28.978 EUR. Lo Sharpe sale da 1,38 a 1,44 e il Sortino scende da 4,49 a 3,98. Rispetto a D3 il CAGR sul catalogo guadagna 8,13 punti, il drawdown passa dal 16,88% al 20,31%. Senza protezione il CAGR raggiunge il 53,79% e il calo il 32,12%.

Nei 90 sottoinsiemi E porta la mediana dei CAGR dal 23,90% al 30,34% e la mediana dei cali dal 24,90% al 24,20%. **I due gruppi possono avere panieri diversi al centro della distribuzione.** Sottraendo prima le perdite dello stesso paniere, la perdita di E è inferiore in 32 casi, identica in 4 e maggiore in 54. Lo scarto mediano del calo è +0,64 punti. Il vantaggio di rendimento è più diffuso di quello di rischio.

|E, differenze mediane appaiate di CAGR in punti|vs D3|Vittorie|vs B al 50%|Vittorie|
|---|---:|---:|---:|---:|
|Base|+6,77|90/90|+0,26|56/90|
|30 pb|+6,22|90/90|+0,34|60/90|
|Una seduta dopo|+5,41|89/90|−0,64|18/90|
|Entrambi|+4,86|89/90|−0,55|21/90|

Il vantaggio di E su B si inverte con il ritardo. Serve un confronto su date nuove, con prezzi eseguibili TR, includendo il controllo difensivo EQ08-A, D3 e UNICA. I conti EQ09 isolano l’esposizione delle due posizioni e omettono gli altri interventi di UNICA.

## 3. Quanto è stabile il risultato?

Su ciascun catalogo ETF il candidato locale batte D3 anche omettendo a turno ciascuno dei 34 rendimenti mensili, a scelte invariate. Gli intervalli simultanei al 95% dello scarto di CAGR in punti sono [−5,27, +28,61] per TR E, [−0,52, +10,41] per EU D e [+1,42, +21,87] per USA B. Solo l’ultimo esclude zero. Bootstrap appaiato di 10.000 campioni, blocchi circolari di tre mesi, seme 20261222. La correzione Bonferroni copre sei confronti per ramo. Restano fuori la scelta tra universi e i test precedenti sugli stessi mesi.

## 4. Risultati di base

MAX indica D3 con protezione piena, oppure EQ08-B originale per AZB. ZERO conserva la stessa ripartizione senza taglio. A, B e C applicano il 25%, 50% e 75% del taglio D3. D interviene dagli estremi storici, E segue la volatilità e F l’efficacia passata. L’intensità moltiplica il taglio D3 di 0,75 × H. H è il picco di rischio con allarme fra due piani. Senza allarme si resta investiti.

Per passare servono CAGR mediano superiore a MAX, vittorie nella maggioranza stretta dei panieri, perdita massima mediana entro un punto aggiuntivo e scarti appaiati mediani positivi sul CAGR anche nei tre stress. Tra chi passa conta il CAGR mediano di base. DD indica la perdita massima dagli apici alle aperture, espressa in valore assoluto. Le vittorie confrontano ciascun sottoinsieme con MAX. Sharpe e Sortino sono annualizzati sul catalogo intero a tasso e soglia zero.

### AZ

|Regola|CAGR med.|DD med.|Vince CAGR|Vince DD|CAGR intero|DD intero|Sharpe|Sortino|Criteri|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
|MAX|32,20%|37,88%|—|—|63,17%|31,57%|1,27|3,65|—|
|ZERO|29,20%|55,23%|8/20|0/20|57,19%|54,71%|1,07|2,11|—|
|A|31,64%|49,41%|8/20|0/20|59,39%|48,23%|1,12|2,38|no|
|B|32,15%|44,85%|8/20|0/20|61,12%|41,10%|1,18|2,71|no|
|C|32,33%|39,94%|8/20|1/20|62,38%|33,85%|1,23|3,13|no|
|D|24,40%|52,69%|1/20|0/20|50,66%|45,53%|1,01|2,09|no|
|E|29,96%|42,41%|5/20|1/20|59,16%|35,86%|1,17|2,81|no|
|F|31,33%|46,07%|7/20|0/20|60,01%|42,29%|1,16|2,61|no|

### AZB

|Regola|CAGR med.|DD med.|Vince CAGR|Vince DD|CAGR intero|DD intero|Sharpe|Sortino|Criteri|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
|MAX|51,42%|37,64%|—|—|73,47%|29,90%|1,34|4,31|—|
|ZERO|49,22%|54,26%|8/20|0/20|65,98%|53,28%|1,12|2,36|—|
|A|50,73%|48,91%|9/20|0/20|68,56%|46,73%|1,18|2,67|no|
|B|51,32%|43,63%|9/20|1/20|70,67%|39,59%|1,24|3,08|no|
|C|51,54%|39,95%|9/20|1/20|72,31%|33,38%|1,29|3,62|no|
|D|41,34%|50,89%|0/20|0/20|58,48%|44,62%|1,08|2,37|no|
|E|46,76%|41,46%|5/20|2/20|68,72%|34,12%|1,24|3,26|no|
|F|50,10%|45,34%|7/20|1/20|67,63%|43,81%|1,19|2,80|no|

### TR

|Regola|CAGR med.|DD med.|Vince CAGR|Vince DD|CAGR intero|DD intero|Sharpe|Sortino|Criteri|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
|MAX|23,90%|24,90%|—|—|37,43%|16,88%|1,38|4,49|—|
|ZERO|37,43%|30,02%|90/90|12/90|53,79%|32,12%|1,46|3,79|—|
|A|33,87%|27,00%|90/90|16/90|49,74%|27,44%|1,46|3,94|no|
|B|30,10%|25,75%|90/90|22/90|45,65%|22,62%|1,45|4,12|sì|
|C|27,23%|25,25%|90/90|23/90|41,55%|17,65%|1,42|4,31|sì|
|D|29,82%|24,70%|84/90|42/90|47,31%|22,62%|1,49|4,03|sì|
|E|30,34%|24,20%|90/90|32/90|45,57%|20,31%|1,44|3,98|sì|
|F|32,83%|26,34%|90/90|18/90|49,05%|26,20%|1,44|3,90|no|

### EU

|Regola|CAGR med.|DD med.|Vince CAGR|Vince DD|CAGR intero|DD intero|Sharpe|Sortino|Criteri|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
|MAX|14,88%|13,10%|—|—|18,70%|11,25%|1,77|4,33|—|
|ZERO|21,40%|20,56%|90/90|0/90|25,69%|18,50%|1,81|4,07|—|
|A|19,87%|18,75%|90/90|1/90|23,97%|16,68%|1,83|4,16|no|
|B|18,41%|16,93%|90/90|3/90|22,22%|14,87%|1,84|4,25|no|
|C|16,64%|15,12%|90/90|8/90|20,47%|13,06%|1,83|4,32|no|
|D|18,81%|13,10%|90/90|71/90|22,22%|11,25%|1,82|4,69|sì|
|E|16,58%|13,76%|83/90|17/90|19,97%|11,76%|1,76|3,94|sì|
|F|18,88%|16,93%|90/90|1/90|22,58%|14,87%|1,82|4,19|no|

### USA

|Regola|CAGR med.|DD med.|Vince CAGR|Vince DD|CAGR intero|DD intero|Sharpe|Sortino|Criteri|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
|MAX|25,03%|21,42%|—|—|36,41%|20,32%|1,49|3,41|—|
|ZERO|37,20%|24,20%|90/90|23/90|55,66%|22,63%|1,68|4,61|—|
|A|34,44%|22,68%|90/90|30/90|50,80%|20,93%|1,65|4,34|no|
|B|31,42%|22,37%|90/90|36/90|45,96%|20,32%|1,62|4,05|sì|
|C|28,09%|21,84%|90/90|40/90|41,16%|20,32%|1,56|3,74|sì|
|D|28,80%|22,14%|69/90|9/90|47,15%|20,32%|1,56|4,34|sì|
|E|27,24%|21,50%|86/90|40/90|40,37%|20,32%|1,57|3,65|sì|
|F|32,12%|22,54%|90/90|34/90|48,02%|20,52%|1,63|4,15|no|

## 5. Che cosa è stato verificato in walk forward?

- Dal 2 gennaio 2024 al 2 novembre 2026. 142 letture settimanali, chiusura prima del piano e 34 decisioni mensili. AZ e AZB condividono 1.000 azioni e 20 sottoinsiemi da 800. TR, EU e USA usano rispettivamente 1.848, 159 e 76 ETF, con 90 sottoinsiemi sovrapposti per area oltre ai cataloghi interi.
- Azioni. Riesecuzione della graduatoria a finestra crescente con 40–73 esiti U94 maturati e selezione F7. Quattro troncamenti confermano graduatorie e coppie. ETF. Coppie ORIG e F7 datate di ET201 mantenute fisse, senza riaddestramento a monte. Ricostruzione delle letture con le chiusure osservate di EQ08 corretta. Benchmark di E rispettivamente SPY sulle azioni, IE00B5BMR087 per TR, EXSA.DE per EU e SPY per USA.
- D usa la storia dei piani precedenti, E le chiusure disponibili alla vigilia e F i soli mesi di allarme chiusi entro la vigilia sui due conti base MAX e ZERO dello stesso paniere. I pesi di piano sono comuni agli stress. Il secondo calcolo cronologico coincide su 85.680 verifiche. I 2.436 conti di controllo già presenti in EQ08 coincidono per saldi e ordini. AZB senza taglio è un nuovo controllo.
- 10.080 conti, 1.175.808 ordini simulati. Capitale 10.000 USD per azioni ed ETF USA, EUR per TR ed EU. Quote frazionarie, liquidità infruttifera, senza stop, imposte, conversioni o vendita finale. Unità fissa per ordine oltre a 15 o 30 pb per lato. Seconda apertura mensile o prima proposta se successiva. Sugli ETF in assenza di apertura osservata si rinvia l’intero piano. Su TR 1.136 rinvii complessivi, al massimo una seduta in più.
- Il walk forward è condizionato ai dati conservati. La selezione IWV del 18 dicembre 2026 è successiva al periodo. Anche i cataloghi ETF sono retrospettivi. Sopravvivenza, prezzi rettificati e riuso dello storico impediscono una conferma indipendente. I 90 panieri condividono strumenti e date.

## Replica

Estrarre gli archivi privati EQ02–EQ09 nella stessa radice, con i prerequisiti di [EQ08](../eq08/README.md). Il file HTML è autonomo. Le serie e le quantità simulate restano in privato. Verificare le impronte prima di rigenerare. I file piani e mesi riguardano il catalogo, i conti anche i sottoinsiemi. In confronti.csv lo scarto è variante meno riferimento e un DD positivo indica rischio maggiore.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c eq08/privato.sha256
sha256sum --quiet -c eq09/input.sha256
sha256sum --quiet -c eq09/privato.sha256
python -B eq09/replica.py
python -B eq09/ricostruisci.py
for area in AZ AZB TR EU USA
do
  python -B eq09/simula.py "$area"
done
for step in misure verifica rapporto
do
  python -B eq09/$step.py
done
```
