# Perseo · ET172 A–E · 19 dicembre 2026

**Decisione.** Mantenere UNICA. Su nove confronti nessuna ricomposizione supera la verifica direzionale e nessuna aumenta il CAGR netto. Non è soddisfatta la condizione per ottimizzare congiuntamente i layer. Il residuo a 20 sedute merita un test di selezione relativa fra ETF a rischio analogo.

[Protocollo](https://github.com/AM1975MA/Test/blob/ad54d3faf7dd9897d6de50a30e7f90a61694cc09/docs/perseo/esperimenti/2026-12-19_ET172ABCDE_v1.md) · [Previsioni bloccate](https://github.com/AM1975MA/Test/commit/edcd95ca822d1bf0f402c164c7fdb3541b3a960d) · [Rassegna ET130](../et130/README.md)

Mandato della chat ETF dopo ET171. Verificare le componenti del segno e, a fronte di risultati positivi, ricomporre i layer per aumentare il CAGR. USA / EU / TR separati. 84.278 abbinamenti ETF e piano P01 nel 2022–2026. Finestre giornaliere sovrapposte, archivio già analizzato. 34 rinnovi di valutazione da gennaio 2024 ai piani di ottobre 2026. Esiti validi a 5, 10 e 20 sedute rispettivamente 1.080.013, 1.025.233 e 934.399 su 1.163.740 previsioni per orizzonte. Sono richiesti apertura, chiusura finale e scambi in ogni seduta. Maggiore rischio di selezione per strumenti illiquidi e fine serie alle scadenze lunghe.

## A–C · Quale componente si può anticipare?

Mercato interno al paniere con famiglie equiponderate a dati completi. Gruppi statistici ET165 congelati al rinnovo. Si sottrae al gruppo il mercato moltiplicato per il suo beta. Per ogni ETF si sottraggono il mercato e il gruppo depurato moltiplicati per le rispettive esposizioni, ottenendo il residuo. Beta stimati con covarianza e varianza sulle 120 sedute precedenti il rinnovo. Identità additiva verificata nei log rendimenti da apertura alla chiusura finale. Il gruppo comprende anche lo strumento. La separazione è contabile e statistica, non causale. Famiglie con osservazioni mancanti ricevono un peso proporzionale alla frazione disponibile.

Quattro Ridge separate per orizzonte e paniere, inclusa previsione diretta ETF. Statistiche cumulative dal 2022, aggiornate a ogni rinnovo con soli esiti maturi prima dell'apertura. Momento, efficienza e volatilità a 5/20/60 sedute e ultimo shock firmato e assoluto, standardizzazione cumulativa, penalità 0,01. Target scalato per σ60√orizzonte con limite ±5. Predittori mancanti neutralizzati, scala mancante 1% giornaliero. Previsioni riportate in log rendimento, moltiplicate per le esposizioni e sommate. Segno rispetto a zero. Accuratezza bilanciata, pareggi realizzati esclusi. Una riga per data per mercato, una per data e gruppo per il gruppo, tutte le righe valide per il residuo.

|Componente|5 sedute USA / EU / TR|10 sedute|20 sedute|
|---|---|---|---|
|Mercato|52,31 / 52,57 / 49,05%|48,41 / 51,19 / 47,03%|44,07 / 45,13 / 41,67%|
|Gruppo depurato|49,10 / 49,07 / 49,62%|50,68 / 50,40 / 49,63%|51,87 / 50,13 / 50,99%|
|Residuo ETF|51,58 / 49,80 / 51,45%|52,38 / 50,56 / 52,26%|52,56 / 51,68 / 53,49%|

## D · Segno del rendimento totale per movimenti di almeno il 3%

La soglia è applicata solo per misurare gli esiti. Stesse righe per ricomposizione, previsione diretta e omissioni. Intervalli nominali simultanei 95% della misura primaria con 2.000 campioni bootstrap circolari a blocchi di tre rinnovi, Bonferroni su nove confronti.

|Paniere|Sedute|Ricomposto e intervallo|Diretto|Senza mercato|Senza gruppo|Senza residuo|
|---|---:|---|---:|---:|---:|---:|
|USA|5|52,23 [46,96–58,38]|48,48|50,22|52,77|51,76|
|USA|10|51,11 [44,36–59,08]|46,97|51,51|50,86|50,68|
|USA|20|47,79 [39,32–57,15]|46,24|52,24|45,97|48,56|
|EU|5|50,94 [41,61–59,21]|49,24|48,69|50,42|50,93|
|EU|10|54,19 [45,83–61,93]|50,56|50,56|53,99|54,27|
|EU|20|48,60 [41,47–55,62]|48,62|51,50|47,43|47,96|
|TR|5|44,99 [38,16–53,23]|43,97|50,34|45,38|45,52|
|TR|10|46,69 [38,80–56,97]|45,70|52,78|47,02|45,29|
|TR|20|43,64 [32,84–55,72]|44,74|53,86|43,13|42,13|

Valori in percentuale. Il controllo casuale preserva la frazione di segni positivi per giorno e decile di volatilità fra gli eventi. L’incremento del modello completo va da −0,23 a +0,67 punti. Per EU a 10 sedute il 54,19% scende a soli +0,16 punti sopra il controllo. A 20 sedute il segno del residuo da solo applicato al rendimento totale raggiunge 52,70 / 52,30 / 54,68%, con vantaggi rispetto al controllo di 0,96 / 0,11 / 1,63 punti. Riscontri secondari non confermati su date nuove.

## E · Conto D2

Motore privato Q originale, stato dal 2020, confronto dal primo giorno di mercato del 2024 all'apertura del 2 novembre 2026. Costi di impatto 15 pb per eseguito più 1 unità per ordine, stress a 30 pb con ticket invariato. USD USA ed EUR EU e TR. I pesi obiettivo con previsione negativa al rinnovo sono dimezzati in favore della liquidità fino al piano successivo. Nessuna decisione basata sul futuro superamento del 3%. In TR i nove piani aggiuntivi fuori dal calendario P01 interrompono il filtro. Stop, rientri, riserva e ordini nativi. Per EU, libreria del calendario non installata, pesi obiettivo A/B già archiviati usati al posto del ricalcolo della riserva. Ultima giornata solo di valorizzazione. UNICA riconciliata con il patrimonio archiviato in ogni seduta entro 10⁻⁶ sia base sia stress in tutti i panieri.

128 controlli per combinazione a quota obiettivo identica in liquidità mediante permutazione dei titolari fino al taglio richiesto, massimo metà per posizione. L’esposizione realizzata può divergere per stop e prezzi. Se tutti o nessuno sono tagliati non c’è alternativa. 1.152 conti casuali. Valori percentuali, drawdown da patrimonio giornaliero.

|Paniere|Orizzonte|CAGR|Drawdown massimo|CAGR stress|CAGR mediano casuale|
|---|---|---:|---:|---:|---:|
|USA|UNICA|67,57|−24,84|59,97|—|
|USA|5|41,83|−15,57|37,03|42,33|
|USA|10|40,68|−15,95|35,95|41,89|
|USA|20|42,17|−17,57|37,25|45,88|
|EU|UNICA|28,08|−18,83|24,09|—|
|EU|5|18,74|−18,83|15,68|19,16|
|EU|10|18,82|−18,83|15,67|18,04|
|EU|20|19,40|−18,83|16,12|18,90|
|TR|UNICA|65,43|−26,31|57,35|—|
|TR|5|36,06|−25,42|30,78|35,80|
|TR|10|41,90|−26,32|36,22|41,79|
|TR|20|49,27|−26,32|42,96|48,58|

Diagnosi aggiuntiva a 20 sedute dopo il punteggio. Il solo residuo produce CAGR 38,94 / 25,15 / 46,39%. Gruppo più residuo 40,75 / 19,57 / 55,63%. In TR questa ultima prova riduce il drawdown a −17,90%, rinunciando a 9,80 punti di CAGR. Nessuna supera UNICA. Il 2025 USA pesa molto sul risultato con +123,77% di UNICA contro +63,31% a 20 sedute. Storico breve, già usato, rendimento futuro ignoto.

## Revisione dei 15 layer

Sintesi dei precedenti ET130–171 e della prova attuale. Solo il contributo direzionale è stato modificato sperimentalmente in ET172. Le altre voci sono verifiche delle evidenze archiviate.

|Layer|Decisione per il CAGR|
|---|---|
|L01 Disponibilità|Mantenere P01. Verificare dati mancanti e negoziabilità prima di estendere il periodo.|
|L02 Famiglie|Mantenere la deduplicazione. I gruppi statistici non sostituiscono le famiglie.|
|L03 Ampiezza|Rivalutare la calibrazione ET130 su dati nuovi. Miglior Brier non basta per alzare il CAGR.|
|L04 Segno|Nessun filtro direzionale ET172.|
|L05 Entità|Distinguere probabilità del ribasso e sua dimensione. Nessuna modifica dimostrata.|
|L06 Incertezza|Conservare la fascia attuale. ET155 penalizzava rialzi forti.|
|L07 Graduatoria|Priorità futura al rango del residuo entro rischio simile. Risultati eterogenei ET132–137C.|
|L08 Rosa|Conservare la rosa. ET130 perdeva rialzi in EU.|
|L09 Sostituzione|Nessun cambio per distacco PCA, esito negativo ET167.|
|L10 Costi|Preservare costi per eseguito e stress D2.|
|L11 Dipendenza|Usare i gruppi per controllo. I vantaggi ET130 dipendevano dalle omissioni.|
|L12 Dimensionamento|Conservare i pesi originali. Dimezzare riduce il CAGR in 9 casi su 9.|
|L13 Uscita|Mantenere gli stop originali. Nessun vantaggio uniforme delle alternative ET130.|
|L14 Rientro|Mantenere il rientro nativo. Evitare di prolungare il disinvestimento in base al segno.|
|L15 Esecuzione|Conservare D2 con verifica giornaliera del patrimonio e degli ordini.|

ET173 proposto per L07. Ordinare per residuo previsto a 20 sedute a parità di data, rischio ed esposizione, mantenendo la selezione di riferimento come controllo. Conferma necessaria su piani P01 successivi a ottobre.

## Replica

Da et con gli input privati et168/inputs.sha256 e ref.sha256 eseguire bash et172/replica.sh su Linux. Componenti delle matrici npy in ordine piano, seduta, indice ETF, gruppo, σ60, contributi realizzati di mercato, gruppo, residuo, totale, corrispondenti quattro previsioni, mercato e sua previsione, gruppo depurato e sua previsione. Codice 0 UNICA, 5/10/20 ricomposizione, 120 solo residuo, 220 senza mercato. CSV in decimali. check.py ricalcola CAGR e drawdown e verifica l’additività e gli esiti ET168 a cinque sedute. Controlli interni, nessuna revisione esterna.
