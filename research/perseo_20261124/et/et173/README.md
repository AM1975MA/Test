# Perseo · ET173 A–F · Selezione a venti sedute e pesi di UNICA

**Decisione del 19 dicembre 2026.** Conservare UNICA. Il residuo a venti sedute non supera la verifica di graduatoria. In USA peggiora il CAGR, in Europa e TR il margine dipende da singole decisioni. I pesi orientati di UNICA generano un vantaggio storico rispetto a 50/50 a parità di titoli, con cali più profondi. Le condizioni registrate per l’ottimizzazione congiunta non sono soddisfatte. E14 candidata, V01 ferma. Nessuna modifica operativa.

[Protocollo A–E](https://github.com/AM1975MA/Test/blob/190e8c3fa0ff9652daceea2dc8983a28c1be4d1f/docs/perseo/esperimenti/2026-12-19_ET173ABCDE_v1.md) · [Blocco prima del punteggio](https://github.com/AM1975MA/Test/commit/99fe2eb91de4ced7ad96a9ba6f5516728cc33b22) · [Protocollo F](https://github.com/AM1975MA/Test/blob/639215075aa0269372b95efa5e16e989eff52ca5/docs/perseo/esperimenti/2026-12-19_ET173F_v1.md) · [Risultati tecnici](https://github.com/AM1975MA/Test/commit/5c777744e1cacf71d037ae564c5fb8c783f54a70) · [Quindici decisioni](layers.csv)

Mandato della chat ETF dopo ET172. Verificare il residuo in graduatoria, misurare cambi, interazioni e crescita, riesaminare tutti i layer e procedere alla ricomposizione per il CAGR solo con risultati positivi. A–E sono stati definiti prima del punteggio. F è una diagnosi aggiuntiva registrata dopo aver osservato i risultati C a 34 mesi e prima della sua elaborazione. I dati erano già stati usati. La prova non è prospettica.

## A · Il residuo distingue due ETF simili?

34 piani P01 per paniere da gennaio 2024 a ottobre 2026. 55.088 linee-piano idonee, 37.519 rappresentanti. Abbinamento tra famiglie distinte dello stesso gruppo ET165 alla medesima data. Rapporto delle volatilità a 60 sedute al più 1,25. Scarti massimi tra beta di mercato e di gruppo depurato pari a 0,25 e 0,35, stimati su 120 sedute. Almeno 100 rendimenti validi su 120 e 50 su 60. Comparazione del rendimento totale log dall’apertura alla chiusura della ventesima seduta, pareggi ½. Un voto per mese. Intervallo simultaneo primario ricavato dallo scarto contro 50%.

|Paniere|Coppie osservate / bloccate|Rango per residuo|Intervallo 95%|ORIG|Diretto|Ricomposto|Senza sovrapposizioni|
|---|---:|---:|---:|---:|---:|---:|---:|
|USA|2.124 / 2.124|49,86%|43,75–55,96%|49,04%|48,03%|49,35%|49,80% su 30 mesi|
|EU|4.749 / 5.288|49,02%|45,82–52,22%|49,79%|48,63%|48,88%|48,82% su 32 mesi|
|TR|106.100 / 137.337|50,23%|46,67–53,80%|50,35%|49,11%|47,97%|49,80% su 32 mesi|

I 112.973 confronti osservati condividono titoli e periodi. Mancano scambi o esiti completi per 31.776 coppie, di cui 31.237 TR. Esito selettivo soprattutto in TR. Anche usando come bersaglio il solo residuo realizzato, le concordanze sono 50,65 / 49,57 / 49,92%. In ET172 il segno del residuo era lievemente prevedibile. La direzione di un singolo residuo e l’ordine dei rendimenti totali rispondono a domande diverse. [Dettaglio](ranking.csv) · [Mesi](ranking_month.csv)

## B · Cosa cambia nella scelta?

A ogni piano, per ciascuna delle due posizioni F7 si considera un rappresentante esterno alle due famiglie entro le soglie di A. Sostituzione unica se il vantaggio residuo massimo supera 30 pb previsti. La soglia non è un secondo addebito. Nove piani intermedi TR arrestano la modifica alla propria apertura. Nessun recupero di decisioni tramite dati futuri.

|Paniere|Alternative|Cambi|Vittorie a 20 sedute|Vittorie al piano successivo|Scarto log medio a 20 sedute|MSE previsto / zero in pp²|
|---|---:|---:|---:|---:|---:|---:|
|USA|65|7|3/7|3/7|−1,72%|20,26 / 17,31|
|EU|68|1|1/1|1/1|+2,85%|5,24 / 8,14|
|TR|279|15|6/12|7/15|+0,93%|18,36 / 19,45|

Medie per cambio con esito disponibile. Tre esiti TR incompleti a 20 sedute restano nel conto. Il confronto al piano successivo usa la nuova apertura P01. Nel motore una decisione intermedia può avvenire prima. Tutti i 23 cambi comportano ordini sulla linea entrante. In 21 casi c’è un acquisto, in due la linea era già detenuta e viene ridotta. [Scelte](choices.csv) · [Confronti](selection.csv) · [Omissioni](attribution.csv)

## C · La ricomposizione migliora il conto?

Conti D2 separati, USA in USD, EU e TR in EUR, cronologia dal 2020. Misura dal 2 gennaio 2024 al 2 novembre 2026, 34 mesi. Valore all’apertura, 365,2425 giorni per anno, ultima apertura solo di valorizzazione. CAGR netti dei costi modellati prima delle imposte. Base 15 pb per lato più 1 per ordine, stress a 30 pb con ticket invariato, ritardo di un’apertura, stress congiunto con altri 10 pb sugli stop. Identità e pesi incrociati senza taratura separata per mercato.

|CAGR base|USA|EU|TR|
|---|---:|---:|---:|
|UNICA|67,57%|28,08%|65,43%|
|F7 storico|61,51%|27,55%|63,46%|
|R · residuo con pesi di posizione|62,53%|28,84%|66,17%|
|NEAR · vicino per rischio, stesse date e posizioni di cambio|63,27%|28,84%|68,57%|
|U50 · stessi titolari, pesi uguali|50,84%|23,45%|57,84%|
|R50 · residuo e pesi uguali|47,89%|23,91%|61,82%|

|Δ CAGR R meno UNICA, punti|Base|Costi|Ritardo|Congiunto|MaxDD UNICA → R, base|
|---|---:|---:|---:|---:|---:|
|USA|−5,05|−4,73|−4,92|−4,51|−24,84 → −24,85%|
|EU|+0,77|+0,80|+0,67|+0,74|−18,83 → −18,83%|
|TR|+0,74|+0,93|−0,18|+0,10|−26,31 → −25,53%|

Differenze calcolate a piena precisione. Con pesi uguali il vantaggio del cambio R diventa −2,95 / +0,46 / +3,98 punti su U50. L’interazione vale +2,10 / −0,31 / +3,24 punti. Il controllo NEAR condivide il segnale di attivazione, non qualifica una strategia autonoma. Il percorso R mantiene i pesi obiettivo giornalieri e le difese di piano di UNICA, inclusa la riduzione per TRAIL_PROFIT riferita agli originari titolari. Lo stop, gli eseguiti e il rientro SHOCK_DEPTH dipendono dai titoli effettivamente detenuti. Il test isola la scelta a valle delle difese di piano. Per EU i bersagli di riserva sono quelli archiviati.

Nel caso base gli ordini UNICA → R diventano 254 → 249, 145 → 142 e 231 → 224. La rotazione annua a una via scende da 15,31 a 15,11 volte il conto in USA, da 10,37 a 10,22 in EU e da 16,34 a 15,86 in TR. Esposizioni medie R superiori rispettivamente di 0,44 / 0,42 / 0,42 punti. [Metriche](accounts.csv) · [Interazione](interaction.csv) · [Stress](deltas.csv) · [Anni](annual.csv)

## D · Stabilità e verifica

In USA nessuna omissione singola recupera lo svantaggio. Il miglior risultato omettendo una decisione arriva al 65,93%. In EU l’unico cambio del 1º agosto 2025 da IBCJ.DE a EXV9.DE spiega tutto il guadagno. In TR, omettere il 3 gennaio 2025 porta al 62,87%, 2,55 punti sotto UNICA. Togliendo contabilmente i tre mesi più favorevoli al cambio, lo scarto log cumulato R meno UNICA è −9,93 / circa 0 / −9,09%. Le omissioni simulate separatamente non si sommano.

12.000 bootstrap circolari sincronizzati, seme 20261212, blocchi 6 mesi e controlli 3/12. Intervalli simultanei al 95% da massimo scarto assoluto standardizzato entro ciascuna famiglia. I sei intervalli sul rango, i sei sul conto e i nove sui pesi comprendono tutti zero per le tre lunghezze. Gli intervalli del conto riguardano 12 volte lo scarto log mensile medio, distinti dai punti di CAGR. [Bande](intervals.csv) · [Soglie](gates.csv)

## E · Cosa tenere

[Quindici layer, decisione e condizione di riesame](layers.csv) · [45 confronti ET130](https://github.com/AM1975MA/Test/blob/6780e51ac35045037bd461ef4269eb9b26ef2db2/research/perseo_20261124/et/et130/Perseo_ET130_layer.csv) · [ET172](../et172/README.md).

Sono stati misurati direttamente ordine, sostituzione, sensibilità ai costi, pesi ed esecuzione. Le altre voci sono un riesame delle prove disponibili. Nessuna combinazione di layer scelta dopo aver visto i risultati. La priorità predittiva rimane L03, calibrazione per fascia contro ET90, a parità di universo e segno su date nuove, poi misura delle decisioni effettivamente modificate e del conto.

## F · Scelta del favorito e rafforzamento

Gennaio 2022 – ottobre 2026, 58 mesi e stessa valorizzazione finale. Altri 48 percorsi, inclusi i controlli. U riproduce UNICA. B applica 2/3 e 1/3 nella direzione di F7 sotto le difese di UNICA. P divide a metà. I inverte i pesi di U, lasciando invariata la concentrazione obiettivo. Nessuna modifica se una posizione è già azzerata. Le prove a 34 mesi di C iniziano a cambiare pesi nel 2024. I sottoperiodi di F conservano lo stato del 2022.

|Paniere|P · 50/50|B · 2/3|U · UNICA|I · invertiti|B − P|U − B|MaxDD P → U|
|---|---:|---:|---:|---:|---:|---:|---:|
|USA|41,58%|47,00%|50,30%|33,15%|+5,41|+3,30|−23,26 → −24,84%|
|EU|21,08%|23,51%|24,36%|17,76%|+2,43|+0,85|−15,56 → −18,83%|
|TR|39,01%|42,52%|43,69%|33,49%|+3,52|+1,16|−24,68 → −26,31%|

I tre contributi B−P, U−B e U−I sono positivi nei tre conti sull’intero campione in tutti gli scenari. Nei primi 24 mesi B−P perde 0,85 punti in USA e U−B perde 0,09 in EU. Togliendo i tre mesi di maggior contributo U−B in TR, lo scarto log cumulato diventa −1,61%. I cali massimi di U peggiorano rispetto a P di 1,58 / 3,27 / 1,63 punti. Il favorito supera l’altro titolo in 36/58, 34/58 e 39/78 intervalli di piano. In TR sono inclusi 20 piani intermedi. Il rafforzamento selettivo resta una scelta del riferimento, senza evidenza per aumentare ulteriormente la concentrazione. [Conti](weight_paths.csv) · [Contributi](weight_effects.csv) · [Concordanza](weight_direction.csv) · [Intervalli](weight_intervals.csv)

## Replica e integrità

1. Estrarre il pacchetto privato Perseo_ET173.zip in una cartella separata. In Linux con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0 e unzip eseguire dalla radice `bash et173/replica.sh`. Il programma rigenera le tabelle nella copia. Per il rapporto eseguire `python et173/report.py`. Nei CSV ET173 rendimenti e pesi sono in decimali. La fonte ET130 conserva le unità della metrica.
2. La copia compatta comprende gli input Q privati, ET119, i campi necessari delle matrici ET165 e le sole righe di rinnovo a venti sedute di ET172. Le impronte compatte sono in compact.sha256. Per rigenerarla dagli archivi completi usare `python et173/pack_inputs.py cartella` dalla radice et, dopo la verifica di et168/inputs.sha256 e di et172/pred.sha256. Sul repository pubblico i dati riservati, le barre di prezzo, i file di dettaglio e gli eseguiti con prezzi restano rappresentati da impronte. L’archivio privato mantiene il dettaglio.
3. Nuova esecuzione su input compatti, tutte le 65 impronte di risultato coincidenti. Per i 24 controlli di C, riscontro di 41.616 valori giornalieri e 12.670 eseguiti dal 2020. Scarto massimo su patrimonio e cassa 5,83 × 10⁻¹¹ o meno. Ricalcolati 120 percorsi principali di C e F, più 23 omissioni di C. Le 55.088 stime R ai rinnovi sono riprodotte oscurando le quotazioni dal giorno del piano, con differenza massima inferiore a 5 × 10⁻¹⁶. [Controlli](check.csv) · [Parità](parity.csv) · [Impronte](results.sha256).
4. Limiti. Cataloghi e rettifiche storici non certificati al momento della prima pubblicazione. Le previsioni ET172 includono dodici chiusure solo prezzo in più dell’archivio operativo D2. Nella finestra principale sono presenti valutazioni senza apertura fresca su 0 / 1 / 2 sedute per UNICA e R. I controlli interni e la seconda lettura tecnica non valgono come verifica su dati indipendenti. Nessuna previsione storica va colmata retroattivamente. Le simulazioni non assicurano esecuzione, rendimenti futuri o negoziabilità reale.
