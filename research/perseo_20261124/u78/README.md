# Perseo U78 · Le feature dei modelli di ETF Trader

**U76 resta il riferimento.** Rileggere le stesse 42 colonne con cui ETF Trader addestrava ExtraTrees e XGBoost migliora di 0,43 punti il CAGR USA e peggiora Europa e TR. I 12 indicatori di gruppo aggiungono informazione alla graduatoria USA. Usarli per scegliere la coppia riduce il rendimento netto e aumenta il drawdown.

## Quali feature

Nel repository ETF Trader il producer ibrido passa le 42 colonne ordinate di `FEATURES_42` a ExtraTrees e XGBoost. Il ranker XGBoost a monte usa le 125 colonne di `F2D_FEATURES`. Entrambi gli schemi coincidono con le matrici storiche utilizzate nella linea Perseo. U77 aveva esaminato un diverso modulo di ricerca. [Modello ibrido](https://github.com/AM1975MA/Etf_trader/blob/2bf07bcda8aa23c3e3cbfa0bb800e3bc038090c4/src/etf_trader/ma3/hybrid_producer.py) · [Ranker](https://github.com/AM1975MA/Etf_trader/blob/2bf07bcda8aa23c3e3cbfa0bb800e3bc038090c4/src/etf_trader/source_only/kernel.py) · [Elenchi completi](SCHEMI_ML.json)

U78 verifica il valore aggiuntivo dei due insiemi e di due sottoinsiemi prestabiliti delle 42 colonne. Il modello stima quanto cambiare il ranking tra i primi dieci candidati idonei U76. I 12 indicatori di gruppo descrivono, tra l'altro, accelerazione, efficienza, ampiezza della partecipazione e forza relativa. Le otto variabili tecniche comprendono rendimento intraday, ATR, autocorrelazione, energia del segnale e rapporti di volume. Il riaddestramento mensile riguarda la correzione di ranking. I punteggi originali dei modelli a monte sono quelli archiviati. [Protocollo](PROTOCOLLO.md)

## Conti sui tre panieri

CAGR dal 2 gennaio 2020 al 13 novembre 2026, prima delle imposte. Costi di 15 o 30 punti base per lato più 1 unità monetaria per ordine. Stessa esecuzione e protezione di U76 in tutte le prove.

| Segnale | USA 15 pb | Europa 15 pb | TR 15 pb | USA 30 pb | Europa 30 pb | TR 30 pb |
|---|---:|---:|---:|---:|---:|---:|
| U76 | 44,93% | 21,74% | 22,38% | 37,86% | 17,44% | 16,97% |
| 42 feature del modello ibrido | 45,35% | 21,22% | 20,29% | 38,27% | 16,96% | 14,96% |
| 125 feature del ranker | 43,32% | 20,40% | 24,10% | 36,13% | 16,04% | 18,61% |
| 12 feature di gruppo | 44,43% | 19,76% | 22,15% | 37,20% | 15,50% | 16,58% |
| 8 feature tecniche | 42,37% | 20,09% | 20,43% | 35,23% | 15,73% | 15,04% |

Con le 42 feature e costi di 15 pb, il massimo drawdown è quello di U76 sui tre mercati, rispettivamente −25,50%, −32,18% e −32,26%. Sul TR, dal 1º luglio al 13 novembre 2026, i rendimenti cumulati sono −6,35% per U76, −6,73% per le 42 feature e −5,13% per le 125. [Conti, periodi e drawdown](results/CONTI.csv)

## Informazione aggiuntiva e attribuzione

La precisione dei primi due è la frazione dei due ETF migliori a consuntivo, tra i dieci candidati iniziali, presenti nella coppia scelta. Il confronto usa gli stessi mesi valutabili per ogni coppia di strategie. I mesi precedenti al riscaldamento del modello restano inclusi nei conti simulati.

| 42 feature | Mesi con previsione ed esito | Interventi attivati | Cambi della composizione della coppia | Precisione U76 | Precisione U78 |
|---|---:|---:|---:|---:|---:|
| USA | 57 | 14 | 1 | 26,32% | 27,19% |
| Europa | 50 | 30 | 5 | 31,00% | 30,00% |
| TR | 57 | 41 | 8 | 21,93% | 20,18% |

Negli USA le 12 feature di gruppo mostrano una correlazione residua media di +0,162 dopo aver rimosso la componente spiegata dal rango U76 e dal suo quadrato. L'intervallo simultaneo al 95% sui dodici confronti è da +0,052 a +0,272. È l'unico intervallo che esclude zero. La quota dei primi due individuati sale dal 26,32% al 28,07%, mentre il CAGR passa dal 44,93% al 44,43% e il drawdown dal −25,50% al −26,76%. Con tutte le 42 colonne l'unico cambio di appartenenza alla coppia USA è il 1º dicembre 2025, quando SLV prende il posto di TAN accanto a PPLT. [Intervalli simultanei](results/IC_SIMULTANEI.csv) · [Ranking](results/RANKING.csv) · [Cambi di coppia](results/CAMBI_TOP2.csv)

Nel TR, le 125 feature migliorano il CAGR di 1,72 punti a 15 pb. La quota dei primi due individuati tra i candidati locali scende dal 23,58% al 22,64% sui 53 mesi valutabili. Per isolare il trasferimento USA abbiamo ricalcolato il conto usando la nuova graduatoria locale e mantenendo i leader USA originari. Ordini e valori giornalieri del portafoglio coincidono con U76 a entrambi i costi. Per ottenere il guadagno osservato è stato necessario modificare la selezione USA trasferita al TR. Questa attribuzione è stata verificata dopo l'esame del risultato TR. [Nota di attribuzione](NOTA_ATTRIBUZIONE.md) · [Controlli](results/CONTROLLI.csv)

## Causalità e limiti

Per ogni decisione si leggono le variabili disponibili entro la data del segnale. La correzione si allena su almeno 24 mesi i cui esiti sono già maturati, e si attiva soltanto con almeno 12 valutazioni pregresse e miglioramento medio del rango. L'ETF acquistato dipende dai punteggi e dalle regole di portafoglio U76. Il file di audit ricostruisce tutti i 1.048 acquisti ML42 a 15 pb e include data del punteggio e criterio di selezione. [Acquisti individuali](results/ACQUISTI_ML42.csv.gz) · [Verifiche per conto e costo](results/VERIFICA_ACQUISTI.csv)

La ricostruzione delle 42 e 125 colonne coincide con il checkpoint nativo di giugno 2026 su tutti i panieri. Troncando i dati si riproducono le graduatorie e i conti già decisi alle due date di controllo. La disponibilità storica delle revisioni dei dati, le esclusioni dall'universo e la negoziabilità giornaliera presso il broker restano parzialmente documentate. La regola U76 è stata ideata dopo aver osservato il TR recente e alcune soglie della protezione ereditata sono state calibrate anche sul 2017–2022. Il replay verifica la sequenza temporale della correzione U78 su questo riferimento di ricerca. Una misura indipendente della strategia completa richiede nuove osservazioni successive al congelamento. Gli intervalli tengono conto dei 12 confronti U78 e non dell'intera sequenza di versioni Perseo. [Riproduzione](RIPRODUZIONE.md) · [Rapporto PDF](Rapporto_U78.pdf)
