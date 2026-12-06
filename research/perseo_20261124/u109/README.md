# U109 · Trasferimento delle posizioni di Perseo ai panieri regionali

Dal 2 gennaio 2020 all’apertura del 2 novembre 2026 la migliore prova USA raggiunge il **44,53% di CAGR**, la migliore europea il **19,85%** e la migliore TR con due ETF il **25,57%**. La regola che migliora USA ed Europa cerca sostituti locali per esposizioni non acquistabili. Su TR i titoli storici risultano già ammessi e aiuta reagire quando U90 introduce un nuovo ETF durante il mese. Le scelte per mercato sono retrospettive. U90 rimane il riferimento TR con possibilità di una riserva aggiuntiva.

## Confronti riproducibili

Conti da 10.000, 82 cicli mensili, due ETF nel mandato regionale, ticket unitario e 15 punti base per lato, prima delle imposte. Ponderazione U90, motore di stop, protezioni, quantità frazionarie e rientri U93 comuni. La NAV è valorizzata alle aperture. Il punto di partenza U108 è POSIZIONI per USA e TR e OMOLOGHI per Europa, come documentato prima delle prove U109.

| CAGR netto | USA | Europa | TR |
|---|---:|---:|---:|
| U90 storico, perimetro originale | 47,49% | 24,80% | 31,83% |
| U108 pubblicata | 35,09% | 15,05% | 20,76% |
| U108 dopo il controllo delle quotazioni | 35,92% | 15,05% | 20,76% |
| Sostituto locale selezionato sui rendimenti relativi | **44,53%** | **19,85%** | 20,76% |
| Aggiornamento dopo un nuovo acquisto intramensile di U90 | 35,70% | 14,04% | **25,57%** |
| Le due regole applicate insieme | 41,33% | 18,79% | 25,57% |

Dal 2 gennaio 2020 al 1º luglio 2026, ultimo giorno comune con la NAV ETF Trader V2 a 149 ETF, la prova USA con sostituto realizza **44,43%**, ETF Trader V2 **35,75%** e U90 storico USA **49,68%**. Gli universi sono differenti. [Confronto storico e fonte V2](../confronto_storico_20261206/README.md)

## Correzione del confronto USA

U91 aveva aggiunto XSD sui semiconduttori e KIE sulle assicurazioni. Nella cache disponibile U108 trovava 488 aperture per ciascuno, tutte da dicembre 2024, e nessun minimo, massimo o volume. Il motore poteva rilevare lo stop all’apertura ma perdeva i superamenti esclusivamente intragiornalieri del livello. La coppia POSIZIONI operò su XSD. KIE non risultava nei suoi ordini originali.

Abbiamo integrato 2.732 sedute per ETF dal 2016 al limite del calendario delle barre e conservato le aperture e chiusure archiviate, con la convenzione di prezzo originaria di queste due linee. Due fornitori concordano su 2.733 chiusure fino al 13 novembre 2026 e su 1.241 barre OHLC sovrapposte per ciascun ETF. Il 99º percentile della differenza relativa giornaliera sulle quattro colonne resta sotto lo 0,014%. Un terzo riscontro parziale Massive è disponibile sulle sedute recenti. Il file verificato consente la riproduzione senza collegarsi ai fornitori.

* A titoli e pesi mensili originali congelati, le barre corrette portano il conto USA **dal 35,09% al 33,47%**. Anche i fattori giornalieri del conto vengono ricalcolati.
* Riformando le stesse scelte U108 con lo storico completo, il CAGR sale al **35,92%**. Questa è la base del confronto. Il passaggio ulteriore **dal 35,92% al 44,53%** misura la modifica nella scelta dei sostituti.

[Verifica dei dati](risultati/qualita_barre.csv) · [Barre utilizzate](risultati/barre_usa_verificate.csv.gz) · [Storico pubblico XSD](https://stockanalysis.com/etf/xsd/history/) · [Storico pubblico KIE](https://stockanalysis.com/etf/kie/history/)

## Dove nasce il guadagno

Nelle 82 fotografie di POSIZIONI U108, 88 delle 154 linee sorgenti USA erano escluse dal mandato attuale. Tutte le 150 linee osservate su TR erano ammesse, ma U90 comprava durante il mese un ETF ammesso diverso da quelli osservati nella foto iniziale in 30 mesi. Un acquisto contato nella diagnosi può ancora essere respinto per duplicazione, cluster o riserva. La presenza di acquisti durante il mese si conta sul registro completo. Per operare il modello legge solo le sedute già concluse.

**Sostituzione locale.** Le posizioni già ammesse e gli omologhi U91 già qualificati hanno precedenza. Per ogni esposizione esclusa ancora scoperta si confrontano gli ETF locali disponibili nelle 126 sedute precedenti. In ciascuna delle due metà si richiedono almeno 50 osservazioni e un errore quadratico inferiore a quello del benchmark locale. I rendimenti sono relativi al benchmark e il criterio minimizza il peggiore dei due errori relativi. Il metodo conserva famiglia distinta e veto cluster. Ha modificato la coppia in 37 rotazioni USA e 18 europee. In Europa la sostituzione di VVSM.DE con EXV3.DE ricorre sette volte.

Nel successivo intervallo di detenzione osservabile, il sostituto segue la sorgente meglio dell’indice in 28 casi su 43 negli USA e 15 su 17 in Europa. L’errore quadratico cumulato scende rispettivamente del 17% e del 41%. Qui l’obiettivo misurato è la vicinanza del percorso dei rendimenti della sorgente. La verifica comprende solo intervalli con almeno cinque sedute osservabili. [Riscontro per ETF](risultati/tracking_successivo.csv)

**Aggiornamento intramensile.** La nuova coppia viene considerata solo dopo un acquisto U90 che introduce un nome nuovo rispetto alle posizioni osservate da inizio mese. Il conto può agire dall’apertura locale successiva. Le coppie qualificate e differenti vengono aggiornate 7 volte negli USA, 4 in Europa e 23 su TR. La combinazione delle due modifiche è un esperimento successivo alla lettura dei risultati separati. [Protocollo e sequenza delle prove](PROTOCOLLO.md)

## Robustezza delle migliori prove per singolo paniere

| Paniere | Nuovo CAGR | Massimo drawdown | CAGR a 30 pb | CAGR con un open di ritardo | Tolto l’anno migliore | U108 tolto lo stesso anno |
|---|---:|---:|---:|---:|---:|---:|
| USA | 44,53% | −27,79% | 38,44% | 45,01% | 35,81% (2025) | 27,12% |
| Europa | 19,85% | −27,12% | 15,75% | 18,96% | 15,49% (2025) | 10,95% |
| TR | 25,57% | −25,96% | 19,74% | 27,34% | 19,45% (2024) | 18,73% |

Per TR, escludendo specificamente il 2025, la prova rende il 20,98% contro il 15,17% di U108. Escludendo il mese di massimo vantaggio della candidata rispetto al controllo alle stesse date, i CAGR sono 43,35% contro 37,48% negli USA, 18,99% contro 15,71% in Europa e 22,89% contro 19,73% su TR.

Negli USA il maggiore progresso si concentra nel 2020–23, dal 20,55% al 33,59%. Dal 2024 il confronto è 61,01% contro 61,51%. In Europa il progresso è più forte dal 2024, dal 17,09% al 27,55%. Su TR senza il 2024 il vantaggio si riduce a 0,72 punti annui. Le differenze mensili hanno intervalli simultanei al 95% che includono zero in tutti e tre i casi, con 12.000 bootstrap appaiati in blocchi di sei mesi e correzione per i nove confronti di questa prova. Il campione era già stato utilizzato dal progetto.

Nelle otto sedute successive al termine primario, sino al 12 novembre, le migliori prove realizzano +0,35% USA, +2,54% Europa e +7,11% TR. U108 segna −1,28%, −3,04% e +7,11%. L’estensione è troppo breve per stabilire la persistenza del vantaggio e il progetto aveva già esaminato lo stesso intervallo. [Robustezza ed esclusioni](risultati/robustezza.csv) · [Risultati annuali](risultati/annuali.csv) · [Intervalli di incertezza](risultati/incertezza.csv)

## Il margine residuo su TR

Le NAV di U90 e U109 TR sono state scomposte per ETF, quantità, prezzo effettivo, stop e costi sulle stesse 1.742 aperture. La classificazione di ogni seduta usa le posizioni conosciute prima dell’apertura. Su **238 sedute** U90 arrivava con un unico ETF in portafoglio. U109 conteneva la stessa famiglia in **219 di quelle 238 sedute**. In media il **76,5%** del patrimonio U90 era esposto a quella famiglia, contro il **38,4%** di U109, includendo i giorni di esposizione locale nulla.

Il divario integrale fra i conti vale 0,333 in rendimento logaritmico cumulato. Le 238 sedute con una sola posizione sorgente spiegano 0,344, compensati in parte negli altri giorni. All’interno delle 238 sedute, il minor contributo della famiglia principale spiega 0,349, le altre esposizioni compensano 0,013 e i costi spiegano 0,009. Il solo VanEck Semiconductor UCITS ETF vale 0,256 del divario attribuito alla posizione principale. Le componenti logaritmiche sono additive e non sono punti di CAGR.

La prova successiva più informativa è ricostruire gli episodi in cui resta un solo ETF, distinguendo la decisione di mantenere il titolo dall’entità della sua esposizione. Verificherei per prima la differenza di esposizione dopo stop e rientri, mantenendo i pesi ordinari e confrontando anche un campione privo delle fasi in cui il titolo unico era il VanEck Semiconductor. Una regola di concentrazione generale richiede un test dedicato. Per USA ed Europa manterrei il sostituto come candidata congelata da seguire su nuovi mesi. [Attribuzione giornaliera TR](risultati/contributi_tr.csv.gz)

## Riproduzione

Dalla directory U109, con la cache originale U92, una cartella di lavoro e la directory degli input U93/U30, eseguire:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python quotazioni.py "$BARRE_U92" "$LAVORO" "$BARRE_CORRETTE" --snapshot
for mercato in USA EU TR; do
  python prova.py "$mercato" "$BARRE_CORRETTE" "$BARRE_U92" "$INPUT_PERSEO"
  python novembre.py "$mercato" "$BARRE_CORRETTE" "$INPUT_PERSEO"
done
python analisi.py "$BARRE_CORRETTE" "$INPUT_PERSEO"
python attribuzione_tr.py "$BARRE_CORRETTE"
```

Le prove verificano la parità con il controllo U108 originario, i costi, l’appartenenza al mandato e l’uguaglianza di decisioni e NAV tagliando i dati al 14 giugno 2024. L’errore massimo di NAV nella prova di prefisso è inferiore a 0,000001 unità monetarie. Restano i limiti storici del catalogo del progetto, inclusa la disponibilità passata degli ISIN presso il broker TR.
