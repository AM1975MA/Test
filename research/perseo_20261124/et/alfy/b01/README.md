# Alfy · ALFY-01B | Audit di TR, USA ed EU

**29 dicembre 2026 · ALFY-02 bloccato su tutti e tre i panieri.** I 21 test tecnici sono superati. Le fonti conservano lacune sulla data in cui ciascun prezzo, evento e stato dello strumento era conoscibile. Su TR i dati di due archivi portano a decisioni di liquidità molto diverse. La soglia ADV21 resta a **1.000.000 EUR per TR ed EU e 1.000.000 USD per USA**.

[Piano prima del test](https://github.com/AM1975MA/Test/blob/4ca307e53b0f8b9ecd79211b949af1734ed12d18/research/perseo_20261124/et/alfy/b01/PIANO.md) · [ALFY-00 e 01](https://github.com/AM1975MA/Test/blob/d47a85bda0455d503b32279e542ab62cc57aa56a/research/perseo_20261124/et/alfy/README.md) · [Esito verificabile](results/gate01B.json) · [Replica e fonti](REPLICA.md)

## Quanti strumenti restano?

Dal 2 gennaio 2020 al 2 novembre 2026. L’inventario conta le chiavi con almeno una barra osservata. Le colonne successive riportano mediane per seduta calcolate separatamente. L’ultima misura le sedute a zero dopo la rimozione dei cloni.

| Paniere diagnostico | Inventario | ADV21 e volume positivo a t | Anche storico ed evidenza disponibile | Dopo cloni | Sedute vuote |
|---|---:|---:|---:|---:|---:|
| TR su Xetra | 1.838 | 157 | 123 | 66 | 251 su 1.742 |
| USA | 3.474 | 569 | 150 | 128 | 0 su 1.718 |
| EU su Xetra | 2.440 | 166 | 130 | 67 | 37 su 1.742 |

Sono conteggi diagnostici, prima della verifica completa di costi, identità, leva e negoziabilità. Nessun paniere ha informazioni sufficienti per la simulazione. L’inventario TR è contenuto in quello EU. Sommarli o considerarli repliche indipendenti falserebbe il confronto. Dal lancio italiano di TR restano 1.243 sedute, con mediane 154 e 61 rispettivamente dopo il primo e l’ultimo filtro e 221 sedute vuote.

[Conteggi](results/quality.csv) · [Riconciliazione](results/reconciliation.csv) · [Lancio TR](results/TR_launch.csv) · Serie annuali [TR](results/TR_byyear.csv), [USA](results/USA_byyear.csv), [EU](results/EU_byyear.csv)

## 1. Quanto incidono le rettifiche confermate in seguito?

Ho ricalcolato i filtri dalle quotazioni di fonte, senza inserire i prezzi bonificati in EQ17. L’archivio EQ17 serve per il confronto e per le cache originarie separate. Fra le 7.832 rettifiche TR e 823 EU con conferma successiva, rispettivamente 1.013 e 389 permettono un confronto con chiusura e volume positivi. Tutte le coppie comparabili differiscono di oltre 1 punto base sulla chiusura. USA non presentava rettifiche di questo tipo. Le quotazioni recuperate oggi possono comunque incorporare revisioni successive.

Ho ricostruito le **948 combinazioni ISIN–seduta** segnalate in TR, relative a 350 strumenti su 113 sedute. Il conteggio iniziale riguarda possibili anticipazioni, senza attribuire perdite o ordini eseguiti.

| Esito sulla serie OLC / Yahoo | Casi | Di cui sopra soglia su FT con volume positivo |
|---|---:|---:|
| ADV21 sufficiente e volume positivo a t | 55 | 55 |
| ADV21 sufficiente e volume zero a t | 399 | 399 |
| ADV21 insufficiente | 75 | 73 |
| Finestra incompleta o invalida | 417 | 417 |
| Strumento non abbinato | 2 | 0 |
| **Totale** | **948** | **944** |

I **454** casi numericamente sopra soglia comprendono i 399 con volume zero. Dei 55 restanti, 15 precedono il lancio italiano e 40 lo seguono. Tutti i 40 superano il filtro anche su FT. FT è già una delle fonti delle correzioni pregresse. Il riscontro è retrospettivo e manca la prova della disponibilità su TR alla data della decisione.

L’ADV è la media di chiusura × volume sulle 21 sedute fino a t. Un volume esplicitamente nullo contribuisce con zero, una barra mancante o invalida interrompe la finestra. Per il confronto con ALFY-01 ho richiesto anche 21 volumi strettamente positivi. Su tutta la storia abbinata e dopo le prime 20 sedute, 297.811 casi passano in entrambi i pannelli, 14.148 solo nel precedente e nessuno solo nella ricostruzione. Sono differenze fra archivi e regole, non una stima del rendimento distorto.

[948 casi](results/TR_948.json) · [Regole](results/TR_rules.csv) · [Incrocio FT](results/FT_948.csv) · [Prima e dopo il lancio](results/TR_alerts_after_launch.csv)

## 2. Le barre, gli eventi e i calendari sono affidabili?

Ho separato 4.300.674 barre e 22.788 eventi nei JSON OLC108 e W18, incluso il 2019 di inizializzazione. Ho controllato impronte, orari locali, calendario per sede, valute, duplicati e coerenza OHLC. Ho trovato 35 barre fuori calendario nella fonte ausiliaria W18 TR, 6 eventi privi di seduta o barra abbinabile e zero duplicati nelle serie JSON. Le 162 serie europee in comune tra W18 e OLC hanno 225.585 coppie di chiusure positive, zero scarti di chiusura oltre 1 punto base e una distribuzione diversa. Le due estrazioni condividono il fornitore.

**Il 5 dicembre 2023** OLC riporta 1.530 volumi zero su 1.543 serie TR con prezzo positivo. Per 1.290 di queste, FT riporta scambi. Dal 4 al 6 dicembre il filtro di liquidità lascia rispettivamente 0, 0 e 0 candidati in OLC e 128, 130 e 134 nella ricostruzione separata FT. Le fonti coprono insiemi diversi. FT è abbinato per simbolo tedesco in EUR su 1.787 serie, senza garanzia di continuità dell’ISIN.

Con la regola prudente di 252 rendimenti consecutivi su barre con scambi non rimane alcun candidato TR per **211 sedute**, dal 4 dicembre 2023 al 1° ottobre 2024. È un effetto della regola sulla storia disponibile. In una prova separata ho ammesso le chiusure con volume zero per i soli rendimenti storici, a parità di ADV e scambi richiesti a t. Le sedute TR vuote prima dei cloni scendono da 251 a 40, quelle EU restano 37. Nessuna sostituzione automatica delle quotazioni.

Le barre possono incorporare rettifiche da frazionamento. Per evitare un doppio aggiustamento, il controllo interrompe la serie in presenza di split incerto. Confronta la variazione da prezzo e distribuzione con quella della chiusura aggiustata ed esclude divergenze oltre 75 pb. I tre pannelli hanno ciascuno una divergenza di questo tipo. Mancano ancora le versioni storiche dei dati e la prova della base nominale. Il calendario XNYS è un riferimento per le serie USA supplementari con sede incerta.

[Copertura TR](results/TR_coverage.csv) · [Intervalli vuoti](results/TR_empty.csv) · [Giorni FT](results/FT_days.csv) · [Controllo incrociato USA](results/us_comparisons.csv) · [Verifiche](results/independent.json)

## 3. Quali strumenti erano disponibili alla data della decisione?

- **TR**. Il [comunicato ufficiale italiano](https://assets.ctfassets.net/vkizfq3pbtzc/7bboSAhP0NLnvhZCp0UrMM/96c42ce3b3dcdef643a769704c54fcf4/2021-12-16_Trade_Republic_Press_Release_Trade_Republic_launches_in_Italy.pdf) data il lancio al 16 dicembre 2021. Le 499 sedute precedenti valgono solo come storia Xetra. Il [catalogo italiano](https://assets.traderepublic.com/assets/files/IT/Instrument_Universe_IT_en.pdf) e la copia W18 danno lo stesso insieme di 3.035 ISIN nella sezione esaminata, che contiene anche altri prodotti. Sette dei 1.848 ISIN di partenza mancano dalla lista e altri tre dalla selezione OLC. Servono ammissioni, sospensioni e uscite datate sul broker.
- **USA**. I [31 archivi SEC N-CEN](https://www.sec.gov/data-research/sec-markets-data/form-n-cen-data-sets) documentano 5.596 serie ETF, 181 ticker riferiti a più serie, 350 serie con indicazione esplicita di leva o inverso e 899 cessazioni segnalate dal 2020. Il deposito diventa utilizzabile soltanto dopo la data di presentazione. Il mese di cessazione non identifica l’ultimo prezzo eseguibile. Un attributo assente non certifica l’assenza di leva.
- **EU**. Nei [359 elenchi FIRDS ESMA](https://registers.esma.europa.eu/publication/searchRegister?core=esma_registers_firds_files) del segmento XETA con CFI iniziante per CE figurano 3.662 ISIN attivi almeno una volta. All’ultima rilevazione ne restano 3.058. Dei 604 assenti non si può dedurre automaticamente la cessazione. Ci sono 77 ISIN con data esplicita di cessazione nel periodo e precedente presenza attiva. **Nessuno dei 77** ha prezzi nel pannello selezionato. Dei 3.662, 1.208 non sono collegati all’anagrafica prezzi selezionata. Questo lascia un rischio concreto di selezione dei sopravvissuti. Gli elenchi settimanali, con intervalli fino a 14 giorni, non ricostruiscono tutte le variazioni giornaliere.

[SEC](results/sec.json) · [ESMA](results/firds.json) · [Collegamenti fra archivi](results/links.json)

## 4. Che cosa cambia ampliando USA ed EU?

USA passa da 76 a 3.474 **simboli candidati**. Di questi, 555 non sono collegati a una serie SEC e 122 hanno più identificativi. Solo 168 dispongono di un flusso di eventi abbinato. Per 1.865 simboli le osservazioni positive finiscono prima del 2022. La mediana delle barre utilizzabili scende da 2.349 nel 2021 a 645 nel 2022. Una discontinuità di copertura può simulare un cambio di regime.

EU passa da 159 a 2.440 serie Xetra in EUR, con 151 chiavi comuni e 2.289 aggiuntive. La restrizione a una sede evita di mescolare giorni di esecuzione diversi. Non rappresenta l’intero mercato UCITS europeo. Sono escluse le serie già classificate come leva, inverse, in quarantena o prodotti diversi. La classificazione storica completa rimane aperta.

Il filtro richiede un riferimento regolamentare precedente, rendimenti recenti calcolabili e volatilità positiva. Un documento ESMA scade dopo sette giorni nel controllo. I cloni sono componenti connesse da correlazioni di 63 rendimenti strettamente superiori a 0,98. Vince l’ADV più alto. Le mediane dopo i cloni precedono la verifica integrale dello spread. La disponibilità degli archivi, la scelta della fonte unica e le liste attuali possono ancora selezionare le serie a posteriori.

**Correzione durante l’audit.** Il primo conteggio USA anticipava informazioni sulle ambiguità dei ticker. È stato [invalidato](results/diagnostic_invalidated.csv). L’esclusione scatta dopo la pubblicazione pertinente. La mediana scende da 131 a 128. Ho ripetuto i controlli con troncamenti, perturbazioni dei dati futuri e quattro date di taglio delle pubblicazioni. I [21 test](results/tests.txt) e le impronte di ALFY-00 sono validi entro questo perimetro.

## Decisione e prossima prova

**Nessun addestramento ALFY-02, nessuna performance reale a 5 o 21 sedute.** Occorre recuperare quotazioni nominali ed eventi con data di pubblicazione e revisione, inclusi i prodotti cessati, e ricostruire per ciascuna sede e per TR le ammissioni e le uscite. Il primo riscontro utile è un archivio Xetra storico indipendente per il 4–6 dicembre 2023. Solo dopo si potranno ripetere i quattro controlli e decidere se autorizzare il confronto dei modelli. Nessuna modifica alle strategie Perseo.
