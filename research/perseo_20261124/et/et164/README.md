# Perseo · ET164 A–E · 19 dicembre 2026

**La scomposizione descrive buona parte dei movimenti. Il vantaggio nel prevedere la graduatoria resta incerto in tutti i panieri.** Nessun cambio a UNICA, P01, pesi, stop o altri layer. [Piano iniziale](https://github.com/AM1975MA/Test/blob/7ca1c8dc19ae45ace7a7758827d90cfafcd11ca5/docs/perseo/esperimenti/2026-12-19_ET164ABCDE_v1.md) · [Previsioni congelate prima dei punteggi](https://github.com/AM1975MA/Test/commit/f7465ef7716c7b6a8b338d9b217a516efab654db).

## A e B · Due analisi da tenere separate

**Analisi giornaliera basata sui prezzi.** Tutti gli ETF idonei P01, una previsione per titolo e giorno. 58 rinnovi da gennaio 2022 a ottobre 2026. A ciascun rinnovo si ricostruiscono le traiettorie storiche disponibili e si bloccano gruppi e coefficienti fino al rinnovo successivo. Si usano i rendimenti log tra chiusure anteriori al piano, tutte le osservazioni passate disponibili e almeno 60 per stimare un’esposizione. Il mercato è la media dei rappresentanti delle famiglie idonee esclusa quella del titolo. Per i gruppi si prendono fino a 20 e fino a 5 rappresentanti con correlazioni residue positive più elevate. Sono insiemi locali sovrapposti, non settori certificati. Nessun esempio di training è una coppia.

I fattori sono depurati in sequenza dal mercato e poi dal gruppo largo. Con dati mancanti l’ortogonalità è approssimata. Se il gruppo ha meno di due osservazioni utilizzabili la componente viene posta a zero e resta nel residuo. Se i due gruppi coincidono si omette quello stretto. Le serie depurate sono ricostruite a ogni rinnovo usando solo dati allora disponibili. Le previsioni pregresse non si riscrivono. Nelle etichette si applicano le esposizioni congelate ai percorsi realizzati. Una variazione comune realizzata non entra nelle caratteristiche di previsione.

|Misura|USA|EU|TR|
|---|---:|---:|---:|
|ETF-piano idonei|4.408|8.265|71.605|
|Caricamento stretto non nullo|4.408|8.256|71.352|
|Previsioni giornaliere per modello dal 2024|53.960|106.854|1.002.926|
|Esiti validi|53.960|103.751|922.302|
|Riduzione cumulata con mercato|25,69%|57,60%|44,96%|
|Aggiungendo il gruppo largo|50,33%|75,94%|80,97%|
|Aggiungendo quello stretto|66,43%|80,08%|86,63%|

La riduzione è 1 meno la somma dei quadrati del residuo divisa per quella del percorso totale. È una misura descrittiva fuori campione con fattori contemporanei realizzati, senza sottrarre la media. Non misura la percentuale di rialzi previsti né la quota di utile della strategia. La differenza tra righe dipende dall’ordine dei fattori. Le repliche hanno peso nell’universo valutato, un solo rappresentante per famiglia nei fattori.

**Analisi economica retrospettiva.** Mantiene mercato e settore del conto ET163 retro su tutti gli idonei. Nella quota già classificata separa il sottogruppo solo se ci sono almeno due famiglie esterne, altri membri del settore fuori dal sottogruppo e almeno 60 osservazioni comuni. Il sottogruppo è depurato da mercato e settore mediante regressione storica tra aperture. Si valuta quanto del vecchio residuo gli sia attribuibile usando le esposizioni e la concatenazione log del conto D2. U91 per EU, nomi e indici Q per TR, ticker per USA. Le etichette possono riflettere temi, aree o materie prime. Questa classificazione statica resta fuori dal modello. I rendimenti totali, i cambi e la composizione originaria dei panieri non sono certificati indipendentemente.

|Punti log annui del conto UNICA D2, 2022–2026|USA|EU|TR|
|---|---:|---:|---:|
|Mercato incluso beta|11,56|6,75|11,39|
|Settore, classe o tema attribuibile|10,10|1,77|15,44|
|Sottogruppo attribuibile|−0,40|0,40|3,85|
|Residuo del fondo nei soli casi coperti|0,08|0,57|2,50|
|Settore noto, residuo non separabile ulteriormente|13,08|5,99|7,61|
|Resto non separabile dopo mercato|12,29|9,18|5,69|
|Capitale-tempo con tutti i livelli separabili|7,42%|15,94%|30,94%|

Contributi prima di costi, scarto degli stop e intervallo iniziale di ET163. Gli importi sono punti sul totale annuo, senza estrapolazioni. Solo WTI negli USA e banche e industriali in EU raggiungono il criterio economico più fine fra i titoli detenuti. Per TR i semiconduttori passano da 6,59 punti di residuo ET163 a 2,97 di sottosettore, 0,85 residui e 2,76 non separabili per arrotondamento dei singoli termini. Copertura 77,21 su 141,30 giornate equivalenti investite. Per XSD USA tutti i 7,41 punti restano indivisi. Nei minerari TR il contributo ampio di 13,93 punti resta invariato. La componente aggiuntiva delle miniere aurifere è −0,89 e il relativo residuo +0,89. Il sottogruppo tecnologico cinese contribuisce +3,41, la cybersicurezza −1,61. Questi importi storici non sono stime di prevedibilità.

## C e D · Modelli e controlli

Per ciascuna traiettoria si usano rendimenti log 5, 21, 63, volatilità 21, drawdown log 63, media del percorso 21, differenza tra due movimenti consecutivi di cinque sedute e media dei segni 21. Valori mancanti imputati alla media del training, poi standardizzazione. Ridge con penalizzazione 0,01 sulla perdita quadratica media, intercetta libera. Cinque insiemi di input, ciascuno applicato al percorso totale e separatamente ai quattro componenti. Il modello completo include i quattro insiemi di otto indicatori e gli indicatori delle tre componenti comuni, 56 variabili. I confronti misurano il pacchetto di informazioni e la diversa regolarizzazione implicita, non isolano ogni singola variabile.

Training espansivo dal 2022. Per ogni paniere 34 aggiornamenti mensili dal primo piano del 2024, con statistiche sufficienti cumulative. Ultima chiusura dell’etichetta strettamente anteriore all’ingresso. Controllo della prima regressione su matrice completa con scarto massimo inferiore a 10⁻⁹. Nessun esito usato prima della maturazione nei 102 aggiornamenti verificati. Target pari alla media dei cinque log rapporti tra chiusure e apertura iniziale, con cinque chiusure e volumi positivi. Gli esiti delle ultime origini di ottobre possono maturare a novembre. Ogni data ha peso uguale nella correlazione di rango, ogni osservazione valida ha peso uguale nella regressione.

|Correlazione media di Spearman sullo stesso percorso totale|USA|EU|TR|
|---|---:|---:|---:|
|Prezzi originali|0,0069|−0,0015|−0,0037|
|Depurati dal mercato|0,0094|−0,0096|0,0127|
|Depurati anche dal gruppo largo|0,0115|0,0062|0,0019|
|Solo residuo finale|−0,0041|0,0234|−0,0040|
|Tutti gli indicatori|0,0009|0,0279|0,0004|

## E · Robustezza

|Completo rispetto a originale|USA|EU|TR|
|---|---:|---:|---:|
|Differenza primaria di correlazione|−0,0059|+0,0294|+0,0041|
|Intervallo simultaneo, limite inferiore|−0,0418|−0,0079|−0,0312|
|Limite superiore|+0,0312|+0,0644|+0,0384|
|Rinnovi con miglioramento medio su 34|15|19|19|
|Accuratezza bilanciata segno totale originale|48,93%|50,68%|49,83%|
|Segno totale completo|51,37%|50,66%|50,27%|
|Segno del residuo completo|52,46%|50,01%|50,65%|
|Primo decile meno paniere in punti base, originale|7,25|0,88|−0,64|
|Primo decile meno paniere in punti base, completo|0,95|4,89|3,04|
|Solo al rinnovo, originale|21,37|−1,12|3,05|
|Solo al rinnovo, completo|−9,52|−3,98|7,26|

Intervalli bootstrap circolare di 2.000 campioni, blocchi di tre rinnovi, correzione Bonferroni per i tre confronti primari al 95% complessivo. I risultati per giorni di rinnovo e il segno del residuo sono esplorativi. Il residuo USA raggiunge già 52,21% con gli input originali. Nel 2025 il vantaggio del decile completo è negativo sia in EU sia in TR. Nel 2026 è negativo in USA.

Mille percorsi casuali di identica numerosità giornaliera, estratti senza reinserimento prima di verificare gli esiti. Raggiungono la media del decile completo rispettivamente 329, 0 e 0 volte. Le osservazioni sono sovrapposte, le estrazioni non controllano il rischio e sono condizionate allo stesso storico. Non sono mille conferme indipendenti. Copertura degli esiti del decile completo 100%, 95,72%, 90,19%. I punti base sono differenze di percorsi log medi a cinque sedute, senza costi, non guadagni realizzabili o CAGR.

**Decisione.** Nessuna promozione. Per ET165 priorità a verificare se il risultato TR al rinnovo si mantiene su date nuove e sulle date vicine, controllando rischio e disponibilità. Verificare su dati storici datati i sottosettori e separare l’effetto dell’esposizione dai segnali individuali. Mantenere il controllo originale e UNICA congelati.

## Replica e archivio

Dal percorso et del ramo di ricerca eseguire bash et164/replica.sh. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0. Input Q privato, forecast ET119 e dipendenze ET163 con impronte in inputs.sha256. I messaggi di media senza osservazioni si riferiscono a periodi o gruppi senza copertura. Il codice non utilizza prezzi futuri per colmare i vuoti. Le matrici di lavoro con prezzi derivati rimangono nel workspace privato. locked.sha256 registra anche i blocchi di training ricostruibili. Controlli automatici, nessuna revisione esterna.

Nel pacchetto privato pred è l’array di previsioni per origine, modello e bersaglio. Modelli nell’ordine della tabella C, bersagli totale, mercato, largo, stretto e residuo. Per ogni piano j da 24 a 57 ripetere l’ordine dei ticker del file order per ciascuna seduta indicata dal calendario Q. score e intervals contengono le misure fuori campione, daily le statistiche per data, retro i contributi storici per posizione, extra le sensibilità. random contiene le medie dei controlli, una riga per seduta. Gli archivi originali Q non sono inclusi.
