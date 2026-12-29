# Alfy · ALFY-01E | La revisione dei volumi cambia il paniere?

29 dicembre 2026 · [Piano iniziale](https://github.com/AM1975MA/Test/blob/e3530947dd6bff544651db0765b8f7cff796065a/research/perseo_20261124/et/alfy/e01/PIANO.md) · [01D](../d01/README.md) · [Replica e limiti](REPLICA.md) · [Esito dei controlli](results/gate01E.json)

**ALFY-02 sospeso per TR, USA ed EU.** I 23 controlli tecnici passano. Le quattro verifiche sui dati restano aperte. La versione dello storico può cambiare quali ETF superano la soglia già prima del calcolo dei segnali. Nessun addestramento o backtest di rendimento.

Il perimetro va dal 2 gennaio 2020 al 2 novembre 2026, con storico di avvio 2019. TR è il sottoinsieme Xetra usato per la ricerca, anche prima del 2022. La composizione ricostruita non attesta la disponibilità passata sul broker. Soglia invariata di 1 milione di EUR per TR ed EU e di USD per gli USA. ADV21 è la media delle ultime 21 sedute di chiusura per volume, seduta corrente inclusa.

## 1. La prova sui volumi

Il 28 giugno 2024, in un campione mirato di 26 ETF USA vicini alla soglia, ne passano 4 con il dato archiviato e 8 con quello aggiornato. Il confronto usa tutte le 21 sedute dal 30 maggio. Questi sono i quattro passaggi, in USD al giorno arrotondati all'unità.

| ETF | Copia storica | Solo prezzi aggiornati | Solo volumi aggiornati | Entrambi aggiornati |
|---|---:|---:|---:|---:|
| CFO | 101.799 | 101.801 | 1.051.022 | 1.051.040 |
| FEM | 68.903 | 68.903 | 1.028.498 | 1.028.492 |
| RTH | 134.725 | 134.725 | 1.006.362 | 1.006.362 |
| UTEN | 123.372 | 123.370 | 1.039.306 | 1.039.289 |

I volumi differiscono in tutte le 21 sedute dei quattro ETF. Per tutti i 9 strumenti Nasdaq del campione il vecchio ADV21 è inferiore a metà di quello aggiornato. Nessun caso analogo tra gli altri 17. La classificazione usa l'ultima segnalazione N-CEN disponibile secondo il ritardo adottato nel progetto, con codici XNAS o XNMS. La concentrazione suggerisce di verificare sedi e copertura dei volumi con il fornitore. La causa resta aperta.

Il [registro DoltHub](https://www.dolthub.com/repositories/post-no-preference/stocks) colloca la revisione `bf3ls2dsckj63r409ok0ugov7nlqe913` al 29 giugno 2024, 09:46:29, senza fuso verificato. È successiva alla seduta. Nessuna delle due copie prova che cosa fosse conoscibile alla chiusura del 28. Il confronto dimostra sensibilità alla versione. Da solo non dimostra l'uso del futuro nella strategia.

- [Confronto trimestrale](results/vintage_dates.csv) su 15 sedute, da marzo 2023 a settembre 2026. Per ciascuna, 10 strumenti di controllo e 26 scelti per distanza dal milione nelle 20 sedute precedenti. Su 540 coppie richieste, 89 sono assenti nella versione storica e 451 confrontabili. Cambia almeno un campo OHLCV in 203 coppie, inclusi 30 volumi e 70 chiusure. Sulle 318 osservazioni vicine alla soglia confrontabili a volumi positivi, tenere fisse le prime 20 sedute produce quattro cambi, tutti il 28 giugno.
- [Verifica delle 21 sedute](results/june.json) sulle stesse 26 serie, avviata dopo il primo riscontro. Conferma tutti e quattro i cambi. È una diagnosi mirata, senza valore di prova indipendente fuori campione. Su altre 24 finestre complete distribuite su quattro date, l'ADV21 cambia in 15 e la decisione in zero. Il campionamento utilizza anche filtri retrospettivi di 01C.
- [Confronto separato tra fonti](results/provider.csv). Su 1.034.084 finestre sovrapposte di 1.990 simboli, 255 cambiano lato della soglia rispetto a 01D, su 79 simboli. Con la fonte alternativa si contano 46 ingressi e 209 uscite. Sostituire solo i volumi riproduce 252 dei 255 casi. Si richiedono 21 sessioni contigue, prezzi entro lo 0,2% giorno per giorno e volumi positivi. Il campione esclude le finestre a rischio di frazionamento segnalate da 01D. La frequenza è condizionata alla copertura comune e non si estende alle finestre mancanti. Le fonti possono avere definizioni di volume e tempi di estrazione diversi.

## 2. Cessazioni e concambi

**USA.** Esaminati i [36 casi prioritari](usa_notices.csv) su 899 segnalazioni amministrative. 33 quotazioni candidate, 31 abbinamenti storici coerenti, di cui 27 con riscontro su due archivi e 4 con una sola fonte. I due archivi possono condividere dati a monte. Tra i 31 sono comprese tutte le 9 serie assenti dal precedente catalogo nel campione. Applicando anche la coincidenza del mese di 01D ed escludendo eventi solo programmati, se ne aggiungono 19 ai 99 precedenti. **118 su 899** hanno quindi una coppia storica di data e prezzo secondo questo criterio. Le 781 segnalazioni residue richiedono qualificazione. Non equivalgono a 781 delisting accertati.

- IRET e BTEC hanno indicazioni discordanti sulla sede. RUSL, IUSS e ISEM non hanno una barra validata con volume positivo alla data esaminata. Rimangono sospesi. Sono stati separati i riusi di CHAD e WBIE e le barre di EV successive alla chiusura del fondo.
- CHAD, RUSL e OOTO restano esclusi per leva o esposizione inversa. RWGV richiede esame del mandato. La riconciliazione documentale comprende anche i prodotti esclusi. In una fusione occorre distinguere prezzo finale e concambio. Non si presume una vendita anticipata in base alla cessazione futura.

**Xetra.** [Esito su 77 ISIN](results/eu.json). Tutti identificati. Alle 6 date precedenti si aggiungono 34 date utilizzabili per la ricerca. Altre 3 restano controverse. Nel complesso 37 date restano aperte. Tutte le 40 date documentate precedono la cessazione amministrativa. Dei 65 prezzi indicativi reperiti, 56 sono positivi e 13 coincidono con la data riportata nell'avviso. **Nessuno dei 77** ha ancora una conferma completa di sede, data dell'ultimo scambio, prezzo e quantità. Nessun ISIN dei 77 compare nella lista TR utilizzata. La lista è retrospettiva e non esclude distorsioni dovute ai fondi scomparsi.

Le 2.653 osservazioni mensili di Deutsche Börse coprono 72 ISIN. Per ciascuna finestra si sommano gli interi mesi toccati e si divide per 21. Si ottiene un limite sul controvalore medio scambiato nel book, soggetto agli arrotondamenti della fonte. Non è un limite rigoroso su chiusura per volume. In 52.537 finestre il valore è sotto il milione, in 201 può raggiungerlo e in 11.271 manca copertura. Solo tre ISIN raggiungono il limite nelle finestre misurabili, FR0010754127, LU0290359032 e LU1923627092. Questi totali utilizzano anche giorni successivi e sono esclusi dai filtri.

Nel campione giornaliero Xetra di gennaio–aprile 2022, 49 ISIN hanno almeno una finestra completa. Solo LU1923627092 supera la soglia, arrivando a 1.121.602 EUR. Il 3 marzo il campione riporta 7,40 EUR e la fonte indicativa 1,90 EUR. [Sospensione del mercato primario e liquidazione successiva](extra_refs.csv) non certificano la quotazione finale sul secondario. Priorità alla ricostruzione delle negoziazioni di questo ISIN.

## 3. Frazionamenti e unità

[Controllo](results/units.json) dei 79 casi USA a scala incerta individuati tra i 152 eventi documentati di 01D. Su tre sedute prima e tre dall'efficacia si confrontano i rapporti fra prezzi e quelli inversi fra quantità. 60 casi risultano coerenti sui valori aggregati, 59 anche con la coppia esatta di sedute a cavallo dell'evento. Salvate 354 osservazioni nominali separate. Sono confronti di ricerca, senza rettifiche automatiche alle serie originali.

Dei 20 residui, 11 cambiano scala un giorno prima, 7 hanno quantità o controvalori discordanti e 2 non hanno una coppia valida al primo giorno della nuova unità, con cambi di simbolo LOWC/NZAC e NUSI/QQQH. Negli 11 casi misti il salto apparente supera il 25% mentre la serie nominale di confronto resta sotto il 25% in valore assoluto. Nessuna finestra liquida di 01D intercetta questi 11 casi nella sensibilità da −1 a +251 sedute. Restano 384 righe liquide su due simboli esposte ai casi aperti. Altre 2.722 righe con simboli fuori periodo risultavano già escluse dal filtro di liquidità. Le 330 segnalazioni con sola evidenza di prezzo di 01D restano separate. Su TR ed EU i due eventi rilevati in 01D non provano completezza della copertura.

## 4. Distribuzioni, ammissibilità e decisione

[Rilettura dei pannelli](results/coverage.json) senza sovrascritture. TR è incluso in EU. Righe del periodo dopo lo storico di avvio.

| Paniere | Righe | Campi evento assenti o contestati | Di cui sopra soglia con volume positivo | Di cui ammesse allo stesso giorno | Righe di ricerca dopo controllo più restrittivo |
|---|---:|---:|---:|---:|---:|
| TR | 2.537.314 | 21.697 | 1.500 | 0 | 292.928 |
| USA | 4.180.578 | 83 | 48 | 0 | 1.371.150 |
| EU | 2.987.716 | 22.974 | 1.540 | 0 | 305.192 |

In Europa manca almeno un campo fra distribuzione e split. Le classi potenzialmente distributive interessano 4.676 righe TR e 5.235 EU. I valori assenti restano ignoti. Negli USA le 83 divergenze originarie sono state riconciliate ex post in 01D. È ancora incerta la data di disponibilità. Il controllo USA conta le righe liquide di ricerca, quello europeo richiede anche lo storico per le feature. I conteggi non sono direttamente confrontabili. L'esclusione nella singola giornata non garantisce l'integrità dei periodi successivi.

Per aprire ALFY-02 servono per tutti i mercati revisioni e orari di effettiva disponibilità, identità e uscite ricostruite, distribuzioni e unità coerenti. La priorità è confrontare i volumi con un archivio datato che specifichi quali sedi comprende, quindi completare le uscite e le azioni societarie con fonti di borsa e degli emittenti. Il via libera richiede dodici esiti espliciti positivi. Il controllo tecnico da solo non lo concede.
