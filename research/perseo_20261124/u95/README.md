# Perseo U95 · Prevedere la continuazione della traiettoria di un ETF

**4 dicembre 2026.** Fra ETF europei con rialzo e volatilità trimestrali simili, il modo in cui sono arrivati all'ultima chiusura contiene un indizio. Nella verifica 2024–2026 l'ETF rimasto più vicino al massimo ha reso in media 1,33 punti in più nelle 21 sedute successive. Il confronto interessa 116 coppie in 29 mesi. Quando applichiamo la stessa condizione alla seconda posizione europea di Perseo, essa cambia appena due ordini nei 34 cicli. La ricerca di analoghi sull'intera curva e la regressione riaddestrata sulle curve selezionano male in Europa. Manteniamo il riferimento operativo e archiviamo i modelli come ricerca.

## Quale traiettoria legge il metodo

A ogni decisione mensile, per ciascuna famiglia negoziabile si ricostruiscono 64 chiusure consecutive sino alla seduta precedente. Il modello osserva quanto la curva del log-prezzo si discosta, punto per punto, dalla retta tra inizio e fine. Osserva la stessa curva rispetto all'indice locale e l'evoluzione della volatilità a 14 sedute. Una variante aggiunge l'intera sequenza del rapporto ATR 14/63 di ETF Trader V2. La normalizzazione usa soltanto dati già disponibili al momento della decisione. La distanza campiona le curve ogni tre sedute, in 22 punti.

Per ogni ETF corrente si cercano in ciascun mese passato i sei precedenti più vicini per rendimento a 63 e 21 sedute, rendimento relativo a 63, volatilità e suo rapporto recente/storico. Si trattengono i dodici mesi con il miglior abbinamento. **STATO** usa un ETF per mese in base ai soli riepiloghi. **FORMA** sceglie nello stesso gruppo di sei il vicino più simile anche per i tre percorsi ordinati. **INVERSA** inverte l'ordine degli incrementi del solo percorso corrente, conservando partenza e arrivo del prezzo. Il percorso della volatilità viene letto a ritroso. È un controllo sulla direzione del tempo. **FORMA_ATR** aggiunge come quarto canale la sequenza logaritmica dell'ATR relativo. Il peso complessivo dei canali di forma resta lo stesso. L'archivio è locale e le continuazioni a 63 aperture sono già concluse prima della prima osservazione necessaria per calcolare anche l'ATR corrente.

I dodici analoghi producono dodici percorsi successivi osservati. Si stimano il rango medio a 21 sedute, i quantili dei rendimenti alle aperture 5, 10, 21, 42 e 63, e l'ordine degli eventi all'interno del primo mese. Le bande sono puntuali a ogni orizzonte. La seconda famiglia di modelli, **RIDGE**, impara il peso dei tratti del percorso: ogni mese la regressione viene ristimata da zero logico, mediante le statistiche cumulative degli episodi maturi, con la stessa massa per ciascun mese. Gli input di forma sono le medie di sei segmenti cronologici per canale. I cinque obiettivi sono i ranghi futuri ai cinque orizzonti. Il criterio d'acquisto è fissato al rango a 21 sedute. [Protocollo iniziale](PROTOCOLLO.md) · [Ablazione V2](ESTENSIONE.md) · [Regressione funzionale](REGRESSIONE.md)

ETF Trader L10.E1 aveva verificato un veto per momentum negativo e perdita dal massimo. L10.E2 aggiungeva l'efficienza del movimento e recuperava parte dei vincitori scartati da E1. Nei 101 mesi storici la presenza del vincitore nella Top3 era 35,47% nel controllo, 29,27% con E1 e 34,83% con E2. OLC62 aveva verificato i ritardi delle feature sui ticker-mese. Perseo U71 confrontava tre blocchi di mercato per ampiezza e leadership. U95 porta l'unità di confronto al percorso del singolo ETF e conserva gli esiti di ogni episodio. [ETF Trader L10.E2](../../../etf-trader-v3%20corrected/reports/L10/20261022_L10E2_COHERENCE_RESULTS.md) · [Audit OLC62](https://github.com/AM1975MA/Test/commit/3bfa0b6798ac13ed58e80217d83d9a861c7663aa) · [Perseo U71](../u71/PROTOCOLLO_TRAIETTORIE.md)

## Un caso verificabile

Il 3 agosto 2026 EXV9.DE proveniva da un massimo del +20,93% rispetto all'inizio della finestra, raggiunto 26 sedute prima dell'ultima chiusura. Alla decisione conservava +12,93%. IBCJ.DE arrivava al +12,37% proprio sull'ultimo massimo. La coppia è stata scelta per differenza di forma fra tutti gli ETF con rendimento entro un punto e volatilità entro il 10% relativo, senza consultare le settimane successive.

| ETF | Volatilità annualizzata nei 63 giorni | Distanza finale dal massimo | Mediana prevista a 21 sedute | Rendimento realizzato a 21 sedute |
|---|---:|---:|---:|---:|
| EXV9.DE | 23,32% | −6,62% | +1,26% | −2,43% |
| IBCJ.DE | 21,81% | 0,00% | +0,04% | +3,84% |

La graduatoria degli analoghi ha preferito EXV9.DE. La differenza realizzata è stata di 6,27 punti a favore di IBCJ.DE. Il grafico mostra chiusure conosciute a sinistra e aperture successive a destra, ciascuna con la sua base. [Dodici precedenti per ciascun ETF](results/analoghi_eu.csv) · [Mediane, bande ed esiti](results/esempio_eu.csv)

![Traiettorie passate, ventaglio degli analoghi e percorso realizzato](traiettorie_eu.png)

## Ordine degli eventi e accuratezza

La verifica va dall'apertura del 2 gennaio 2024 a quella del 2 novembre 2026. Ci sono 34 cicli di portafoglio. Le barre mancanti dal 4 al 6 dicembre 2023 impediscono la ricostruzione ammessa per alcune date di inizio 2024 in EU e TR. I tre conti mensili di quei panieri replicano U94 da gennaio a marzo 2024. Il ranking e gli eventi dispongono di 31 mesi maturi in EU e TR e di 34 negli USA. Nel periodo completo TR usa anche il ripiego nei primi 17 mesi per insufficienza dell'archivio locale.

| Paniere | Vincitore a 21 sedute nella coppia, analoghi ordinati | Vincitore nella coppia, regressione ordinata | Differenza di IC ordinati meno solo stato, analoghi | Copertura effettiva banda nominale 80% a 21 sedute |
|---|---:|---:|---:|---:|
| EU | 0/31 | 3/31 | +0,014 [−0,011; +0,039] | 74,1% |
| USA | 1/34 | 6/34 | +0,006 [−0,023; +0,037] | 68,2% |
| TR | 0/31 | 2/31 | +0,001 [−0,020; +0,019] | 72,0% |

Il vincitore è la famiglia con il miglior rendimento apertura-apertura a 21 sedute tra quelle con forma ed esito osservabili. Gli intervalli al 95% usano blocchi circolari di sei mesi con 5.000 ricampionamenti. Le valutazioni sono appaiate per data. In EU il percorso ATR aggiunto alla regressione migliora l'IC di 0,011 [0,005; 0,017], portandolo a 0,005. È una differenza locale fra modelli deboli, dall'insieme di molti confronti. [Ranghi](results/ranking.csv) · [Differenze appaiate](results/delta_ic.csv) · [Calibrazione a cinque orizzonti](results/calibrazione.csv)

Per verificare la previsione del *percorso* successivo si misura quale soglia viene raggiunta per prima, superiore, inferiore o nessuna, sulle 21 aperture dopo l'ingresso. Si misura anche il massimo drawdown da un picco precedente e il giorno del minimo. Le soglie sono ±0,75 volte la volatilità attesa su 21 sedute, calcolata sui rendimenti già noti di ogni ETF. Nei 3.192 ETF-mese europei completi, sul mese medio la previsione di prima soglia è corretta nel 38,9% con la forma e nel 39,0% con i soli riepiloghi. La differenza di Brier è +0,0012 [−0,0045; +0,0062], dove un valore negativo favorirebbe la forma. L'errore assoluto sul massimo drawdown è 1,76 punti e sul giorno del minimo 6,7 sedute. Gli intervalli sulla differenza di Brier comprendono zero anche negli USA e in TR. [Definizione degli eventi](EVENTI.md) · [EU](results/eventi_EU.csv) · [USA](results/eventi_USA.csv) · [TR](results/eventi_TR.csv)

## Quale ordine cambia e con quale risultato

Il conto comune acquista due ETF in cluster diversi al 50% ciascuno, con 10.000 unità di capitale iniziale, 15 punti base per lato più 1 per ordine. Lo stress porta il costo a 30 punti base e ritarda l'esecuzione di una seduta, separatamente e insieme. Il drawdown è misurato a ogni apertura. Questi conti isolano la scelta degli ETF. Le performance native con stop, riserva e pesi dinamici sono documentate nelle versioni precedenti.

| Paniere | U94 mensile | Due ETF scelti per analoghi | Primo ETF U94, secondo per analoghi | Primo ETF U94, secondo per regressione sulle curve |
|---|---:|---:|---:|---:|
| EU | 19,83% / −18,52% | −0,10% / −18,50% | 7,53% / −23,32% | 12,57% / −24,01% |
| USA | 21,79% / −37,38% | 7,69% / −19,24% | 23,40% / −27,53% | 23,08% / −24,72% |
| TR | 30,65% / −30,63% | 9,43% / −20,93% | 25,62% / −30,15% | 31,22% / −24,43% |

Ogni cella indica CAGR netto e MaxDD nella verifica. Per USA e TR i riferimenti di scelta geografica U91 sullo stesso conto realizzano rispettivamente 31,21% e 32,21% di CAGR. U94 è qui la stessa architettura di confronto nelle tre sedi. Nel periodo completo 2020–2026 la coppia scelta per analoghi ottiene −0,85% EU, +1,80% USA e +0,44% TR, contro +12,16%, +9,74% e +12,41% con U94. In EU limitare gli analoghi alla seconda gamba cambia 27 ordini decisionali in 34 cicli. Il differenziale netto mensile contro U94 è −0,90 punti [−1,75; −0,06]. La variante con l'ordine invertito sulla seconda gamba raggiunge +22,93% in EU ma ha un DD di −20,13%; il differenziale mensile contro U94 è +0,23 punti [−0,60; +1,19], e il CAGR è inferiore a U94 negli altri due panieri. [Protocollo del layer](LAYER.md) · [Conti del layer EU](results/layer_conti_EU.csv.gz) · [Differenze mensili](results/layer_delta_EU.csv)

## Il dettaglio di forma che merita attenzione in Europa

Analisi esplorativa effettuata dopo la lettura dei confronti principali. A ogni data si accoppiano ETF con rendimento trimestrale distante al massimo un punto e rapporto fra le volatilità al massimo 1,10. Richiediamo che la distanza dall'ultimo massimo differisca di almeno tre punti. Ogni ETF può entrare in una sola coppia per data. Le coppie con maggiore differenza di ritracciamento hanno precedenza. Solo dopo l'accoppiamento si legge l'esito a 21 aperture. Ogni mese pesa uguale.

| Paniere, verifica | Coppie / mesi | Vantaggio a 21 sedute dell'ETF più vicino al proprio massimo | Intervallo al 95% |
|---|---:|---:|---:|
| EU | 116 / 29 | +1,33 punti | +0,51 a +1,99 |
| USA | 58 / 28 | +0,54 punti | −0,82 a +2,01 |
| TR | 1.694 / 31 | +0,66 punti | −0,33 a +1,46 |

In EU vince il titolo vicino al massimo in 68 coppie su 116 (58,6% delle coppie, 62,8% attribuendo lo stesso peso ai mesi). Il gruppo più ritracciato aveva in media un rendimento precedente inferiore di 0,20 punti e una volatilità superiore dell'1,25% relativo. La differenza di ritracciamento era 4,31 punti. L'abbinamento controlla due caratteristiche e lascia possibili differenze di settore o fattore. Il confronto completo EU comprende 235 coppie su 71 mesi e dà +0,89 punti [0,19; 1,58]. [Coppie datate](results/coppie_ritracciamento_EU.csv.gz) · [Stime EU](results/ritracciamento_EU.csv)

Abbiamo quindi trasformato l'associazione in una regola eseguibile sulla seconda gamba di U94 EU e di U91 USA/TR, conservando la prima. Nel Top10 storico non scatta alcuno scambio nei tre panieri. Cercando il sostituto nell'universo completo, in EU scatta solo due volte in verifica: EXV2.DE → EXXX.DE a gennaio 2025 e SC01.DE → EXV3.DE a ottobre 2025. Il CAGR passa dal 19,83% al 20,30% con DD sostanzialmente identico. Il differenziale medio mensile è +0,035 punti [−0,035; +0,143]. Nel periodo completo, cinque cambi abbassano il CAGR dal 12,16% al 10,76%. In verifica TR due cambi riducono il CAGR dal 32,21% al 23,96%; negli USA non scatta alcun nuovo cambio. La rarità delle alternative nell'insieme effettivamente acquistato limita il valore operativo del risultato europeo. [Regola fissata prima del conto](VICINO_AL_MASSIMO.md) · [Conti EU](results/sostituzioni_conti_EU.csv) · [Scelte EU](results/sostituzioni_scelte_EU.csv.gz)

## Riproduzione e limiti

Usare le barre e i panel preparati come in [U94](../u94/README.md). Dalla directory U95:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for m in USA EU TR; do
  python trajectories.py "$m" "$CACHE" "$WORK"
  python trajectories.py "$m" "$CACHE" "$WORK" --prefix
  python functional.py "$m" "$CACHE" "$WORK"
  python functional.py "$m" "$CACHE" "$WORK" --prefix
  python evaluate.py "$m" "$CACHE" "$WORK"
  python layer.py "$m" "$CACHE" "$WORK"
  python events.py "$m" "$CACHE" "$WORK"
  python pairs.py "$m" "$CACHE"
  python swap.py "$m" "$CACHE"
done
python evaluate.py all "$CACHE" "$WORK"
python illustrate.py "$CACHE" "$WORK"
```

La ricostruzione con barre interrotte fisicamente al 14 giugno 2024 riproduce esattamente i punteggi, le bande e i ranghi previsti ai diversi orizzonti presenti su quel prefisso. I conti U94 pubblicati coincidono a ogni apertura nei tre panieri. Le decisioni dei due test sulla seconda gamba sono confrontate sullo stesso prefisso. Nella cartella dei risultati sono disponibili tutti i punteggi a monte per anno e paniere, le previsioni dell'ultima data, le selezioni, gli ordini e i conti. Le barre grezze usano gli archivi già richiesti dal progetto.

Il segmento 2024–2026 è stato usato in precedenti ricerche Perseo. Le stime non sostituiscono una verifica prospettica su osservazioni nuove. Il campione degli analoghi richiede esiti disponibili a cinque scadenze; titoli sospesi o cessati possono essere sottorappresentati. Dodici mesi distinti possono avere continuazioni a 63 giorni parzialmente sovrapposte. Le barre incomplete e la composizione storica dei cataloghi restano fonti di incertezza, particolarmente per TR. I risultati si riferiscono alle valute e alle serie delle rispettive sedi.
