# PR3 · Replica privata e lettura dei dati

Il pacchetto Perseo_PR3_replica.zip comprende pr3, le dipendenze pr2 usate, gli aggregati, i registri simulati e le risposte numeriche archiviate. Gli undici archivi originali rimangono nella raccolta ETF. Le nove impronte storiche sono in pr2/ingressi.sha256, le altre due in pr3/fonti.sha256. La ripresa parte dal ramo research/perseo-et-20261214 alla revisione fe1c676819c0a8412377e6d00acfcde74016d785. Origini della logica e dei dati in [PR2](../pr2/README.md), [G8](../g8/README.md) e [G9](../g9/README.md).

Ambiente verificato Debian 13, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, g++ 14.2.0, GNU sha256sum e unzip. Estrarre il pacchetto in una directory di lavoro nuova e conservare una copia integra. Le impronte di private.sha256 verificano i file ricevuti prima di ricalcolare. SHA-256 di quel manifesto 1d4e55fe9bb27d49d4fc653285546685d1094153efbf467a803850707586b8a5.

```bash
sha256sum --quiet -c private.sha256
bash pr3/replica.sh /percorso/archivi/ETF
sha256sum --quiet -c pr3/risultati.sha256
```

Per una replica pulita bastano le directory pr2 e pr3 più private/tc/*_out.json. Il programma genera i dati intermedi, i sorgenti del motore e le librerie compilate. Sui dieci CSV di pr3/out il controllo è byte per byte nell’ambiente indicato. Gli archivi NumPy possono variare nella confezione. Per il rapporto HTML eseguire python3 pr3/rapporto.py seguito dall’URL HTTPS della directory pr3 della revisione e dal percorso di uscita.

## Audit

Il motore G8 parte dal simulatore G3. Applica la quota G6B anche quando un nome è trattenuto. Il controllo Python usa F13 con la stessa regola di rinvio e l’eventuale blocco degli incrementi di K. Gli stop restano in vigore. Un verificatore ricostruisce il conto e il limite delle esecuzioni per strumento e seduta. Sono verifiche interne. I segnali storici RQ, F e G9 provengono dalle stime G9 e dagli eventi G8 archiviati, senza un nuovo addestramento. L’uso di questi segnali su G6B è un trasferimento da Z. Il placebo applica l’esito decisionale precedente all’evento successivo.

TradingCalc workflow_run_portfolio_tearsheet 2.17.0 ha ricevuto esclusivamente la sequenza anonima di rendimenti giornalieri e i parametri periods_per_year 252, mar 0 e benchmark_sharpe 0. Le 14 richieste registrate in private/tc e le relative risposte sono state eseguite nella prima prova. La replica verifica quelle risposte e ricalcola localmente numerosità, rendimento annualizzato, volatilità annualizzata campionaria, massimo calo e Sharpe annualizzato semplice. Una nuova chiamata può produrre metadati differenti. La ripetizione locale non richiede una connessione.

## Indice dei risultati

TR.csv ed estero.csv contengono le nove regole per ciascuno dei sei scenari dei cataloghi completi. In c la partecipazione è del 10%, in v dell’1% con i costi base e in s dell’1% con costi superiori. Il suffisso indica il ritardo in sedute. In meta.csv il suffisso 12 richiede entrambe le aperture e la mediana usa il peggiore dei due margini di ogni metà. Le 30 metà per area sono 15 coppie complementari sovrapposte.

I campi r22, r47, r13, r69 sono rendimenti composti percentuali. I campi d22, d47 e d13 sono differenze in punti rispetto a G6B. calo13_fattore e delta_saldo_pct sono variazioni relative percentuali. log69 e log13 sono differenze di logaritmi moltiplicate per 100. I campi passa1, passa2, passa3, passa5 applicano la soglia corrispondente al singolo scenario. La scelta richiede almeno c1 e c2. In omissioni.csv i valori si riferiscono al percorso senza il singolo rinvio. euro_attribuiti è il saldo completo meno quello ricalcolato. Le differenze di TR sono in euro, USA in dollari ed EU in euro.

private/pr3 contiene i riepiloghi e le serie. I file *_full.npz espongono giorni, aperture mensili, piano indice, saldi per scenario e regola, ordini con suffisso o, eventi attuati con suffisso i e log-rendimenti con prefisso FULL. Nei file *_met.npz il prefisso è la metà del catalogo, il saldo ha suffisso y. Per gli identificativi e i prezzi servono le fonti originali. Nel CSV privato mesi le differenze logaritmiche sono in punti base. Questa replica non contiene eseguiti di un conto reale.
