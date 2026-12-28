# Perseo ETF · W31 e W31B · Esposizione e liquidità

28 dicembre 2026 · Chat ETF «intero periodo e non solo negli ultimi tre anni» e «Quando conviene invece stare liquidi se la strategia non segnala buoni potenziali di rendimento». [Piano W31 fissato prima dei calcoli](https://github.com/AM1975MA/Test/blob/a5f3bac8330cd09a1e57010f6b2d00a1b71b1769/research/perseo_20261124/et/w31/PIANO.md) · [Estensione W31B fissata dopo i primi risultati sui tre cataloghi](https://github.com/AM1975MA/Test/blob/b03b51984a8e1446a6550809ee081a7c243a0cbe/research/perseo_20261124/et/w31/PIANO_B.md) · [W30 di partenza](../w30/README.md).

**Decisione**. Mantenere BP come riferimento di ricerca. Un rendimento stimato vicino a zero è un motivo insufficiente per vendere tutto. Il filtro CASSA, primario, migliora contemporaneamente CAGR e MaxDD rispetto a BP in 0 panieri su 90. Il filtro COSTO, esplorativo, chiede una previsione inferiore a −0,35% a cinque sedute per tutti i titoli attivi. Aiuta sui cataloghi TR e USA ma perde efficacia già con un giorno di ritardo e costa rendimento in EU. TEMPI merita una verifica futura per la stabilità del rientro. Nessun aggiornamento operativo.

## 1. Cosa succede estendendo il test?

| Metodo | TR CAGR / MaxDD | USA CAGR / MaxDD | EU CAGR / MaxDD | Panieri migliori di BP su entrambe le misure, TR / USA / EU |
|---|---|---|---|---|
| BP | 30,55% / −24,96% | 39,33% / −21,84% | 16,89% / −27,10% | Riferimento |
| DIRETTA W30 | 27,23% / −22,98% | 34,58% / −20,57% | 15,62% / −29,64% | 1 / 2 / 9 |
| TEMPI | 31,52% / −25,78% | 40,59% / −18,77% | 17,59% / −27,38% | 12 / 12 / 17 |
| STOP | 30,81% / −24,74% | 39,83% / −18,77% | 18,14% / −27,40% | 3 / 12 / 16 |
| REGOLA | 28,51% / −22,76% | 36,38% / −20,27% | 13,08% / −29,98% | 0 / 2 / 0 |
| CASSA | 21,42% / −22,91% | 36,38% / −20,27% | 13,05% / −29,98% | 0 / 0 / 0 |
| COSTO W31B | 32,54% / −24,73% | 43,46% / −18,77% | 14,94% / −25,05% | 6 / 15 / 4 |

Simulazione con conto continuo dal 2 gennaio 2020, ultimo mese ottobre 2026, saldo finale all’apertura del 2 novembre prima degli ordini. A ogni area corrispondono il catalogo completo e le 30 metà delle 15 partizioni W17. [Cataloghi](cataloghi.csv) · [Scarti appaiati](panieri.csv) · [Anno per anno](anni.csv) · [Percorsi mensili](percorsi.csv) · [Picchi, minimi e recuperi](episodi.csv).

* Le sezioni del conto avviato nel 2020 conservano la storia delle posizioni e dei costi. Nelle righe base22 e base24 si riparte invece da 10.000 con stato informativo già disponibile. Il CAGR BP di TR passa dal 10,40% nel 2020–23 al 65,41% nel 2024–26, oppure 65,34% con un nuovo conto nel 2024. Senza il 2026 il CAGR lungo di TR è 19,37%. In EU il minimo del 30 ottobre 2020 porta il MaxDD a −27,10%, contro −11,41% con la partenza del 2024.
* Il primo tratto è una fase di avvio. Solo i quattro percorsi storici propongono titoli prima del 2 febbraio 2021 su TR e USA e del 2 marzo 2021 in EU. L’indice del voto W20 indicava la futura prima coppia Ridge prima della sua disponibilità. [Avvio](avvio.py) esclude i nove voti e ripete il calcolo sui soli quattro storici. Nessuna differenza di obiettivi rilevata nei 93 universi per il tratto iniziale. I pesi effettivi delle nove proposte erano nulli. La configurazione comune di rischio è conservata. Si riportano anche le righe daRidge, dal primo modello disponibile per area. Lo stop è 5,5% prima del 2022. Dal 2022 lo stop W23 viene stimato mensilmente e S11 interviene dal 2024. Le regole W31 e il filtro diretto si avviano dall’inizio. [Controllo per universo](avvio.csv).

## 2. Quale debolezza anticipa un calo?

Il calcolo avviene sulla singola posizione a inizio settimana e al cambio di coppia, usando solo chiusure precedenti. Priorità alla capitolazione, poi inversione, poi ritracciamento. Occorrono almeno 14 rendimenti validi nelle ultime 21 sedute. Inversione e capitolazione sono classificazioni preventive, con criteri descritti nel [piano](PIANO.md). In EU il 65,1% dei 229 casi di possibile inversione è seguito da un rialzo a cinque sedute. In TR le 21 osservazioni di capitolazione hanno invece rendimento mediano −1,06%. Le osservazioni possono sovrapporsi e gli stati cambiano. [Diagnosi con prezzi di apertura, senza costi, separata dai segnali](regimi.csv).

## 3. Conviene ridurre la coppia o la singola posizione?

FERMO conserva i pesi pieni se titoli e budget non cambiano. In inversione SEPARA riduce il peso del singolo titolo del 10–40% in funzione della perdita a 21 sedute in unità di volatilità. In capitolazione il taglio è 15%. COPPIA usa la riduzione ponderata per porre un tetto comune all’esposizione, mai oltre BP. Sul catalogo TR i due approcci evitano 2,16 e 2,18 punti di calo a fronte di 1,29 e 1,25 punti di CAGR persi. In EU il tetto comune risparmia 1,67 punti di calo a un costo di 2,50 punti di crescita. La riduzione separata peggiora il MaxDD di 0,13 punti. [Implementazione](potenziale.py).

## 4. Quando rientrare?

TEMPI applica a FERMO una seduta in meno di attesa minima e massima dopo stop in ritracciamento e capitolazione. In inversione aggiunge una seduta. Registra lo stato già noto alla data del segnale. STOP riduce anche la distanza dello stop del 15% sul ritracciamento. Le differenze mediane di TEMPI sui panieri in punti di CAGR e MaxDD sono +0,24 / +0,15 TR, +0,10 / +0,42 USA, +0,74 / +0,07 EU. Il peggioramento sul MaxDD dei cataloghi TR ed EU e la sensibilità ai volumi escludono una promozione. [Stop e rientri](rientri.csv) presenta tempo mediano al riacquisto, anche in successive rotazioni, ed esito del titolo fra la prima e la quinta apertura dopo lo stop. Stati 0 altro, 1 ritracciamento, 2 inversione, 3 capitolazione.

## 5. L’ingresso frazionato regge?

GRADI2 rinvia per due sedute un terzo degli incrementi in debolezza locale o diffusa, salvo recupero a due giorni. Mantiene o riduce la quota rinviata in caso di disinvestimento. Su TR, USA ed EU peggiorano entrambe le mediane rispetto a BP. REGOLA combina FERMO, SEPARA, TEMPI e GRADI2. SENZA_PESI, SENZA_TEMPI e SENZA_GRADI isolano il contributo di ciascuna modifica. DIRETTA conserva il frazionamento W30. La simulazione ritardo sposta le decisioni di una seduta, lasciando il dimensionamento alla vigilia dell’effettiva esecuzione.

## 6. Quando passare in liquidità?

**Sul conto BP a 21 sedute**. Variabili di forza a 5, 21, 63 sedute, volatilità, partecipazione, rendimento mediano del mercato, esposizione e debolezza dei singoli ETF. Conto di osservazione BP con costi ordinari e senza veto, indipendente dalle scelte di cassa. La soglia di uscita piena combina rendimento stimato sotto −0,5%, coppia negativa a 21 sedute e partecipazione sotto 40%. Con altre stime non positive la quota si dimezza. Nelle 38 settimane mature di TR con stima non positiva seguono 29 rialzi e 9 cali. Esito medio +6,10%, mediano +5,31%. In EU 8 rialzi su 12, nessun segnale negli USA. Il filtro diretto su BP costa 6,92 punti di crescita in TR e migliora il calo di 0,08. [Previsioni](previsioni.csv) riporta anche l’errore quadratico medio in radice sui log-rendimenti per cento contro la media interna.

* CASSA agisce su REGOLA, CASSA_BP su BP e CASSA_DIRETTA su DIRETTA. ZERO azzera a stima non positiva, META dimezza, BLOCCO blocca gli acquisti, DUE richiede due settimane non positive, PROFONDA usa il solo veto pieno. AMPIEZZA azzera per debolezza congiunta di coppia e mercato a 21 sedute. MOMENTO richiede coppia negativa a 21 e 63, SINGOLO dimezza soltanto il singolo ETF in tale condizione. NOVANTA mantiene il 90% degli obiettivi di REGOLA.
* [Liquidità realizzata](investimento.csv) mostra giornate senza posizioni e percentuale di cassa anche durante l’investimento, valutata all’apertura successiva inclusi dividendi TR accantonati. I giorni di segnale possono differire dai giorni effettivamente senza posizioni. [Attribuzione](cassa.csv) scompone il divario di rendimento logaritmico cumulato per cento fra strategia e base in beneficio nelle giornate negative della base, costo nelle positive e residuo nelle giornate piatte. Il totale include differenze successive di patrimonio e arrotondamento. Non è una somma di percentuali annualizzate. Le commissioni assolute dipendono anche dalla dimensione del conto.

**Sui singoli titoli a cinque sedute, W31B**. [Stima](titoli.py) ogni settimana e al cambio di coppia. Esito fra aperture rettificate, prima dei costi per la stima, dopo gli attriti simulati per il conto. Confronti rispetto a STOP. FUORI azzera se tutti gli attivi hanno stima non positiva, META5 dimezza, ATTENDI blocca gli acquisti, COSTO azzera solo sotto −0,35% per tutti, CONCORDI richiede anche il consenso negativo del conto a 21 sedute, GAMBA dimezza i singoli titoli deboli, NUOVI rinvia l’apertura di nuove posizioni obiettivo deboli e DEBOLI richiede anche debolezza passata a 21 sedute per tutti. L’assenza di una previsione non attiva quel veto.

* Con COSTO si osservano 2 episodi TR, 7 negli USA e 1 in EU. Il solo filtro aggiunge +1,73, +3,63 e −3,19 punti di CAGR rispetto a STOP. Con ritardo gli scarti diventano −0,06, −0,05 e −2,74. Sui 30 panieri di ciascuna area migliora entrambe le misure contro STOP in 18, 16 e 3 casi, contro BP in 6, 15 e 4.
* [Omissioni singole](omissioni.csv). Su TR togliendo il veto del 26 gennaio 2026 il CAGR di COSTO scende dal 32,54% al 30,87%. Il MaxDD di STOP e COSTO differisce di appena 0,01 punti. Negli USA il calo massimo coincide esattamente. Dal 3 agosto al 1° dicembre 2020 in EU il rinnovo del veto per 86 sedute comporta −0,17% rispetto al +19,56% senza il veto. Il calo massimo si riduce ma il recupero del massimo storico slitta a primavera 2022.
* Condizione di riesame. Congelare BP e TEMPI. Prima di nuovi dati verificare quanto costa rientrare dopo ogni esclusione e registrare la probabilità di recupero. Valutare su date indipendenti un limite alla durata consecutiva del veto. Non tarare la durata sull’episodio EU del 2020.

## Validazione e rischi residui

* Walk-forward mensile. Le componenti di BP impiegano esclusivamente finestre pregresse nel tratto ricostruito. Verifiche Ridge a 21+5 con almeno 12 sezioni mature e distanza minima osservata di 17 sedute, [1.798 stime dello stop](stop31.py) su prefissi e verifica S11 trimestrale oscurando gli esiti immaturi. Alcuni stimatori condividono le aree della stessa metà. Nessuna scelta di modello per mercato basata sui risultati esterni.
* Per le previsioni di liquidità, Ridge con penalità media 0,1, 1 e 10 e media costante. Ristima espansiva e selezione sui soli errori di previsioni dei mesi precedenti effettivamente disponibili. Almeno cinque sedute di distacco dalla fine del bersaglio. A 21 sedute occorrono 52 settimane mature e almeno 26 valutazioni interne su massimo 78, a cinque sedute 26 settimane mature e almeno 13 valutazioni su massimo 52. Prima della selezione si usa penalità 1, prima della stima nessun veto statistico. Le regole fisse non richiedono un supervisore.
* [Prima esecuzione](controlli.csv) · [Estensione](controlliB.csv) · [Verifica alternativa](verifica.csv). 23.808 conti, 13.482.757 movimenti, errore massimo di ricostruzione patrimoniale sotto 0,000000001. Verificati 558 conti W30 con relativi ordini. Le 6.417 stime mensili a 21 sedute e 6.975 a cinque sedute sono state ricontrollate con un secondo calcolo dei coefficienti e delle scelte. Troncati gli storici e controllati i prefissi dei segnali. Ricalcolati separatamente 45 file di avvio e simulazione dei tre cataloghi e 12 panieri, identici byte per byte.
* [Intervalli](intervalli.csv) e [verdetto](verdetto.csv). 10.000 repliche di blocchi circolari di sei mesi con rendimenti giornalieri, senza ristima e con estrazioni comuni a tutte le serie. 600 confronti simultanei al 95% includono cataloghi, mediane appaiate delle metà, due misure, tre mercati, 31 alternative a BP e altri 19 confronti con il rispettivo riferimento. Nessuna variante supera i criteri. Gli intervalli non correggono tutte le esplorazioni di Perseo.
* Nessun anticipo rilevato nei controlli svolti. Restano gli universi ricostruiti a posteriori, le serie comuni U109, F7 e U76 non pienamente verificabili all’origine, la dipendenza fra panieri e lo storico già studiato. La prova non certifica gli orari delle fonti né la liquidità sul broker. Nessun dato prospettico e nessun ordine reale.

## Esecuzione e replica

10.000 unità per mercato, EUR per TR ed EU, USD per USA. 95% in quote intere senza leva, liquidità a rendimento zero. TR nominale più dividendi separati, altre serie rettificate. Una unità per ordine, 15 punti base per lato e 10 extra sugli stop. Limite al 10% dei volumi storici e della quantità eseguibile, da solo e col ritardo. Stress all’1% con ritardo, 30 punti per lato e 50 extra sugli stop. Il volume realizzato è usato solo per simulare gli eseguiti. I risultati sono prima delle imposte. MaxDD sul saldo alle aperture. Dati di ricerca, non previsioni di rendimenti reali.

Il pacchetto privato Perseo_W31.zip include il PDF e la cartella W31 con codice, tabelle, segnali, matrici degli obiettivi, saldi, ordini degli scenari principali e tracce selezionate delle ripartenze. Il file privato universi.csv.gz contiene tutti gli scarti individuali. Su Test sono disponibili [impronte dei file consegnati](consegna.sha256), [fonti](fonti.sha256), [esiti](esiti.sha256) e [impronte dei file privati](privati.sha256). Nessuna serie di quotazioni completa o elenco di operazioni è incluso nel repository pubblico.

Dalla directory contenente W31 si possono verificare il pacchetto e le statistiche con Python, NumPy e pandas.

```bash
bash W31/replica.sh --verifica
bash W31/replica.sh --statistica
```

Per ricalcolare anche i portafogli usare una radice nuova con W31 e una seconda directory con i [20 archivi precedenti](input.sha256) nelle versioni indicate. Su Linux con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17, g++ C++17, unzip e sha256sum eseguire il comando seguente. Aggiungere --preparato come secondo argomento solo se sono già stati predisposti tutti gli input fino a W30. Differenze di ambiente numerico possono modificare le impronte.

```bash
bash W31/replica.sh /percorso/archivi
```

Per rigenerare il rapporto usare python W31/rapporto.py con ReportLab e i font Inter indicati nello script. Le impronte di consegna disponibili su Test si riferiscono agli originali, incluso il PDF contenuto nello ZIP.
