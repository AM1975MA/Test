# Perseo U77 · Che cosa aggiungono le feature di ETF Trader?

**1º dicembre 2026. U76 resta il riferimento.** Le feature di sessione sono il sottoinsieme più promettente negli USA. Il miglioramento della selezione dei due ETF è piccolo e il vantaggio economico della prova principale dipende fortemente da due mesi. Il trasferimento dei leader USA aiuta il conto Trade Republic e penalizza quello europeo. I dati non giustificano una promozione generale.

## Dal punteggio all'acquisto

La fonte è il [modulo originale di ETF Trader](https://github.com/AM1975MA/Etf_trader/blob/2bf07bcda8aa23c3e3cbfa0bb800e3bc038090c4/src/etf_trader/source_only/features.py), presente anche nel repository Test con identico blob Git. Sono state riprodotte e confrontate 15 formule. Le sei feature di sessione distinguono rendimento notturno, rendimento intraday e loro rapporto su 21 e 63 sedute. Quattro misure di rendimento residuo e rischio ribassista utilizzano il benchmark del mercato locale nella stessa valuta. Cinque misure di flusso utilizzano i volumi giornalieri osservati nel TR. La copertura omogenea di volumi non è disponibile nei pannelli U76 USA ed Europa usati in questo studio. Sono escluse le feature relative a gruppi di ETF per cui sarebbe necessaria una classificazione storica datata.

Il modello cerca una correzione all'interno dei dieci migliori locali di U76. Per ogni mese si rimuove da ciascuna variabile la componente spiegata da rango U76 e rango al quadrato. Una regressione ridge separata per ogni mercato stima la parte aggiuntiva del rango realizzato nel mese successivo. Si osservano 24 mesi maturati prima di produrre previsioni, poi almeno 12 previsioni precedenti con esito conosciuto prima di applicare il nuovo ordinamento. Il filtro confronta il miglioramento medio della correlazione di rango nelle ultime 12 previsioni valutabili. La decisione del mese corrente usa esclusivamente esiti maturati prima del suo segnale. La distribuzione originale dei punteggi è preservata e l'ordinamento dei candidati senza osservazioni complete rimane quello originario. Un pari merito nel punteggio corretto conserva la priorità del punteggio nativo.

Da qui il normale motore U76 genera leader USA, eventuali proxy per i panieri in euro, interventi del veto economico, riserve, stop e rientri. Nei conti esteri una modifica dei leader USA può cambiare l'acquisto anche quando la correzione locale è spenta. Ogni acquisto conserva la motivazione e la data delle informazioni. I nomi degli ETF non sono predittori. [Protocollo principale](PROTOCOLLO.md) · [Due confronti esplorativi aggiunti e loro tempistica](ADDENDUM.md)

## Conti completi e costo dell'esecuzione

Dal 2 gennaio 2020 all'apertura del 13 novembre 2026. Stessa simulazione da 10.000 in liquidità, quote frazionarie, ticket 1, 15 punti base per lato, prima delle imposte. La tabella riporta il CAGR. JOINT è la prova principale registrata prima del calcolo.

| Modello | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| U76 | 44,93% | 21,74% | 22,38% |
| U77 · sessione + residuo (JOINT) | **49,15%** | **20,39%** | **25,28%** |
| Solo sessione | 50,41% | 20,24% | 25,21% |
| Solo residuo e rischio ribassista | 44,43% | 19,20% | 19,37% |
| JOINT solo sul ranking locale, leader USA originari per i trasferimenti | 49,15% | 21,74% | 22,38% |
| Solo flussi TR (blocco completo o solo flusso a 21 sedute) | — | — | 22,38% |

Il drawdown massimo di tutte queste prove coincide con quello della base, −25,50% USA, −32,18% Europa e −32,26% TR. I minimi che lo determinano precedono i cambi effettivi della strategia. A 30 punti base per lato, il CAGR U76 → JOINT passa da 37,86% a 41,84% negli USA, da 17,44% a 16,13% in Europa e da 16,97% a 19,71% su TR.

**Dal 1º luglio al 13 novembre 2026**, i rendimenti cumulati U76 → JOINT sono +3,99% → +11,60% USA, −0,87% → −0,88% Europa e −6,35% → −0,48% TR. Nel TR il drawdown della finestra passa da −16,10% a −16,09%. La correzione recupera 5,87 punti sul saldo finale con una perdita massima nella finestra praticamente identica.

## Informazione ortogonale e capacità di selezione

Il controllo usa solo la rosa di dieci candidati che il modello poteva osservare. La quota Top2 è la frazione dei due ETF scelti che risulta fra i migliori due della rosa nel mese successivo. Le misure di ranking sono distinte dai conti completi. Campione dei mesi conclusi con fit disponibile, intervalli al 95% da 5.000 ricampionamenti appaiati per blocchi temporali di sei mesi. Sono intervalli descrittivi per il singolo confronto. Gli stessi mercati e periodi ricorrono nella storia di ricerca di Perseo.

| Paniere | Mesi valutabili / filtro attivo | Correlazione fra previsione ed esito residui (IC residuo) | Correlazione di rango U76 → JOINT applicato | Quota Top2 U76 → JOINT |
|---|---:|---:|---:|---:|
| USA | 57 / 13 | +0,015 [−0,179; +0,220] | 0,087 → 0,095 | 26,32% → 27,19% |
| Europa | 28 / 0 | −0,239 [−0,360; −0,125] | 0,077 → 0,077 | 28,57% → 28,57% |
| Trade Republic | 12 / 0 | −0,191 [−0,419; +0,076] | 0,072 → 0,072 | 29,17% → 29,17% |

* USA. La proposta congiunta prima del filtro peggiora in media la correlazione di rango di 0,0085 sui 57 mesi. Con il filtro il delta diventa +0,0081 (intervallo da 0,0000 a +0,0181). La famiglia di sessione da sola ha IC residuo +0,050 (−0,131 a +0,232). Il guadagno medio lordo della coppia JOINT rispetto ai due leader locali è circa 22 punti base per mese valutabile, con un intervallo che comprende zero. Il filtro interviene in 13 mesi conclusi e modifica l'identità della coppia locale in due. Cambiamenti più in basso nella graduatoria e il successivo veto possono comunque cambiare il conto.
* Il 1º dicembre 2025 la nuova coppia locale fu PPLT e SLV. U76 aveva PPLT e TAN. Nel mese successivo SLV rese +29,45% e TAN +3,92%. In gennaio 2026 la sostituzione di GLD con GDX nella coppia locale costò circa 0,10 punti di rendimento equiponderato. Sul conto USA completo dicembre 2025 e ottobre 2026 spiegano circa il 97% del vantaggio cumulato, misurato come differenza dei log-rendimenti. Si tratta di attribuzione contabile sui percorsi osservati. Non equivale a rifare tutta la strategia escludendo causalmente due decisioni.
* Europa. Il segnale congiunto locale non supera il filtro nei mesi conclusi. La perdita del conto rispetto a U76 deriva dal trasferimento delle modifiche USA e dai successivi effetti sulle posizioni. Con i leader USA originari il conto torna a U76.
* TR. Anche qui i guadagni della prova congiunta provengono dal trasferimento e dal successivo percorso del conto. Il blocco completo di flusso raggiunge al massimo 23 mesi maturati utili. Il singolo flusso firmato a 21 sedute produce 30 previsioni valutabili. Il filtro non lo attiva mai, e l'IC residuo è −0,080 con intervallo da −0,223 a +0,040. La disponibilità del volume su 21 giorni amplia la copertura, senza evidenza di un vantaggio economico autonomo.

## Riproducibilità e confini della verifica

Le 15 formule sono state confrontate con il sorgente ETF Trader bloccato, su quattro date, dodici strumenti e dati mancanti. Sei replay della prova principale, troncati rispettivamente al 15 giugno 2023 e al 15 ottobre 2026 in ciascun mercato, riproducono coefficienti, previsioni e graduatorie, ordini anteriori e NAV fino all'apertura del taglio. Le verifiche coprono conto principale, conto senza riserva e due livelli di costo per ciascun mercato. Nel conto principale a costo base sono stati riconciliati 1.046 acquisti, 389 USA, 283 Europa e 374 TR. Il valore giornaliero viene ricalcolato indipendentemente da quantità, eseguiti e costi. Tutti i 28 abbinamenti fra modello, mercato e costo hanno un controllo degli acquisti.

Il test dimostra l'ordine temporale dei calcoli sugli archivi disponibili. La versione delle barre e degli score effettivamente disponibile al tempo, le cancellazioni e la negoziabilità giornaliera storica presso il broker restano parzialmente documentate, come in U76. L'esecuzione simulata all'apertura o allo stop non attesta un eseguito reale. Il protocollo è stato fissato dopo le esplorazioni precedenti sullo stesso periodo. Il rendimento prospettico e l'indipendenza rispetto all'intero insieme di variabili implicite di U76 restano da verificare.

[Conti a 15 e 30 punti base](results/CONTI.csv) · [Ranking e intervalli](results/RANKING.csv) · [Risultati mensili](results/RANKING_MENSILE.csv.gz) · [Attribuzione al conto](results/ATTRIBUZIONE.csv.gz) · [Acquisti della prova principale](results/ACQUISTI_JOINT.csv.gz) · [Verifiche temporali](results/VERIFICHE.csv). Gli archivi EVIDENZE di ciascun paniere includono misure mensili, singoli punteggi, coefficienti, piani, voti del veto, operazioni e patrimonio giornaliero.

### Rifare i calcoli

Partire dalla cartella di lavoro e dagli input verificati seguendo le [istruzioni U76](../u76/README.md). Occorrono le cache di quotazioni prodotte da U76 in work76. Il controllo di parità usa il blob del sorgente ETF Trader presente nel clone Test. La fonte e il suo hash sono fissati nel verificatore. Eseguire i comandi in una cartella dedicata con i dati U76 già ripristinati.

```sh
U77=/percorso/al/clone/Test/research/perseo_20261124/u77
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for d in full 2023-06-15 2026-10-15; do
    stop=$d
    if [ "$d" = full ]; then stop=2026-11-13; fi
    for m in USA EU TR; do
        python "$U77/studio.py" "$m" --out "work77/$d" --until "$stop"
    done
done
for m in USA EU TR; do
    for v in SESSION RESIDUAL JOINT JOINT_LOCALE; do
        python "$U77/conto.py" "$m" "$v" --scores work77/full --out work77/accounts
    done
    for d in 2023-06-15 2026-10-15; do
        python "$U77/conto.py" "$m" JOINT --scores "work77/$d" --out "work77/prefix/$d" --until "$d"
    done
done
for v in FLOW FLOW21; do
    python "$U77/conto.py" TR "$v" --scores work77/full --out work77/accounts
done
python "$U77/sintesi.py" work77 risultati77
python "$U77/verifica.py" work77 risultati77
python "$U77/archivia.py" work77 risultati77
```
