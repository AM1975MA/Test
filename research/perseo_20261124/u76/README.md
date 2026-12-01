# Perseo U76 · Come vengono scelti gli ETF

**Decisione del 1º dicembre 2026. U75 resta esclusa dalla promozione. U76 corregge la scelta degli ETF e resta un esperimento.** Il ramo di ricerca contiene gli ordini e le alternative considerate. Il codice di U44 e U75 è conservato al commit di riferimento indicato nel protocollo.

## Risultati

Simulazione con patrimonio iniziale di 10.000 in liquidità, quote frazionarie, liquidità infruttifera e valutazione da apertura ad apertura. Il periodo comune va dal 2 gennaio 2020 al 13 novembre 2026. Ci sono 83 decisioni mensili per paniere, incluso novembre parziale. Le celle indicano CAGR e massimo drawdown, al netto di 15 punti base per lato più 1 unità monetaria per ordine, prima delle imposte.

| Paniere | U44 | U75 | U76 |
|---|---:|---:|---:|
| USA | 44,95% / −22,35% | 44,95% / −22,35% | 44,93% / −25,50% |
| Europa | 25,34% / −25,64% | 25,15% / −25,64% | 21,74% / −32,18% |
| Trade Republic | 24,85% / −26,95% | 28,53% / −21,55% | 22,38% / −32,26% |

Dal 1º luglio al 13 novembre 2026, TR registra **−6,35%** con U76 (drawdown **−16,10%**), **−10,91%** con U44 (−21,92%) e **−0,62%** con U75 (−12,91%). Passando a 30 punti base per lato, U76 sullo stesso TR recente registra −8,11% con drawdown −16,81%. I pesi di luglio vengono generati dall'intera storia del conto. Il dato provvisorio U76 di +2,33% includeva un percorso del veto che accettava la riconferma di uno strumento privo di chiusura valida alla data del segnale. La tabella riporta il ricalcolo successivo alla correzione.

Per U44 e U75 vengono usati i risultati pubblicati sul medesimo calendario, con il riscontro sui singoli ordini per il TR recente a costo base. Per U76 tutti i costi sono ricalcolati sugli ordini netti del nuovo conto. Nello stress U76 il ticket resta 1, mentre il confronto storico U75 segue la convenzione originaria per i costi incrementali dell'overlay. Le differenze di performance comprendono tutte le correzioni, incluse esecuzione e ricostruzione delle posizioni.

## Come viene scelto lo strumento

* Le due posizioni principali USA seguono la graduatoria locale. In Europa e TR ogni leader USA può essere replicato dall'ETF con il minore errore di tracking relativo sulle settimane precedenti. Si richiedono almeno 26 intervalli settimanali, copertura locale del 90% nelle ultime 63 sedute, correlazione almeno 0,75 ed errore al massimo 0,75. Se il trasferimento fallisce, decide la graduatoria locale. Un proxy può qualificarsi mediante il confronto di tracking anche se il suo modello locale non pubblica un punteggio. Il registro conserva entrambe le informazioni.
* Il veto può sostituire un componente o mantenere temporaneamente una posizione esistente. Confronta l'utilità economica prevista delle azioni ammissibili. Il modello si addestra soltanto su esiti conclusi prima del cutoff; il fit finale è congelato al 1º luglio 2026. Anche una posizione detenuta deve avere una chiusura valida prima del segnale. È eliminata l'esenzione nominativa del benchmark.
* Quando entrambi i proxy falliscono, quando entra la riserva di concentrazione o quando il motore richiede una quota difensiva, si confrontano gli ETF ammissibili del paniere. Vince il punteggio locale più alto tra gli strumenti esterni alla coppia, con trend positivo rispetto alla media delle ultime dieci chiusure mensili e correlazione inferiore a 0,80 con ciascuna posizione da diversificare. Sono richiesti almeno 50 rendimenti giornalieri comuni su 63. Una selezione senza un vincitore univoco lascia la quota in liquidità. La conferma nei primi dieci utilizza l'identità esatta dell'ETF. Le percentuali di allocazione e le soglie sono regole di strategia prefissate e comuni ai tre panieri.
* I nomi di indici e benchmark presenti nel codice identificano fonti per il calendario, il rischio di mercato o il confronto di tracking. Un ETF sullo S&P 500 può ottenere un ordine soltanto superando il confronto previsto per quella quota. Gli stop si armano con dati precedenti. Il minimo giornaliero può attivare uno stop già predisposto. La validità del prezzo di apertura è verificata separatamente da minimo, volume e chiusura della seduta.

### Due ordini che prima andavano allo S&P 500

| Ordine TR | Dato disponibile | Confronto che giustifica l'acquisto |
|---|---|---|
| 3 agosto 2026 · JMLP.DE · IE00BKPTXQ89 | 31 luglio | Entrambi i trasferimenti falliscono. Settimo assoluto, primo dei 1.097 diversificatori ammissibili. Punteggio 0,93736 contro 0,93363 del successivo, trend +13,11%, correlazioni −0,519 e −0,520. |
| 1º settembre 2026 · SEC0.DE · IE000I8KRLL9 | 31 agosto | Correlazione della coppia 0,944 e conferma locale insufficiente. Quinto assoluto, primo dei 1.081 diversificatori ammissibili. Punteggio 0,92043 contro 0,91073, trend +19,70%, correlazioni 0,431 e 0,495. |

## Causalità e limiti dei dati

Il protocollo è stato fissato prima di misurare U76. Ricalcolando il motore su dati e graduatorie tagliati al 15 giugno 2023 e al 15 ottobre 2026, tutti e tre i panieri riproducono ordini e piani anteriori al taglio e NAV fino all'apertura inclusa. Si controllano entrambi i livelli di costo. Il controllore indipendente verifica la regola di scelta per ogni acquisto e ricostruisce il conto dai movimenti e dai prezzi. Nello scenario base conta 391 acquisti USA, 280 Europa e 378 TR. L'errore massimo di riconciliazione giornaliera è inferiore a 0,000003 unità monetarie. Il test sugli input varia volume, minimo e chiusura dello stesso giorno a parità di apertura e verifica anche inversione dei punteggi, rinomina dei simboli e astensione sui pareggi.

Gli universi storici sono ricostruiti da cataloghi congelati. Un prezzo osservato non prova che lo strumento fosse acquistabile per quel cliente e su quel mercato in quella data. Manca una serie completa delle ammissioni, sospensioni e cancellazioni del broker, con la loro data di pubblicazione. Manca inoltre una prova di consegna contemporanea per tutte le versioni storiche delle quotazioni rettificate e delle graduatorie. Il test sui prefissi parte dai punteggi archiviati, senza ricreare una fotografia contemporanea del fornitore. Il prezzo di una barra simula un'esecuzione con costi stimati. Questi limiti impediscono di certificare una storia operativa strettamente point-in-time. La funzione `confirmed_decision` verifica le ricevute degli input e l'autorizzazione datata del broker nella selezione mensile. Su un universo senza attestazioni ammette zero strumenti. Il replay pubblicato usa l'universo di ricerca.

La regola U76 è nata dopo avere osservato la difficoltà del TR recente, e il controllo del rischio ereditato contiene soglie scelte usando anche dati 2017–2022. Il periodo luglio–novembre è diagnostico. La verifica indipendente della capacità predittiva richiede osservazioni successive al congelamento della strategia.

## Dove verificare gli acquisti

* [Registro degli acquisti](results/GIUSTIFICAZIONE_ACQUISTI.csv) con una riga per acquisto dello scenario base. Per ciascun ordine riporta strumento, data della decisione e degli input, importo, costi e misure proprie della regola applicata. Le celle vuote corrispondono a misure non richieste da quella regola o a un punteggio locale assente per un proxy.
* [Confronto completo](results/CONFRONTO.csv), [verifica contabile](results/VERIFICA_ACQUISTI.csv), [controlli temporali](results/VERIFICA_TAGLI.csv).
* In ogni sottocartella di paniere, `CANDIDATI_anno.csv.gz` contiene le graduatorie complete e i confronti di tracking. `CANDIDATI_RISERVA_15.csv.gz` contiene tutte le alternative alla riserva. `PIANI_15.csv`, `VETO_15.csv` e `FIT.csv` contengono coppia, intervento del modello e ultima maturazione utilizzata nel fit. `ORDINI.csv.gz` include vendite e stop. Filtrare `method=U76` e `bps=15` per il conto principale. `CORE_CORRETTO` identifica la stessa base con la riserva di concentrazione disattivata.

## Riproduzione

Usare un clone di questo ramo e una cartella di lavoro dedicata. Inserire in una sottocartella `inputs/` gli archivi e il CSV contrassegnati come `inputs` nel [manifest delle impronte](INPUT_SHA256.csv). Il preparatore trova i file anche nelle sottocartelle, verifica tutte le impronte e ripristina il checkpoint storico immutabile. Gli archivi U44–U47 vengono letti direttamente dal repository. Sono richiesti Git, Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0 e Numba. Usare una cache nuova quando si modificano i prezzi o il codice di costruzione delle barre.

```sh
U76=/percorso/al/clone/Test/research/perseo_20261124/u76
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$U76/prepara76.py"
python "$U76/controlli.py"
for m in USA EU TR; do
    python "$U76/run76.py" "$m" --out risultati
    for d in 2023-06-15 2026-10-15; do
        python "$U76/run76.py" "$m" --out "tagli/$d" --until "$d"
    done
done
python "$U76/verify76.py" --out risultati --prefix tagli
```
