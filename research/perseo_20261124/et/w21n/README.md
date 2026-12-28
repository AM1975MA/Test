# W21-N · D, XD101 e Ridge 50/50 su date nuove

28 dicembre 2026 · Chat ETF «Ok procedi con W21 confrontando D, XD101 e Ridge 50/50 su nuove date». Estensione di W21 distinta dalla taratura dei sette layer e dalla diagnosi W22. [Piano iniziale](https://github.com/AM1975MA/Test/blob/076e46b1902f54a9326f1d5d1087f1ad3e183894/research/perseo_20261124/et/w21n/PIANO.md) · [Piano del controllo sullo stop](https://github.com/AM1975MA/Test/blob/644fb0cff9f66970af72fc9612c4c581aa175d38/research/perseo_20261124/et/w21n/STOP.md) · [Esiti del collaudo](https://github.com/AM1975MA/Test/blob/a855d48d257a905efa868761cec92b38ede80d79/research/perseo_20261124/et/w21n/verifica.txt)

**Nessun mese prospettico completo.** I dati storici consentono di verificare le procedure. Il confronto economico su date nuove resta aperto. Non è possibile certificare l'indipendenza dei panieri. Ridge 0,1 + UNICA resta il riferimento.

## 1. Quali date contano?

I modelli di [W20](https://github.com/AM1975MA/Test/blob/0010bc8575d86250f44e5900efdb550cd6ad7a92/research/perseo_20261124/et/w20/README.md) sono stati definiti il 27 dicembre. [W21](https://github.com/AM1975MA/Test/blob/af773c43db1514b0b795525916499c7c515655dc/research/perseo_20261124/et/w21/README.md) li ha ripresi sul medesimo storico. Le griglie del conto finiscono il 2 novembre 2026, saldo di ottobre. Le barre grezze fino al 12 novembre erano già state considerate in Perseo. Novembre e dicembre servono come storia per l'inizializzazione, sono inammissibili come mesi prospettici completi. Nessuna serie parziale è stata aggiunta alle performance.

Primo intervallo candidato dal 4 gennaio all'apertura del 1° febbraio 2027, secondo i calendari di [Xetra](https://www.cashmarket.deutsche-boerse.com/resource/blob/5674438/fb6e22c77930acea97641cf7d65ef78a/data/deutsche-boerse-trading-calendar-2027.pdf) e [NYSE](https://www.nyse.com/trade/hours-calendars). Confermare la prima seduta effettiva di ogni listino. L'operatività reale su Trade Republic rimane fuori dalla simulazione. La coppia Ridge si aggiorna alla seconda seduta, prevista il 5 gennaio. Il primo giorno deve già avere stato e proposte verificabili. Il conto esterno parte con 10.000 unità, senza rendimenti passati. La volatilità XD101 di gennaio usa i conti interni fino all'apertura del 1° dicembre 2026, ordini di quell'apertura esclusi.

## 2. Che cosa è stato replicato?

[Controlli per area](controlli.csv) · [Prove per troncamento](prefissi.txt) · [Fonti](fonti.csv). Gennaio 2024–ottobre 2026. Si verificano la cronologia progressiva e l'annidamento usando dati già osservati. La verifica non fornisce nuovi rendimenti fuori campione.

- 15 partizioni di famiglie in metà complementari per area, 90 panieri e tre cataloghi interi separati. Le componenti di W17 non attraversano A e B entro la stessa partizione. Ogni ETF si ripete in altre partizioni e i mesi sono comuni.
- 3.060 finestre dei panieri più 102 dei cataloghi. Ricalcolati 6.386 aggiornamenti Ridge comprese le fasi di formazione. Le variabili usano 127 chiusure anteriori. Le etichette a 21 sedute entrano con almeno 5 sedute di distacco, minimo effettivo 17 includendo la formazione. Verifiche sulle tre penalizzazioni Ridge, sulle 13 proposte e sull'ammissibilità degli strumenti. Indicazioni U109, F7 e U76 ereditate dai piani, senza attestazione completa della cronologia originaria.
- 372 verifiche trimestrali S11 per gruppo con etichette non mature oscurate. Le tre aree sono combinate nella stessa metà. Il calcolo alternativo con minimi quadrati dà uno scarto massimo di 1,17 × 10⁻¹⁵ su 3.405 previsioni. Altri 27 controlli per troncamento sulle coppie Ridge e 27 sulle proposte storiche, dati a monte fissati.
- Nessuna ottimizzazione sulle finestre esterne. D mantiene un voto per coppia diversa e R010 gli ETF e il budget di Ridge con quote uguali e stop fisso. Per XD101 si ripetono i due conti interni fino a ciascun taglio, a 18–23 sedute dal mese esterno, stimando il limite sui dodici mesi precedenti. 6.324 prefissi interni e 9.486 verifiche esterne di base comprese le valutazioni a saldo.
- I tre metodi × 93 universi × tre scenari riproducono esattamente i saldi e i 187.750 ordini simulati W21. Riconciliazione contabile entro 3,64 × 10⁻¹¹ unità. Il dimensionamento usa la stessa apertura simulata dell'esecuzione. Rimangono da provare orari, liquidità ed eseguibilità sul broker.
- 271 piani e 92.434 righe ammissibili U76 nel controllo delle date dei ranghi dal 2022. Per 7.952 righe EU delle 8.414 è presente solo la seduta locale precedente. Nessuna violazione dei campi data controllati. Manca una prova originale dell'ora di disponibilità. Il catalogo è retrospettivo.

## 3. Dove si perde l'isolamento tra panieri?

Il freno dinamico usa un fit comune dei tre mercati, calcolato prima del mese da un insieme di titoli della fonte ET12. Nei 1.020 fit gruppo-mese dal 38,38% al 61,62% delle righe di quel campione appartiene alla metà complementare. Questo è uso di informazioni esterne al paniere, pur con esiti passati. Le tre aree restano insieme come in S11.

Ho ristimato il freno sulle sole righe dei titoli del gruppo nelle rispettive aree. Il controllo completo riproduce i coefficienti e le distanze originali. Ho tenuto ferme le posizioni iniziali di ogni seduta dopo gli ordini di apertura, le date di ammissione ereditate e gli altri segnali. Per D e XD101, considerati separatamente, i conteggi sono uguali. [Dettaglio](stop.csv)

| Area | Panieri con almeno una decisione diversa | Solo stop comune | Solo stop locale | Totale attivazioni discordanti |
|---|---:|---:|---:|---:|
| TR | 19/30 | 44 | 12 | 56 |
| USA | 25/30 | 64 | 12 | 76 |
| EU | 0/30 | 0 | 0 | 0 |

Su EU la distanza cambia in 46 osservazioni per modello senza cambiare l'attivazione. Le righe di modelli e panieri sono sovrapposte. Le differenze non si sommano tra D e XD101 e non stimano né il numero netto di vendite di un conto ricalcolato né l'impatto sul rendimento. Lo stop di R010 è fisso. Il controllo sulla provenienza resta necessario anche per R010.

## Ripresa e riproducibilità

1. Ricostruire il passaggio da novembre a dicembre con prezzi, azioni societarie, ammissibilità, proposte e segnali comuni aggiornati, versionati e verificati. Non estendere i vettori dell'ultima giornata per riempire i vuoti. Distinguere il confronto originale condizionato allo stop condiviso dalla verifica a stima isolata. In quest'ultima applicare lo stesso isolamento anche ai conti interni e alla volatilità. Ogni altra fonte condivisa va controllata prima di dichiarare isolamento completo.
2. Il file privato `privato/apertura_gennaio.csv` è un modello vuoto per le 279 decisioni iniziali, con impronte dell'elenco ordinato degli strumenti. Lavorare su una copia. Registrare orari UTC ISO 8601, fascicolo privato, SHA-256 e ricevuta esterna prima dell'apertura, verificare origini e tipo di stop. Per il controllo formale della sola apertura eseguire `python W21N/registro.py percorso/copia.csv`. Il programma segnala campi mancanti, anomalie di tempo, impronta, origine o isolamento dichiarato. Una ricevuta va verificata alla fonte. Il controllo formale non acquisisce dati, non prova un orario, non abilita automaticamente il mese e non invia ordini. Documentare separatamente tutte le decisioni successive prima dei relativi esiti, incluse le variazioni giornaliere. In assenza di prova classificare il mese come retrospettivo.
3. Per la replica storica estrarre la cartella W21N in una directory nuova. Mettere i 15 ZIP privati di [input.sha256](input.sha256) in una cartella separata ed eseguire dalla directory superiore `bash W21N/replica.sh /percorso/archivi`. Linux, Python 3.12.16, NumPy, pandas, SciPy, g++ C++17, unzip. La ricostruzione integra usa le procedure W21 e le matrici W19, quindi verifica W21-N. Seconda esecuzione in directory pulita con tutte le 12 impronte [esiti.sha256](esiti.sha256) coincidenti. Per controllare i risultati salvati nel pacchetto basta `sha256sum -c W21N/esiti.sha256`. Per il PDF usare `python W21N/rapporto.py` con ReportLab e Inter. Codice e aggregati nel repository, verbali individuali e registro nel pacchetto privato. Non è stato programmato alcun aggiornamento automatico.
