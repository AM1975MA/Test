# TC13D · Durata legata alla debolezza ed effetto del conto

1 gennaio 2027. Estensione esplorativa decisa dopo TC13A–C. In TR con F8M e in USA con Conferma, in c2 tutti gli scarti negativi sui picchi avvengono in mesi senza un nuovo cambio. In EU il solo febbraio 2026 si muove in direzioni diverse in c2 e s2 anche con lo stesso piano di Z. Le differenze nel capitale e nelle posizioni possono persistere. Verificare anche senza assumere che la data del rientro basti a risolverle. Non usare calendario dei picchi nei segnali.

## Rientro

Mantenere F_PC. Misurare il deficit iniziale come valore negativo del saldo ponderato fra sedute positive e negative su 21, troncato a zero. Cercare una conferma positiva di F in base alla debolezza, senza vincolo di otto sedute.

- Deficit. Prima F positiva dopo un numero di segnali pari al deficit arrotondato per eccesso. Sensibilità con metà e doppio deficit.
- Accumulo. Prima F positiva per cui la somma delle F positive successive alla scelta copre la debolezza iniziale. Sensibilità a metà e al doppio della soglia. Se la debolezza iniziale è zero richiedere comunque un segnale positivo.
- Stabilità. Rientrare alla prima F positiva con più della metà delle letture positive nelle ultime cinque chiusure successive alla scelta, richiedendo una finestra piena. Sensibilità a tre e sette. Scadenza degli ultimi due segnali come in TC12.
- Controllo di calendario. Iniziare il controllo di F dopo un terzo, metà o due terzi dei segnali del mese, arrotondando in alto. Controllo di ampiezza diverso dalla selezione di una seduta fissa.

## Interazione con l'esecuzione

Ad affiancare il conto originale verificare due regole di quantizzazione del numero di quote, ad intero più vicino e ad intero superiore, solo per quantità obiettivo positive. Dimensionamento al 95% come in TC09, disponibilità di cassa, blocchi, prezzi e volumi invariati. Applicarle simmetricamente a Z, F8M, Conferma, Unanime, Progressivo, Scala8 e alle dodici durate sopra. Confrontare con Z sia originale sia ricalcolato con lo stesso arrotondamento, con calendario fisso originale. È un controllo di fragilità. Un successo col motore modificato non supera la verifica principale.

## Controlli

Su ogni combinazione tenere la soglia originaria, il confronto ordinario con F8M, c2 e s2 insieme e i due ritardi separati. Audit per ogni conto. Per F_PC F8M, F_PC Conferma, F_PC Unanime e F_A Progressivo_debole, ricostruire il peso alla vigilia e lo scarto di cassa, composizione e costi nei mesi forti al +10% di almeno uno scenario. Separare i mesi con e senza nuovo intervento. Verificare come cambiano saldi e scarti per picco variando il capitale iniziale del ±10% con medesimo motore e stessa cifra per Z e alternativa. Esaminare l'effetto sul picco perso più grave, senza selezionare il capitale migliore.

## Verifica della base di confronto

Prima dell’estensione, replica completa di TC13A–C e TC13R in cartella separata dai sette archivi, con 12 CSV e 6.129 array identici. Il controllo iniziale di TC13D si è fermato perché confrontava il tratto comune di Z arrotondato all'intero più vicino con Z per difetto. Si rigenera ogni volta Z su due colonne con la stessa quantizzazione e lo stesso capitale e si verifica su quattro colonne prima di confrontare le alternative. Nessuna tabella di quel tentativo utilizzata.
