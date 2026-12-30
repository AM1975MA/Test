# F20 · Replica delle stime e dei rinvii

Dalla radice di lavoro, dopo il ripristino degli ingressi privati e la simulazione F20, eseguire con le asserzioni attive.

```bash
python3 -B f20/revisione/riesame.py
```

Per controllare un solo mercato usare ad esempio `python3 -B f20/revisione/riesame.py TR`. L’opzione `--prova TR` verifica i file di stima già disponibili senza richiedere i conti esterni. Solo l’esecuzione completa scrive i due CSV. Il programma usa un thread numerico.

## Cronologia e modelli

Il controllo usa il [verificatore indipendente di F19](../../f19/revisione/replica.py) fornito nell’archivio F19. Non importa il motore dei conti, i regressori o le regole operative dell’esperimento. Gli ingressi sono il calendario e le barre di F08, gli episodi e i codici di famiglia di F19, le stime e i registri simulati di F20.

Si ricostruiscono le 23 variabili sulle aperture disponibili e sullo stato preasta, con riscontro delle date mensili e delle colonne ereditate. Si controllano gli esiti delle deviazioni a fine storico, la pesatura dei rialzi e il differenziale lordo ereditato. Le aperture imputate rilevate nella colonna lorda di F19 non sono un bersaglio delle tre previsioni nette di F20.

Per ogni area, composizione e ritardo si ricostruisce la sequenza di stima. Con data di apertura k ed esito a k + 10, sono ammessi solo episodi con k + 15 non successivo al primo giorno del mese del piano. Le prime dodici osservazioni concluse consentono la stima. La selezione richiede almeno otto previsioni interne concluse. Le righe di stima per il mese corrente vengono valutate solo dopo aver formato il campione ammesso.

La previsione di F19 si ricava con minimi quadrati penalizzati su matrice aumentata e confronto diretto fra coppie per la correzione locale. Le due regressioni F20 con emivita di 252 e 63 sedute sono risolte tramite centratura ponderata e decomposizione ai valori singolari. L’intercetta si ricostruisce separatamente. La verifica sceglie una sola velocità al mese sulle ultime 24 previsioni concluse con emivita 126. Controlla la media degli esiti netti maturi, l’errore quadratico medio in radice e la correzione firmata sulle ultime 12 previsioni per modello e durata. Per la correzione, la somma degli errori è divisa per il numero disponibile più otto.

## [Decisioni](verifica.csv)

Le scelte vengono ricalcolate sia sulle occasioni comuni a Z, sia sulle singole righe dei conti B, E, L, V e P. Ogni durata è ordinata per utilità con priorità alla durata più breve a parità di merito. L’azione immediata prevale su utilità nulle. L’astensione B confronta il netto con il massimo fra zero e media storica. E, L e V aggiungono il confronto del netto corretto con la stessa soglia aumentata di un quarto dell’errore recente. Si applica la [tolleranza numerica](../PRECISIONE.md) di 10⁻¹² a entrambi i confronti netti.

La verifica usa i rendimenti di apertura a 5 e 21 sedute interamente antecedenti al giorno del piano, senza troncarli come le variabili del modello. Se il candidato prevale in accelerazione V agisce subito. Se prevale il detenuto, V può recuperare una durata ammessa fra quelle a utilità positiva. Per P il controllo riguarda il tempo scelto prima del filtro g. L’archivio privato di F19 contiene il riscontro della stima ereditata di g.

Ogni riga aggrega un’area, una composizione e un ritardo. I mesi dei tre modelli contano quelli con selezione attiva. Le colonne comuni riportano i rinvii sulle opportunità interne, comprese le decisioni finali ancora prive di esito. Le misure esterne includono stress e ripartenze del 2024. Le colonne su P descrivono le sue decisioni e le proposte che avrebbero prodotto gli altri criteri sul medesimo stato. Le scelte immediate includono i periodi senza storia sufficiente. I massimi misurano scarti assoluti. Il controllo dei primi rinvii ordinari coincidenti con Z confronta per B, E, L e V gli esiti netti e i costi con i rami isolati di F19.

## [Rami di P](rami.csv)

I controlli su P considerano solo i conti lunghi. Gli eventi senza dieci aperture successive devono avere esiti mancanti per tutti i rami. Le attese di 1, 3 e 5 sedute sono interrotte dalle medesime condizioni fino al rispettivo termine. Quando due durate adiacenti si interrompono allo stesso istante, patrimonio e commissioni devono essere identici.

Il programma confronta il ramo scelto con la traiettoria continua di P se non c’è un altro rinvio nelle dieci aperture. Verifica anche la corrispondenza del ramo immediato con g fino al primo rinvio di P, incluso. Confronta il ramo immediato senza g con Z dove coincidono anche tutte le esecuzioni e tutti i saldi fino alla decisione. Questi riscontri si sovrappongono e non sono campioni indipendenti.

La replica è indipendente nel calcolo e condizionata agli ingressi e alle opportunità registrate. I codici delle famiglie e i patrimoni dei rami non osservabili direttamente da un conto rimangono dati condivisi. Il [controllo contabile](../audit/) verifica separatamente saldi ed esecuzioni. Le verifiche non certificano la disponibilità storica delle classificazioni o delle quotazioni. Una conferma economica richiede dati nuovi.

## [Durate distribuite a caso](casuale.csv)

Dopo il confronto del conto P, eseguire il riscontro su cataloghi e metà.

```bash
python3 -B f20/revisione/casuale.py --riscontro
```

Per ogni area, composizione, scenario, periodo e anno, si forma la matrice che assegna all’evento di riga la durata effettivamente decisa per l’evento di colonna. Ogni cella indica il vantaggio netto della durata sul cambio immediato con g, in punti base rispetto al patrimonio di vigilia. La media sulla diagonale riproduce le scelte osservate. La media di tutti gli elementi della matrice dà l’attesa esatta se si distribuiscono le medesime durate senza reinserimento. Gli anni contribuiscono in proporzione al numero di eventi.

Si controllano la media per evento, le spese, il confronto immediato senza g, la media casuale e il divario fra osservato e casuale, nonché il numero di eventi, quelli con storia sufficiente e i rinvii. Si applicano gli stessi controlli a un campione di origini distanti almeno dieci sedute, selezionate in ordine cronologico prima delle suddivisioni per periodo. Il CSV riporta le sole misure di catalogo dopo i controlli estesi ai panieri. I risultati si riferiscono a tutti gli eventi con esito nella finestra, comprese le azioni immediate.

Il confronto principale lascia fissi gli zeri obbligati di avvio e distribuisce le durate, compresi gli altri zeri, tra i soli eventi con otto previsioni concluse. Le colonne con suffisso esteso permettono la permutazione anche durante l’avvio. Nel primo caso il contributo degli zeri obbligati è sempre nullo e il denominatore include comunque tali occasioni.

Per la dispersione si sottraggono da ogni elemento le medie di riga e colonna e si riaggiunge la media generale. La somma dei quadrati di questi residui, divisa per il numero di elementi della diagonale meno uno, è la varianza della somma di una permutazione casuale. Per blocchi di una sola riga è zero. Si sommano le varianze dei blocchi, si prende la radice e si divide per il totale degli eventi. Il programma verifica le formule enumerando tutte le permutazioni di tre casi sintetici. Questa dispersione riguarda l’assegnazione casuale a stati fissi. Le date sovrapposte e la selezione delle regole sullo stesso storico impediscono di considerarla un’incertezza sul rendimento futuro.
