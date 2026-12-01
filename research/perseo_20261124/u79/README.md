# Perseo U79 · Dove nasce il divario tra USA, Europa e Trade Republic

**Proposta.** U76 resta il riferimento comune. U78 con le 125 feature può essere congelata come candidata di confronto per il solo TR. La scelta del mercato meglio riuscito è ex post. Il CAGR TR passa dal 22,38% al 24,10% a 15 punti base e dal 16,97% al 18,61% a 30. A costo base il drawdown è −32,26% in entrambi i casi. La differenza stimata di CAGR ha un intervallo appaiato al 95% da −0,22 a +5,23 punti. In 5 periodi la differenza di rendimento logaritmico supera +10 punti base e in uno scende sotto −10. Sostituendo il rendimento del mese migliore con quello di U76, il vantaggio di CAGR scende da 1,72 a 0,72 punti. Neutralizzando i due migliori rimangono 0,19 punti. Sono sensibilità aritmetiche sullo stesso percorso. [Verifica della candidatura](results/PROMOZIONE.csv)

## Dalla rosa al conto

CAGR storico dal 2 gennaio 2020 al 13 novembre 2026. Le prime cinque righe sono portafogli diagnostici lordi con ribilanciamento mensile a pesi uguali. La coppia trasferita include il ripiego su un leader locale per ciascuna replica mancante. La riga successiva include anche la quota di diversificazione se mancano entrambe le repliche. Il conto U76 comprende il veto, i pesi, le protezioni, gli ordini e i costi. Per una quota priva di apertura il portafoglio diagnostico usa liquidità all'ingresso e l'ultima chiusura disponibile all'uscita. Il conto effettivo segue le regole U76 per gli ordini differiti. Ogni strumento resta espresso nella valuta dell'archivio. I riferimenti azionari presenti negli archivi hanno CAGR del 14,83% USA, 14,47% Europa e 14,79% TR. Questi riferimenti misurano il comportamento delle tre serie locali e non isolano il cambio spot.

| Stadio | USA | Europa | TR |
|---|---:|---:|---:|
| Tutti gli ETF idonei con punteggio locale | 9,38% | 7,64% | 7,43% |
| Primi 10 locali, o tutti se meno di 10 | 24,64% | 12,62% | 8,99% |
| Primi 2 locali | 45,17% | 23,31% | 15,82% |
| Coppia dopo il trasferimento USA | 45,17% | 27,81% | 29,77% |
| Coppia con il ripiego completo | 45,17% | 24,78% | 27,89% |
| Conto U76 netto, 15 pb per lato più 1 per ordine | 44,93% | 21,74% | 22,38% |

Il mercato USA offriva una distanza media mensile tra il 90º percentile dei rendimenti e la mediana di 5,4 punti, contro 3,5 in Europa e 3,9 su TR. La strategia USA parte anche da un modello di scoring diverso, OLC19 contestuale. Le due graduatorie locali in euro derivano da U19. L'impatto individuale di architettura e universo non è identificato dal solo confronto dei tre conti. Le commissioni spiegano una parte del livello assoluto. Mantenendo gli ordini osservati e riaccreditando le commissioni di ogni giorno al NAV successivo prima di concatenare i rendimenti, i CAGR lordi impliciti sono 53,19%, 26,84% e 29,13%. È un'attribuzione a ordini fissi, non un nuovo conto a zero costi. [Stadi](results/STADI.csv) · [Costi](results/COSTI.csv) · [Mesi](results/MESI.csv)

## Dove si perde precisione

Sui mesi completi con tutti i dieci esiti osservabili (USA e TR 82, Europa 75), la frazione dei due migliori della rosa individuati dalla coppia scelta è 24,39% USA, 26,67% Europa e 20,73% TR. La correlazione media di Spearman tra punteggio e rendimento successivo nella rosa è +0,070 USA, +0,079 Europa e −0,022 TR. La differenza appaiata TR meno USA è −0,092, intervallo 95% da −0,178 a −0,005. Questi intervalli sono esplorativi per singolo confronto. Il percentile medio raggiunto dai primi due locali sull'intero paniere valutabile è 60,6 USA, 57,8 Europa e 45,5 TR.

La rosa di dieci contiene il 37,20%, 34,00% e 15,24% dei due vincitori ex post dell'intero universo locale con punteggio, sui mesi con i dieci esiti e almeno il 90% dell'universo valutabile. È un compito molto diverso su circa 1.226 candidati TR al mese e 149 USA. Per controllare la differenza di universo abbiamo valutato i due modelli sugli stessi strumenti EU/TR a parità di quotazioni finali europee. In 77 mesi, con 107–137 strumenti idonei in comune, la coppia del ranking EU rende in media 2,34% lordo al mese contro 1,05% del ranking TR. La differenza TR meno EU è −1,28 punti (intervallo appaiato −2,37 a −0,19). La correlazione di rango sull'intera lista comune è persino più alta per il modello TR, +0,054 contro +0,014. La perdita si concentra nella scelta delle prime posizioni. Il rendimento usa la prima apertura EU disponibile dopo che entrambi i mercati hanno deciso. [Ranking](results/RANKING.csv) · [Stessi strumenti](results/CONFRONTO_COMUNE.csv) · [Date e coperture](results/STRUMENTI_COMUNI.csv)

## Quanto aiuta la replica USA

Nel replay completo con due posizioni iniziali affidate al ranking locale, a parità di esecuzione e protezioni e con il veto riaddestrato sul proprio percorso, l'Europa passa a 22,02% di CAGR e −29,87% di massimo drawdown (U76 21,74% e −32,18%). TR scende a 15,54% e −38,78% (U76 22,38% e −32,26%). Tra 1º luglio e 13 novembre 2026 la sola selezione locale TR perde l'1,24% contro il −6,35% U76, ma il drawdown locale arriva a −29,11% contro −16,10%. Il miglior rendimento finale di questo breve periodo è accompagnato da una perdita intermedia maggiore. Sono stati verificati tutti i 263 acquisti EU e 343 TR a costo base, e quelli a costo doppio.

Sugli 83 ribilanciamenti il modello trova entrambe le repliche USA 24 volte in Europa e 51 sul TR. Le perde entrambe 26 e 9 volte rispettivamente. Nelle gambe con rendimenti osservabili sui mesi completi, il rendimento medio della scelta locale rispetto al proprio riferimento azionario perde circa 0,42 punti al mese rispetto al corrispondente eccesso del leader USA se la replica europea è ammessa, e 1,78 punti se interviene il ripiego locale. Su TR i valori sono 0,39 e 2,54 punti. Le date appartengono a gruppi diversi, quindi la misura descrive dove si verifica la perdita. I due riferimenti già presenti nell'archivio riducono la componente di mercato comune senza ricostruire un cambio intraday. [Replay locali](results/CONTO_LOCALE.csv) · [Trasferimenti](results/REPLICA.csv) · [Singole gambe](results/REPLICA_MENSILE.csv)

## Anomalia del calendario europeo

Per cinque decisioni di gennaio, 2020, 2021, 2022, 2025 e 2026, i 145–163 punteggi diventano 5–7 scelte idonee perché quasi tutti gli ETF mancano della chiusura del 31 dicembre, pur avendola nella seduta precedente. Sui cinque episodi, ammettere anche l'ultima chiusura delle due sedute passate porta gli idonei a 145–163 e cambia tutte le coppie. La media mensile della coppia locale lorda passa da −0,84% a −2,85%. Un mese migliora e quattro peggiorano. È una prova diagnostica sulla coppia a pesi uguali. Operativamente ogni acquisto richiederebbe comunque un'apertura reale e la verifica dell'ammissione del singolo ETF. A giugno 2020 mancano inoltre molte aperture nella seduta di confine, quindi due intervalli europei non entrano nelle metriche a dieci esiti. [Confronto per data](results/CALENDARIO_EU.csv)

## Passo di ricerca

Conserverei il trasferimento USA come riferimento per TR. Confronterei, alla stessa data e sullo stesso universo di ETF acquistabili, la coppia trasferita con una coppia prodotta da un modello locale addestrato esplicitamente sulla scelta dei primi due e sul loro vantaggio economico netto. Per l'Europa la prima domanda riguarda quali esposizioni ad alto rendimento entrano nella rosa. Per TR la graduatoria deve anche saper distinguere le prime posizioni tra strumenti già comparabili. Congelare prima i due modelli e le regole di confronto, poi giudicarli su nuovi dati. Il codice non introduce ETF destinatari prestabiliti.

Il replay usa solo date fonte precedenti agli ordini e addestramento del veto con etichette già maturate. Tutti i candidati dei portafogli diagnostici sono fissati prima di leggere i rendimenti. Le metriche sui vincitori usano gli esiti solo per valutare. Restano i limiti U76 sulle quotazioni point-in-time, le ammissioni storiche del broker e la calibrazione di alcune soglie sul 2017–2022. Gli intervalli usano diecimila bootstrap appaiati per blocchi circolari di sei mesi e non correggono la selezione fra tutte le versioni storiche.

## Riproduzione

Usare la radice di lavoro ricostruita con U76 e U78 e le rispettive cartelle work76 e work78. Dai percorsi di lavoro iniziali eseguire il replay locale per i due mercati, poi i due script di analisi. Sono necessarie le dipendenze documentate in U76.

```sh
U79=/percorso/al/clone/Test/research/perseo_20261124/u79
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$U79/replay_locale.py" EU
python "$U79/replay_locale.py" TR
python "$U79/diagnosi.py"
python "$U79/controlli.py"
```
