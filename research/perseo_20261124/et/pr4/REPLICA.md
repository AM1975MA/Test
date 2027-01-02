# PR4 · Guida alla replica privata

La prova parte dal confronto PR3 alla revisione b1c8655b0938ad25d007166ed3f4e996d7fd6876. Il pacchetto Perseo_PR4_replica.zip comprende il codice pr4, le dipendenze pr2 e pr3 usate, gli aggregati e i dettagli privati. Il manifesto priv4.sha256 ha SHA-256 e0ce5eb6bcf4cf4008e76f7cd39da1e234c25ffc06b6f81e90034fd5636fd17a. Prima di ricalcolare, conservare l’originale e verificare la copia.

Occorrono i 13 archivi originali già in ETF. Nove sono elencati in pr2/ingressi.sha256, G8 e G9 in pr3/fonti.sha256, F17 e F23 in pr4/fonti.sha256. Ambiente verificato Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++ 14.2.0, GNU sha256sum e unzip. Il percorso assoluto dopo replica.sh è la cartella degli archivi.

```bash
sha256sum --quiet -c priv4.sha256
bash pr4/replica.sh /percorso/archivi/ETF
sha256sum --quiet -c pr4/risultati.sha256
```

Per una ripetizione pulita bastano il codice, gli input pr2 e le 15 risposte priv4/tc/*_out.json. Il programma costruisce i dati intermedi, ripristina il controllo PR3 e ricalcola i registri simulati. La seconda esecuzione dei calcoli ha restituito gli stessi 15 CSV pubblicabili. Per generare il rapporto passare a python3 pr4/rapporto.py l’URL della directory pr4 sulla revisione desiderata, con barra finale, e il percorso HTML di uscita.

## Serie e calcoli

Il primo archivio confronta 42 serie in [storico.csv](out/storico.csv). F13, G3, PR2, I150 e G6B sono ricalcolati. G8 e G9 usano le serie di conto originarie verificate nel progetto, PR3 è ricostruita a parte. Le otto serie [F26](out/f26.csv) sono ricalcolate sul conto originario F26, inclusi lo stato di stallo e la scelta dell’osservatore. In v2 sono usati i modelli congelati e gli stessi osservatori di F26 con gli attriti di v2. Le 50 serie hanno 46 saldi giornalieri distinti come interi percorsi arrotondati a sette decimali. I confronti sono entro l’area TR. Non si confrontano saldi in valute diverse.

PR4 usa il motore PR3 e i controlli contabili di F23. Le operazioni sui cataloghi completi sono confrontate in Python e C++. G6B, RQK e K su TR sono verificati rispetto a PR3 e le sostituzioni di W sono riprodotte dal codice di G3 sui tre cataloghi interi. Per ogni area ci sono 6 scenari, 15 regole e 31 cataloghi. Le sigle c, v, s indicano volume 10%, volume 1% e volume 1% con costi maggiorati. I suffissi 1 e 2 indicano le sedute di ritardo.

| Sigla | Regola |
|---|---|
| G6B, RQK, K | Base di sviluppo, base con rinvio e filtro K, base con solo filtro K |
| W, WI, WB | Piano W originale con quote indice di Z, I150 o G6B |
| WBK | WB con il filtro sui piccoli incrementi K di PR3 |
| RC, WRC | RQK con rinvio consentito solo per l’uscente vendibile entro l’1% della mediana nota, con nomi G6B o W. Nessun rinvio sui nomi nuovi per il modello |
| pRC, pWRC | Controlli con condizione di vendibilità invertita |
| FB, FWB | Identificativi F26-F con i pesi G6B, senza e con W sugli altri nomi. In caso di conflitto ha precedenza il piano di F26-F |
| FBK, FWBK | Le due versioni precedenti con K |
| WZ2, WB2 | Controlli separati sui tre cataloghi interi, con modifica del conto che dimensiona i cambi W |

I campi r22, r47, r13, r69 sono rendimenti composti in percentuale. d22, d47 e d13 sono differenze in punti rispetto a G6B. calo13_fattore e delta_saldo_pct sono variazioni relative percentuali. passa2 richiede la soglia del 2% del piano PR3, 22 positivi, 47 sopra G6B e compensazione sui 69 se necessaria. obiettivo richiede anche 47 sopra RQK. Il campo d47_rqk è la differenza in punti sui 47 rispetto a RQK. Il controllo non entra fra i candidati.

Il residuo di vendita è rilevato prima delle uscite protette. Valori richiesti e residui sono al prezzo precedente e possono ripetersi per più giorni. Le giornate con richieste non eseguite su entrambi i lati non indicano che una specifica vendita abbia impedito un determinato acquisto. L’analisi per episodi e i registri delle richieste incomplete sono separati dai saldi. I dati sono simulati.

## Dati privati

priv4 contiene le curve e gli ordini nei file NPZ per area e gruppo. Chiavi delle serie complete formate da scenario e regola, suffisso o per gli ordini, stat per i contatori. Nei sottocataloghi le chiavi hanno il prefisso del gruppo, nessun suffisso per i rendimenti logaritmici, y per il saldo e o per gli ordini. I riepiloghi privati principali sono completi.csv, mesi.csv e parti.csv. identificativi.csv ed esposizioni.csv permettono di risalire ai sostituti. Le coppie simulate sono ricostruite dai dati di catalogo archiviati, senza una verifica della negoziabilità effettiva a quelle date.

Il controllo TradingCalc workflow_run_portfolio_tearsheet 2.17.0 è stato eseguito su 15 serie numeriche anonime TR v2. Parametri periods_per_year 252, mar 0 e benchmark_sharpe 0. La ripetizione locale confronta le richieste ricalcolate con le risposte archiviate e verifica numerosità, rendimento annualizzato, volatilità annualizzata campionaria, massimo calo e Sharpe annualizzato semplice. Non effettua ulteriori chiamate. Le bande usano 4.999 ricampionamenti circolari appaiati per blocchi di sei mesi su 82 osservazioni con seme 20270102 e massimo scarto standardizzato. Non correggono per tutto lo storico della ricerca Perseo.
