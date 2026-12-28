# W28 · Una strategia per i tre cataloghi completi

28 dicembre 2026 · Chat ETF «la miglior strategia possibile» con libertà di operare su tutti i ticker. [Piano iniziale](https://github.com/AM1975MA/Test/blob/a808b5121fceed4d9955d6b44799b92d8f5ee868/research/perseo_20261124/et/w28/PIANO.md) · [Quantità di vigilia](ESECUZIONE.md) · [Estensione delle graduatorie](https://github.com/AM1975MA/Test/blob/de924a582e3f1fd8c6ee732313104239ace4609a/research/perseo_20261124/et/w28/APERTURA.md) · [Capienza anche in uscita](https://github.com/AM1975MA/Test/blob/4a2df67d9f1244bef54bdee3e831daf924006f18/research/perseo_20261124/et/w28/CAPIENZA.md) · [Riscontro separato](audit.txt).

**Scelta di ricerca.** Fra le tre versioni con copertura estesa preferisco BP perché massimizza il CAGR del mercato più debole nel confronto storico. Mantiene il vantaggio su D in tutti i cataloghi completi anche ritardando l’esecuzione di una seduta. La contropartita è un calo massimo peggiore di 4,43 punti su TR e di 1,26 punti in EU. Non supera il criterio di robustezza. Rimangono invariati il riferimento Ridge 0,1 + UNICA e il protocollo prospettico W21-N. Nessun ordine reale.

## 1. Quali ETF hanno potuto competere?

[Copertura con estensione](est_copertura.csv). Tutte le linee dei cataloghi W17 entrano nel controllo di disponibilità. Il conteggio è per mercato, con sovrapposizioni di ISIN. Le quattro linee prive di quotazioni sono due strumenti presenti sia in TR sia in EU. Una riga disponibile almeno una volta non è necessariamente negoziabile in tutti i mesi.

| Area | Linee | Con prezzi | Ridge standard almeno una volta | Ridge estesa almeno una volta | Acquistati BP |
|---|---:|---:|---:|---:|---:|
| TR | 1.848 | 1.846 | 1.638 | 1.846 | 55 |
| USA | 76 | 76 | 76 | 76 | 34 |
| EU | 159 | 157 | 155 | 157 | 31 |

La prima graduatoria di soli prezzi L richiedeva anche tutti gli estremi osservati. [Copertura L](copertura.csv) di 1.632, 76 e 155 linee. Il problema della copertura ha motivato W28B dopo la lettura dei risultati iniziali. Le 210 linee ulteriori possono superare quelle regolari. Nei tre cataloghi completi nessuna linea sempre esclusa dalla vecchia Ridge arriva a un acquisto BP. Questo accade invece in 5 panieri TR e 12 EU. La graduatoria estesa permette anche a un titolo già visto di concorrere in mesi prima esclusi. Rispetto a B, BP modifica una delle 102 coppie mensili Ridge in TR e una in EU, aggiungendo un acquisto su un nome diverso in ogni area. Negli USA i conti restano identici.

### Regole per riprodurre BP

1. **Universo.** Tenere separati i tre conti. Nessun elenco di temi o vincitori. Alla seconda seduta del mese usare le ultime 127 chiusure precedenti. Il modello regolare richiede l’ultima chiusura e 100 differenze valide. Una serie discontinua con ultima chiusura, almeno 21 chiusure e almeno una nelle prime otto sedute entra a sua volta in graduatoria. Niente prezzi inventati per generare ordini o target di apprendimento.
2. **Punteggi.** Ridge come in [W23](../w23/README.md). Tre penalità 0,1, 0,01 e 1. Rendimenti log a 5, 21, 63 e 126 sedute, due volatilità, distanza dal massimo, rischio negativo e frequenza dei rialzi. Rendimento obiettivo a 21 sedute con cinque ulteriori di attesa. Stima espansiva per paniere sulle serie regolari. Per le aggiuntive, misure sugli intervalli realmente osservati e confronto con la distribuzione regolare del mese, attenuazione del punteggio per la radice della quota di chiusure valide. [Codice dei ranghi](apertura.py).
3. **Voto.** Tre gestioni per ciascuna delle tre Ridge più quattro percorsi storici. Ogni coppia distinta ha lo stesso voto prima delle uscite. Sommare il sostegno ricevuto da ogni nome dopo le uscite. Trattenere i due principali con peso proporzionale al sostegno. Con due posizioni attive il budget è intero, con una è dimezzato. Conservare gli obiettivi precedenti se composizione e posizioni attive restano invariate ed entrambi gli scostamenti sono al massimo cinque punti. Continuano a operare i limiti di rischio, gli stop e i rientri giornalieri del nucleo D. [Regole comuni](strategie.py).
4. **Protezione.** Stop del 5,5% modificabile dal freno ET12 fino al 12%, stimato ogni mese solo con eventi ammessi della stessa partizione, segnali precedenti ed esiti a cinque sedute già osservati. Il calcolo S11 è trimestrale. Lo stop e S11 combinano le tre aree della stessa metà. Nessuna esposizione a leva. Tutte le regole agiscono su un conto unico per mercato.
5. **Esecuzione.** 10.000 EUR per TR ed EU e USD per USA. Quote intere sul 95%, ticket di un’unità e 15 punti base per lato, 10 in più sugli stop. TR nominale con dividendi separati, serie rettificate altrove. Valorizzazione alle aperture prima degli ordini, ante imposte. Il calo infragiornaliero può essere maggiore. La simulazione di confronto calcola quantità e prezzo alla medesima apertura. I controlli di vigilia e capienza sono separati.

## 2. Quale componente ha generato il vantaggio?

[Classifica iniziale](classifica.csv) · [Conti](cataloghi.csv) · [Scarti appaiati](confronti.csv) · [Mediane e code](panieri.csv) · [Criteri](criteri.csv). Gennaio 2024–ottobre 2026, saldo finale all’apertura del 2 novembre. Il minimo fra i tre CAGR dei cataloghi era il criterio esplicito, con calo massimo entro il 25% in base e rendimento positivo in ritardo, nello stress e fino al 2025. Questo limite di calo è uno schermo sui risultati del passato, senza garanzia futura.

| Regola | TR | USA | EU | Peggior calo |
|---|---:|---:|---:|---:|
| R, Ridge 0,1 + UNICA | 28,33% | 9,56% | 21,87% | −30,18% |
| D con stop isolato | 54,52% | 46,56% | 27,23% | −20,54% |
| F, budget standard | 66,71% | 55,35% | 30,35% | −24,94% |
| B, F con banda | 66,66% | 55,39% | 30,37% | −24,94% |
| G, B con un quarto di W11 graduale | 68,14% | 62,25% | 28,29% | −24,33% |
| N, miscela annidata di B e L | 56,28% | 46,92% | 25,20% | −22,23% |
| BA, anche la stima usa serie discontinue | 70,07% | 55,39% | 25,19% | −24,81% |
| VA, BA con controllo di volatilità | 61,74% | 49,81% | 25,08% | −21,45% |
| BP, apertura della graduatoria con stima standard | 65,93% | 55,39% | 30,20% | −24,97% |

Le ultime tre versioni sono esplorative, successive a W28. I risultati più elevati per i singoli mercati vengono da ricette diverse. Combinarne i massimi produrrebbe una prestazione irrealizzabile ex ante.

- **Capitale.** A nomi e protezione invariati, F meno D vale +12,19 punti annui TR, +8,79 USA e +3,12 EU. L’aumento della quota investita spiega quasi tutto il vantaggio storico. Su TR peggiora il calo di 4,40 punti.
- **Banda.** C meno D e B meno F isolano la stessa modifica con i due budget. B elimina 15 ordini su 683 nei tre cataloghi rispetto a F. Gli scarti di CAGR di B rispetto a F sono inferiori a 0,05 punti in valore assoluto. Fra le 16 regole iniziali B ha il minimo CAGR più alto anche senza imporre vincoli. Il distacco da F è trascurabile.
- **Prezzi e adattamento.** L da sola dà 3,72% TR, −0,98% USA e 6,10% EU. Le combinazioni A e J riducono il rendimento dei nuclei D e B. N sceglie ogni mese una quota fra 10% e 40% dai soli [conti interni](pesi.csv) di base e ritardati. Contiene il calo su TR rispetto a B ma costa 10,38 punti annui e porta gli ordini da 238 a 581. W27 sui rimbalzi è un esperimento distinto e non alimenta il risultato.
- **Apertura.** BP rispetto a B costa 0,74 punti TR, zero USA e 0,18 EU. BA cambia anche la stima e 44 coppie su 102 su TR, 27 su EU. L’aumento TR è accompagnato da un calo di oltre cinque punti in EU. La versione VA limita la volatilità usando il conto interno, con esposizione ridotta senza leva.

## 3. Quanto regge BP?

[Livelli](est_risultati.csv) · [Differenze](est_confronti.csv) · [Rendimenti mensili](rendimenti.csv) · [Picchi e minimi](rischio.csv) · [Saldi](est_curve.csv). I saldi includono i costi della simulazione e le posizioni residue. L’anno 2026 comprende dieci mesi.

| Area | Saldo base | MaxDD | Sharpe | CAGR 2024–25 | CAGR con ritardo | CAGR stress W23 |
|---|---:|---:|---:|---:|---:|---:|
| TR | 41.993 € | −24,97% | 1,83 | 39,63% | 57,78% | 34,65% |
| USA | 34.872 $ | −18,51% | 1,94 | 48,88% | 48,15% | 40,01% |
| EU | 21.123 € | −11,46% | 1,62 | 26,07% | 25,77% | 17,55% |

Il catalogo TR scende da 51.822 € a 41.993 € nell’ultimo mese, −18,97%. Il massimo calo su TR si verifica tra il 2 dicembre 2024 e il 22 aprile 2025. L’elevato CAGR non rappresenta una crescita regolare.

| Area | CAGR mediano sui 30 panieri | Peggior calo singolo | Scarto vs D e vittorie | Scarto vs R e vittorie |
|---|---:|---:|---:|---:|
| TR | 35,33% | −42,64% | +4,28 punti, 24/30 | +14,52 punti, 25/30 |
| USA | 25,02% | −44,68% | +3,44 punti, 26/30 | +15,35 punti, 27/30 |
| EU | 15,30% | −21,15% | +2,77 punti, 27/30 | −1,14 punti, 13/30 |

Scarti appaiati calcolati prima della mediana. Le 15 partizioni di famiglie in due metà sono sovrapposte fra loro. Contro R, sui panieri TR con una seduta di ritardo fino al 2025 lo scarto mediano è −1,74 punti. Su EU completo, togliendo i tre mesi più favorevoli a BP contro R restano −0,15 punti log cumulati. Nessun modello iniziale supera l’intero criterio. Nelle estensioni [tutti i 50 intervalli stimabili su 54](est_intervalli.csv) comprendono zero. Quattro degeneri. [Famiglia iniziale](intervalli.csv) con 144 confronti, nessun limite inferiore positivo. Diecimila ricampionamenti sincronizzati su tutte le aree e i panieri, blocchi circolari di sei mesi, massimo standardizzato per famiglia. Bande descrittive al 95% senza ristima. La selezione dopo aver studiato queste date rende necessaria una verifica prospettica.

## 4. Quanto incide la possibilità di eseguire gli ordini?

[Vigilia](vigilia.csv) · [Capienza](capienza.csv) · [Confronti appaiati](cap_confronti.csv). La simulazione base BP supera il volume della giornata in 6 casi titolo-seduta TR e 2 EU, con un ulteriore volume mancante su TR. L’ipotesi del 10% è un test di sensibilità. Non si presume che il broker offra quel volume o che il prezzo d’apertura resti disponibile.

| BP su conti completi, CAGR | TR | USA | EU |
|---|---:|---:|---:|
| Quantità al prezzo di chiusura precedente | 65,34% | 54,31% | 30,16% |
| Quantità di vigilia, limite 10% anche su vendite e stop | 64,38% | 54,30% | 29,08% |
| Idem, ritardo di una seduta | 48,72% | 47,95% | 24,34% |
| Ritardo, 30 pb per lato, 50 pb extra sugli stop e limite 1% su entrambi i lati | 23,66% | 39,47% | 11,01% |

W23 stressa i soli acquisti rispetto al passato. W28C impone la capienza a tutte le operazioni sommando le quantità assolute dello stesso titolo nella seduta. Mediana delle 20 sedute passate per limitare la richiesta. Volume del giorno usato soltanto per simulare la quota eseguita dopo la proposta. Senza volume non si esegue. Le vendite rimaste in coda conservano il rischio e possono far superare temporaneamente due posizioni. Su TR al 10% due stop risultano incompleti nella seduta e alla fine resta una vendita in coda. Sullo stress più forte BP perde 0,89 punti annui rispetto a D nei panieri TR, con 13 vittorie su 30. Questa simulazione non ricostruisce un portafoglio liquidato né un book effettivo.

## Controlli e replica

Le stime interne terminano alla prima apertura del mese precedente, ordini di tale apertura esclusi. Nelle 3.162 finestre si osservano almeno 18 sedute di distacco. I controlli sui tempi, sui titoli ammessi e sul capitale hanno superato le verifiche. La seconda esecuzione in una directory preparata separatamente ha riprodotto esattamente le 23 impronte dei risultati pubblici e le 387 private. Sono stati ricontrollati anche i 1.116 conti di W23, le coppie BP e i pesi di N da dati troncati e 930 esecuzioni senza vincoli del motore di capienza contro quello di vigilia. Restano da verificare la disponibilità storica delle linee, l’origine di U109, F7, U76 e degli altri segnali comuni, orari e negoziabilità sul broker. Nessuna prova su mesi nuovi. Tenere BP separata dai modelli precedentemente congelati.

- Per la replica completa partire da una directory contenente W28 e dai 17 archivi privati di [input.sha256](input.sha256) in un’altra directory. Eseguire `bash W28/replica.sh /percorso/archivi`. Solo se è già presente l’ambiente verificato W23 si può aggiungere `--preparato`. Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++ C++17, unzip. JOBS regola il parallelismo. Per il PDF usare `python W28/rapporto.py` con ReportLab e Inter.
- Nel pacchetto privato sono inclusi i risultati e i programmi W28. Per controllarli dopo l’estrazione eseguire `sha256sum -c W28/esiti.sha256 W28/privati.sha256`. I dati sorgente storici rimangono nei 17 archivi precedenti. In `privato/` si trovano `titoli.csv` per l’ammissibilità, `variazioni_obiettivi.csv` per le proposte, `ordini_cataloghi.csv` per i movimenti base e `bp_esecuzioni.csv` per i movimenti con capienza. Le matrici dei singoli conti contengono gli ordini e i saldi di ogni simulazione. Programmi di ricerca su dati storici, senza connessione al broker.
