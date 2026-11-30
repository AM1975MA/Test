# Perseo U69 · Ranking e selezione locale

[Rapporto](RAPPORTO_PERSEO_U69.md) · [PDF](RAPPORTO_PERSEO_U69.pdf) · [Protocollo principale](PROTOCOLLO.md) · [Nota sui calendari](NOTA_DATI.md) · [Seconda prova esplorativa](PROTOCOLLO_ADATTIVO.md).

## Riproduzione

Preparare la directory di replay, i file prezzi e gli archivi di [U62](../u62/README.md). Oltre ai suoi input, occorrono il prices.npz di [U64](../u64/README.md), il file U55 dei punteggi europei, USA_SCORES.csv.gz dell'archivio OLC99_Economic_Top10_Allocazione_20261112_VERIFICATO.zip e LOCAL_SCORES.csv.gz di PERSEO_U40_PREVISIONI_EU_TRADE_20261127.zip. Estrarre questi ultimi due membri nella directory review_src conservandone il percorso interno dall'archivio. I rispettivi elenchi e gli hash sono in [INPUTS.sha256](INPUTS.sha256). Le griglie trimestrali o i dati odierni di un fornitore diverso possono cambiare gli esiti.

Dalla directory di replay U62, con Python, NumPy, pandas e SciPy, usare i percorsi effettivi. Le sole verifiche su archivi pubblicati si eseguono anche senza dati di prezzo con verifica.py senza opzioni.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python "$U69/studio.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
python "$U69/adattivo.py"
python "$U69/verifica.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
```

[panieri.py](panieri.py) costruisce rappresentanti, cluster e variabili. [studio.py](studio.py) ordina il paniere prima di consultare gli esiti della data. [statistica.py](statistica.py) confronta i metodi a date appaiate. [adattivo.py](adattivo.py) ricostruisce anche la scelta progressiva fra esperti. I protocolli sul ramo precedono rispettivamente il calcolo dei primi esperimenti e quello della successiva prova adattiva. Le sigle GEN e FIN distinguono la graduatoria generale e la graduatoria dopo il riordino dei primi dodici.

## Campione e misure

I 21 intervalli di seduta nelle etichette settimanali decorrono dalla prima esecuzione successiva al segnale. La composizione, i rappresentanti e i cluster per questi esempi sono gli ultimi mensili disponibili alla relativa data. L'ETF deve anche superare i filtri di continuità dei prezzi in quel momento. Due esempi vicini possono condividere parte dello stesso mese. Ogni data entra con lo stesso peso nella regressione. Gli esempi non sono conteggiati come altrettanti mesi indipendenti. Le date del confronto sono le 34 rotazioni effettive di ciascun paniere. Ogni modello incontra il medesimo riferimento locale. La ricostruzione delle graduatorie di tutte le famiglie negli USA ed Europa integra i due archivi originali con le code U55 e OLC100 come U60. Sono escluse dall'ordine le famiglie prive di punteggio nativo, che contano comunque nella soglia del quarto locale se hanno un esito. Su TR tutti i punteggi della base coincidono con U67.

La penalità e le finestre restano uguali nei tre mercati. Il modello ANALOGHI usa i 40 precedenti più simili; per le famiglie con poca storia l'ordine converge verso i compagni del cluster e quindi verso la media locale. GRUPPI pesa separatamente le stesse variabili per prevedere percentile e appartenenza al quarto superiore. Entrambe le varianti combinano i ranghi della prima previsione con quelli della base, e in FIN impiegano la seconda previsione per riordinare i primi dodici. La soglia di score per il veto di sostituzione si applica al centro del punteggio combinato. Le parità di punteggio usano il rango medio per Spearman. In ogni mese il portafoglio attivo ha due cluster noti e differenti.

I file RANGHI contengono nomi, famiglie, rappresentante (-1 se assente), cluster, ordini interi (0 se assenti), doppi ranghi medi crescenti per le correlazioni e due esiti percentili per famiglia. MESI registra copertura e risultati delle singole coppie. SINTESI contiene tassi, Spearman, presenza nel Top 10 e rendimento lordo medio. In DELTA gli intervalli lo/hi sono marginali, sim_lo/sim_hi sono simultanei sulle dodici differenze primarie (due metriche, tre mercati, due candidati completi). I campioni di sei mesi usano gli stessi mesi per tutti i mercati. SVILUPPO_ESPERTI e ADATTIVO_SCELTA rendono verificabile quali esiti erano utilizzabili a ogni decisione. L'ordine adattivo si ricostruisce spostando i due nomi dell'esperto prescelto in testa all'ordine generale scelto. Gli archivi dei ranghi permettono il confronto con altre ipotesi, ma costituiscono ormai dati di sviluppo.

## Identità delle famiglie

[FAMIGLIE.csv](FAMIGLIE.csv) contiene tutti i ticker originari USA ed Europa. Per l'Europa la normalizzazione eredita i codici di famiglia U64 o usa indice e copertura del catalogo europeo. Le quotazioni locali aggiuntive sono state ricondotte all'ISIN tramite emittente o borsa. Per USA si aggregano gli indici identificati come equivalenti da OLC108 e le due coppie SPY/IVV e GLD/IAU. In entrambi i mercati un ulteriore controllo storico rimuove le serie quasi identiche. Il primo rappresentante ammissibile è quello con la storia osservata più antica, con spareggio alfabetico. Questo controllo può sia unire serie distinte che si sono mosse quasi identicamente, sia lasciare separati cloni con orari di valorizzazione diversi. Su TR vengono utilizzate le famiglie e i rappresentanti esatti della graduatoria U64, senza proiettare i nomi USA nel conto TR.

[Borsa Italiana, dati della quotazione UTI](https://www.borsaitaliana.it/borsa/etf/scheda/LU1834988864-ETFP.html) · [Esempio di quotazione su Amsterdam](https://www.borsaitaliana.it/borsa/etf/scheda/IE00B0M62Y33-XAMS.html?lang=it) · [Riferimento metodologico sui precedenti simili in previsione](https://www.federalreserve.gov/econres/feds/macroeconomic-forecasting-in-times-of-crises.htm).
