# Perseo · Come distinguere due ETF già selezionati

> **Aggiornamento del 16 dicembre 2026.** [Rilettura delle 18 fonti](RILETTURA.md) e [risultati FI01–04](https://github.com/AM1975MA/Test/blob/e8bb24022f844849d2f17a8ef95fd6d4812c46cb/research/perseo_20261124/et/fi01/README.md). Il doppio ordinamento di *Frog in the Pan* riguarda l’intero universo. Le prove sul confronto giornaliero fra ETF sono adattamenti separati. La nota originale segue per tracciabilità.

16 dicembre 2026 · Nota di ricerca sui [18 lavori](README.md) dopo [ET63 e 63B](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/et/et63/README.md). [Fonti e versioni](articoli.csv) · [Registro](../REGISTRO.md) · [Stato](../STATO.md)

**La prima ipotesi che proverei è la continuità del vantaggio di un ETF sull’altro.** Due fondi possono salire con grande regolarità perché replicano in parte lo stesso mercato. Per scegliere il favorito interessa sapere con quale continuità il primo ha guadagnato terreno proprio sul secondo. Misurerei separatamente se questo criterio sta ancora funzionando su altre coppie simili.

È una proposta per Perseo. Gli studi non ne dimostrano l’efficacia sugli ETF dei tre panieri. Nessun nuovo backtest, nessuna preregistrazione e nessuna modifica a F7, UNICA o E14. La priorità del ciclo già indicata nel registro resta valida.

## Dove si perde precisione

[ET63](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/et/et63/out/summary.csv) usa 51 mesi comuni osservabili tra gennaio 2022 e ottobre 2026. Due strumenti a pesi uguali, rendimenti semplici lordi da apertura ad apertura. Il favorito è il titolare con maggior peso previsto, un’indicazione indiretta di preferenza che può incorporare considerazioni di rischio.

| Confronto storico | USA | Europa | TR |
|---|---:|---:|---:|
| Sequenze su 1.000 che raggiungono la coppia per rendimento medio, con ETF simili per momentum e volatilità | 1 | 0 | 55 |
| Mesi in cui il favorito batte l’altro ETF | 32/51 | 29/51 | 22/51 |
| Favorito meno secondo, punti percentuali medi per piano | +2,40 | +0,83 | −0,88 |
| Stesso scarto senza i tre contributi più favorevoli per paniere | −0,11 | −0,01 | −2,23 |

Le [bande simultanee](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/et/et63/out/bands.csv) sul differenziale fra i due comprendono zero in tutti i panieri. Togliere i tre mesi è una verifica di sensibilità a posteriori. Una strategia può avere poche grandi vincite legittime. Le simulazioni condividono un solo storico e la copertura degli abbinamenti TR varia da 46 a 50 mesi per percorso. Il campione rigoroso si riduce a 30 mesi. Il vantaggio della coppia rispetto alle alternative simili è più stabile in Europa.

**La previsione di sostituzione è un problema separato.** Fra le [15 proposte F191 europee](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/et/et63/out/calibration.csv), cinque hanno battuto il mantenimento dopo il costo convenzionale. Il Brier scende da 0,2500 con il 50% fisso a 0,2411 con F191. Assegnare la stessa media prevista, 41,3%, a tutti i casi dà 0,2285. È un confronto diagnostico a posteriori. La media del campione intero non era disponibile al primo piano. Ben 966 permutazioni su 1.000 delle probabilità fanno altrettanto bene o meglio di F191. Il calendario D191 porta il conteggio a 550 su 1.000. Nessuna base per invertire la regola. Occorre distinguere la stima della frequenza media dalla capacità di riconoscere *quali* occasioni saranno favorevoli.

## Tre idee, in ordine di utilità per la previsione

### 1. Applicare la continuità al confronto fra i due titoli

[Da, Gurun e Warachka](https://doi.org/10.1093/RFS/HHU003) studiano la frequenza dei segni giornalieri a rendimento cumulato simile. La [formula originale, equazione 1 e nota 6](https://academicweb.nd.edu/~zda/Frog.pdf) considera anche una verifica con rendimenti corretti per il mercato. [Poh e colleghi](https://arxiv.org/abs/2012.07149) studiano l’apprendimento dell’ordine fra strumenti. La loro misura sui primi cento titoli azionari non garantisce precisione sui primi due ETF.

**Adattamento proposto.** Per due ETF A e B già scelti, a ogni data contare le sedute in cui A rende più di B. Un esempio ipotetico è un rapporto fra prezzi rettificati A/B salito del 3% in 21 sedute, con A davanti in 14 sedute in un caso e soltanto in 6 nell’altro. Entrambi mostrano lo stesso rendimento relativo cumulato. Nel secondo il vantaggio si è formato in meno giornate. Il test è se questa differenza aiuta a prevedere chi prevarrà al piano successivo.

Usare un solo segnale direzionale iniziale, la differenza tra quota di vittorie e quota di sconfitte di A rispetto a B. I pareggi contribuiscono zero. Scambiare i nomi deve invertire il segno. Usare giorni allineati, rendimenti comprensivi delle distribuzioni, stessa valuta e chiusure già disponibili. Verificare quotazioni ferme, fusi di mercato e duplicazioni. Una diversa ora di aggiornamento dei sottostanti può simulare un vantaggio.

[HF08](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/hf08_ranking/README.md) confronta la qualità delle singole traiettorie. [HF09](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/hf09_crescita/README.md) misura la regolarità dei rialzi su tratti di sette sedute. [HF10](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/hf10_dinamica/README.md) misura come cambia la stabilità del singolo fondo. Qui il confronto avviene **ogni giorno prima di aggregare**. La differenza fra due frequenze individuali di rialzo perde il confronto nelle giornate in cui entrambi salgono o entrambi scendono.

Il controllo deve già conoscere la preferenza di partenza, il distacco nei punteggi se disponibile, il rendimento relativo cumulato, la volatilità del differenziale e le misure individuali. Aggiungere solo la frequenza relativa. Una prova secondaria può verificare se predice soltanto l’ampiezza dello scarto. È possibile prevedere un forte distacco senza conoscerne il segno.

### 2. Usare le alternative scartate per verificare se il criterio funziona ancora

[Sanderink](https://arxiv.org/abs/2611.27992) mostra un limite preciso. Se cambia la relazione fra segnali ed esiti e la distribuzione congiunta degli input resta identica, un indicatore costruito soltanto con quegli input non può rilevare il cambiamento. Il preprint esamina l’andamento dei ranghi già osservati e anche riscontri parziali a cinque sedute. Parte della capacità diagnostica riflette la persistenza del fenomeno misurato. L’evidenza riguarda un singolo universo azionario tematico.

**Adattamento proposto.** Al piano precedente, conservare anche le previsioni fra ETF vicini nella graduatoria esclusi dalla scelta. Prima del nuovo piano verificare se il criterio relativo ha anticipato i vincitori più spesso del controllo su quei confronti già conclusi. Escludere dalle verifiche ausiliarie i nomi della coppia da prevedere e le repliche della stessa esposizione. Aggregare prima per data. Se mancano confronti, registrare il vuoto. Le coppie dello stesso mese condividono shock e strumenti.

Il contenuto nuovo sarebbe capire se l’accuratezza sui confronti esclusi anticipa la precisione **sulla coppia scelta nel mese successivo**, oltre alla semplice persistenza dei risultati passati. Serve una verifica specifica perché i primi due titoli potrebbero comportarsi diversamente dal resto della lista. Un indicatore disponibile dopo cinque sedute del piano corrente può valutare soltanto la parte ancora futura, con ingresso successivo. Lo terrei separato dal segnale mensile.

### 3. Separare la stabilità della stima da quella del vincitore

[Allena](https://doi.org/10.1093/rfs/hhaf087) stima la precisione dei premi attesi. [Ferrari, Fulci e Paterlini](https://arxiv.org/html/2510.14988v1) mostrano quante selezioni possono restare plausibili. Per Perseo farei due letture degli stessi ricampionamenti di mesi passati, preservando la dipendenza tra mercati ed escludendo gli esiti ancora ignoti.

- **Candidati fissi.** Quanto cambia il vantaggio netto previsto dello stesso sfidante contro lo stesso titolare, mantenendo l’altra gamba? Ristimare insieme le due alternative per preservarne la covarianza.
- **Selezione ripetuta.** Riaprendo la competizione sull’identica rosa disponibile, quante volte emerge ancora lo stesso sfidante? Registrare anche la frequenza per gruppo di esposizione. Può cambiare il ticker mentre la scelta economica resta stabile.

La frequenza di selezione nel ricampionamento non è la probabilità di vincere il mese dopo. Va dimostrato che aggiunge informazione alle stime attuali, alla volatilità dello scarto e alla distanza dal 50%. [ET32–34](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/et/et32/README.md) aveva già ricampionato il punteggio delle regole di peso. [HF04](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/hf_margine/README.md) aveva già usato l’incertezza per il sovrappeso. Qui si isola l’instabilità dovuta alla scelta del migliore fra più concorrenti.

## Un dettaglio che cambia la lettura del lavoro sugli ETF

[Gong e Müller](https://doi.org/10.1016/j.jempfin.2026.101729) addestrano una foresta casuale su azioni globali per stimare la probabilità di superare la mediana. Nel periodo comune 2016–2022, lo scarto mensile lordo fra decili estremi è 0,64% con la stima azionaria e 0,58% con la stima su ETF. Il più noto 0,76% usa il periodo 2011–2022. La differenza fra i due metodi nel periodo comune non ha qui un test di superiorità.

| Tabella 6, 2011–2022 | Decile superiore | Decile inferiore | Differenza |
|---|---:|---:|---:|
| ETF più liquidi | +0,68% | +0,16% | +0,52% |
| ETF meno liquidi | +0,41% | −0,50% | +0,91% |

Sono rendimenti medi mensili lordi dei gruppi. Fra gli ETF meno liquidi il divario maggiore coincide con una coda inferiore molto peggiore e con un rendimento inferiore del decile acquistato. La tabella non identifica un effetto causale della liquidità. Per un portafoglio di soli acquisti il trasferimento dalle azioni merita una prova distinta su due obiettivi, evitare i candidati che finiranno in coda e riconoscere i vincitori fra i migliori. Richiede dati azionari storici adeguati, copertura di titoli cessati e attriti verificabili.

## Come userei gli altri studi

| Studi | Decisione di ricerca |
|---|---|
| [Huang](https://doi.org/10.1093/RFS/HHAB093) e [Du, Denning e Zhao](https://doi.org/10.1057/JAM.2014.24) | Un divario elevato tra vincitori e perdenti passati può anticipare momentum più debole. Il divario riguarda gruppi estremi, distinti dai due favoriti. Controllare anche la dispersione già presente in [ET28](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/et/et28/README.md). L’evidenza contraria sugli ETF settoriali sconsiglia di importare una soglia. |
| [Cirulli, Kobak e Ulrych](https://infoscience.epfl.ch/entities/publication/0b7716c3-dac6-48a3-aa55-4e793896210a) | Separare anomalie del singolo fondo e scelta dell’esposizione. Formare i gruppi con la sola storia disponibile e distinguere i duplicati di ISIN dalle esposizioni simili. |
| [Liu e colleghi](https://arxiv.org/pdf/2601.00593) | L’ordinamento per limite superiore nel lavoro citato beneficia soprattutto della riduzione della volatilità. Tenere distinti errore di previsione, incertezza della media e rischio di prezzo. |
| [Hellum e colleghi](https://www.aqr.com/Insights/Research/Working-Paper/How-Global-is-Predictability) e [Cakici e Zaremba](https://www.sciencedirect.com/science/article/pii/S0378426626000324) | Valutare l’apprendimento condiviso con una correzione locale prudente. Il vantaggio della stima globale varia per campione. TR è un canale di negoziazione con sovrapposizioni EU. Mantenere identici i casi valutati come in [ET59–62B](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/et/et59/README.md). |
| [Gulen e Woeppel](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/pricepath-convexity-and-shorthorizon-return-predictability/02CDE05B2C35A6D8E7581851B690F35D) | La formula della convessità è già sostanzialmente presente in [gm21](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/docs/perseo/F36.md). La finestra mensile e 21 sedute possono divergere. Non ne farei la prima nuova prova. |
| [Pavlović e colleghi](https://library.ien.bg.ac.rs/index.php/ea/article/download/1936/1530/10140), [Novy-Marx e Velikov](https://rpc.cfainstitute.org/research/financial-analysts-journal/2019/0015198x-2018-1547057) e [Jensen e colleghi](https://academic.oup.com/rfs/article/39/10/3035/8524346) | Numero di posizioni, regole di mantenimento e costi incidono sul portafoglio. Servono come controlli economici dopo la verifica delle previsioni. |
| [Freyberger e colleghi](https://doi.org/10.1093/rfs/hhae003) e [Hansen, Lunde e Nason](https://doi.org/10.3982/ECTA5771) | Distinguere le caratteristiche mancanti dai prezzi e dagli esiti assenti. Valutare poche alternative sugli stessi mesi e indicare quali restano indistinguibili. Nessuna correzione statistica restituisce mesi già esplorati. |

## Cosa costituirebbe un miglioramento

Prima di una prova futura registrare la specifica sul ramo di ricerca. Mantenere la stessa coppia e il calendario di decisione del controllo. Definire A come favorito originario e B come altro titolare. L’evento è che A batta B da un’apertura di piano alla seguente, con l’eventuale pareggio trattato in modo prefissato. Non interpretare il peso di portafoglio come probabilità. Per le sostituzioni usare un evento separato, il superamento del costo del cambio a parità di gamba mantenuta.

1. **Precisione.** Confronto progressivo fuori campione. Primo criterio, riduzione appaiata dell’errore di Brier rispetto al modello privo del nuovo segnale. Includere il 50% fisso e la frequenza locale calcolata sui soli esiti maturi. Verificare che il modello distingua le occasioni migliori anche contro il controllo che corregge la sola frequenza media. Riportare anche la capacità di ordinare successi e insuccessi, l’errore sulla dimensione del differenziale e la copertura.
2. **Affidabilità.** Registrare prima tutte le previsioni. Valutare poi l’eventuale selezione delle occasioni a pari numero di decisioni, includendo i mesi scartati nel bilancio generale. Testare separatamente il contributo dei confronti esclusi e della stabilità della stima. Confrontare con la semplice distanza dal 50%.
3. **Robustezza.** Stessa regola per USA, Europa e TR, risultati separati. Date sincronizzate nel ricampionamento, aggregazione per mese e controllo dei confronti multipli. Mostrare quanto cambia il giudizio senza i tre contributi più favorevoli. Lo storico già esaminato resta esplorativo. Per confermare servono nuove date.
4. **Valore economico.** Soltanto dopo, confronto con pesi uguali e con il piano invariato, costi nativi, stress a 30 punti base per lato ed esecuzione ritardata di una seduta. Quantificare separatamente perdite evitate e grandi vincite perse.

**Criterio di arresto.** Se la continuità del rapporto aggiunge informazioni soltanto sul rischio o migliora soltanto il conto, non attribuirle un vantaggio nel prevedere il vincitore. Se la verifica sui titoli scartati non si trasferisce ai due titolari, abbandonare quel filtro.

## Tracciabilità

Lettura critica delle 18 schede nella [rassegna congelata](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/docs/perseo/letteratura-20261216/README.md) e confronto con le fonti originali disponibili. Per i punti centrali sono stati controllati in particolare il testo di Da e colleghi, le sezioni 3.1 e 3.4.2 di Gong e Müller, le misure di ordinamento di Poh e colleghi, il lavoro di Allena nella [bozza accessibile](https://acfr.aut.ac.nz/__data/assets/pdf_file/0005/688271/allena_jmp_rfs.pdf) e nell’abstract editoriale, l’abstract e i passaggi indicizzati del preprint di Sanderink. Per alcuni studi sono disponibili solo abstract, estratti o versioni di lavoro. Nessuna replica degli articoli. Dati interni riportati dalle [tabelle ET63](https://github.com/AM1975MA/Test/tree/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/et/et63/out) e dal [rapporto alla revisione def5d64](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/et/et63/README.md). La proposta di confronto giornaliero e la verifica sulle alternative escluse sono adattamenti da sottoporre a prova.
