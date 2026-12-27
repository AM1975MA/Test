# Verifica, replica e dizionario

27 dicembre 2026 · W13 · La verifica è un autocontrollo con codice contabile distinto e una replica tecnica sullo stesso archivio. Mancano osservazioni indipendenti.

1. Ricostruiti 206 aggiornamenti Ridge con ricalcoli su dati troncati e perturbati, controlli delle scadenze e confronto con le coppie W06. La distanza minima fra ultimo obiettivo Ridge ed esecuzione è 18 sedute su TR, 17 in USA, 18 in EU. Ricalcolate le 269 coppie U109 dai registri MOMENTUM_2020 e dai dati archiviati, con 179 conferme al taglio di giugno 2024. Predittori, anagrafiche e segnali antecedenti dipendono in parte dagli archivi di origine.
2. Ricostruita F7 e verificata fino a tre tagli storici. Ripetuta la calibrazione sui 54 mesi da maggio 2022 con proposte disponibili, mascherando gli esiti non ancora maturati a inizio mese e confrontando tutti i piani della regola CAL_MEAN_DD0 fino a quel mese. Aprile 2022 non ha proposte da calibrare. Le quattro sostituzioni TR sull'intero storico comprendono due eventi nel 2023. Nessuna in USA o EU. Gli input di previsione di queste calibrazioni sono quelli archiviati di W09. Una valutazione aggiornata dei dati originali pubblicati in ogni data resta aperta.
3. Ristimato lo stop ET08 su storico senza Q, verificati tre tagli per mercato e la precedenza delle scadenze. Riconciliati gli obiettivi originari di entrambe le gestioni e 36 conti W10 a dimensionamento all'apertura. Per la prova si dimensiona alla vigilia. Su ogni area e ciascuna delle 34 origini, il test sui due selettori rigenera i bersagli con calendario troncato anche dopo aver alterato dati di prezzo futuri, coppie successive e segnali di trailing successivi. La perturbazione non risale alla costruzione di tutti i dati esterni. Il piano EU del 2 novembre 2026 è escluso perché l'apertura finale serve soltanto a valutare.
4. Le simulazioni interne si arrestano prima del mese esterno e coincidono sui prefissi di patrimoni e ordini. I conti principali e il selettore completo sono ripetuti in base su 33 prefissi per area. Lo script verifica.py ricostruisce i saldi dai registri degli ordini, con prezzi, stop, cassa, dividendi, metriche, filtri e scelte dai punteggi. Confermati 873 conti e 151.160 movimenti, errore massimo inferiore a 0,00000000004 unità locali. Le 1.122 scelte includono le selezioni condizionate e il supplemento. Sono 102 i mesi-mercato esterni e 34 i mesi di calendario. Le 31 impronte degli esiti coincidono in due esecuzioni. Non sono campioni aggiuntivi.
5. Le 30 bande sono simultanee sui confronti programmati. Gli approfondimenti sulla liquidità e sulle revisioni sono esplorativi. Le verifiche misurano la coerenza con le fonti congelate. Restano rischi di sopravvivenza, scelta dei modelli su storico già esaminato, dati riveduti, ammissioni TR ed esecuzione. Non sono disponibili prove di negoziazione sul broker.

## Riproduzione

Dalla radice della replica privata W12 ripristinare W09, W10 e W12 e gli input indicati in W12/replica.md. Per un ripristino completo seguire prima W09/replica.sh e W10/replica.sh in una radice separata. In GitHub le cartelle sono minuscole, nel lavoro locale usare W09, W10, W12 e W13. Occorrono Python 3.12, pandas 2.2.3, NumPy 2.3.5, SciPy, zstandard, gli altri requisiti di W09 e g++. La generazione HTML usa Pandoc.

Eseguire dalla radice con gli archivi riservati ripristinati.

```bash
bash W13/origini.sh
bash W13/replica.sh
python W13/rapporto.py
```

Le impronte di fonti, dati ed esiti sono in fonti.sha256, esiti.sha256 e W12/fonti.sha256. I file delle quotazioni rimangono nella raccolta privata. Gli ordini simulati riportano l'indice assoluto di seduta e di strumento nelle griglie W09 senza Q. I CSV aggregati conservano l'area. Le colonne CAGR, DD, vol, esposizione e quote di volume sono frazioni. I logret sono logaritmi naturali. La colonna costi comprende fisso e proporzionale, lo slittamento sullo stop incide sul prezzo. La colonna esposizione_con_crediti include anche i dividendi accantonati, mentre profondita.csv indica il solo valore dei titoli. Le quote di volume mancanti o nulle sono segnalate nei file volumi e ignorate nelle statistiche dei rapporti finiti.

## Sigle nei dati

| Codice | Contenuto |
|---|---|
| RU, RE, HU, HE | R indica Ridge 0,1. H indica U109/F7 mensile. U indica UNICA ed E indica E0013. |
| RP, HP | Coppie mensili equiponderate, nessuno stop. |
| NU, NE | U109 prima di F7, a calendario comune. |
| TU, TE | Prima coppia storica nel giorno nativo. |
| VU, VE | Tutte le revisioni storiche con pesi ricalcolati come nel confronto comune. |
| XU, XE | Ridge nel giorno nativo. |
| ORU, ORE, OHU, OHE | Bersagli originali W10, con il conto W13 alla vigilia. |
| WF | Scelta annidata tra le quattro combinazioni comuni. |
| WF_R, WF_H, WF_U, WF_E | Scelta fra le due alternative a componente indicata fissa. |
| WF_O | Nel supplemento, scelta fra le due gestioni sui piani storici completi. |
| supp | Filtro di liquidità anche nella simulazione interna. Nella radice gli scenari liquido e liquido_stress applicano il filtro solo all'esterno. |
