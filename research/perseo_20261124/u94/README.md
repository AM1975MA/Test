# Perseo U94 · Perché l’Europa rende poco e quale selezione cambia il conto

**Il vecchio conto europeo U90 ha guadagnato 35.451,58 euro su 10.000. Gli ETF oggi esclusi dal mandato hanno apportato 30.511,62 euro.** Il vecchio CAGR del 24,80% e il riferimento U93 dell'8,04% misurano due portafogli economicamente diversi. Nel nuovo universo, cambiare il modo di formare la coppia porta il CAGR storico europeo al **14,33%** e il massimo drawdown al **−25,76%**. È una candidata europea da osservare. La scelta è esplorativa, il suo vantaggio recente dipende in larga misura dal settore bancario e l'indice ampio prevale nello stress di costo della verifica.

## Un confronto a parità di calendario e capitale

Aperture dal 2 gennaio 2020 al 2 novembre 2026, 82 cicli. La verifica da gennaio 2024 comprende 34 mesi già studiati in passato. I conti partono da 10.000 euro, addebitano 15 pb per lato più 1 euro per ETF e simulano quantità frazionarie. Il drawdown si misura sulla NAV alle aperture. Il benchmark è la linea negoziabile EXSA sullo STOXX Europe 600. Nel sottoperiodo i conti mantengono le posizioni e il patrimonio maturati.

| Conto EU | CAGR integrale | MaxDD integrale | CAGR dal 2024 | MaxDD dal 2024 |
|---|---:|---:|---:|---:|
| U90 storico, vecchio mandato | 24,80% | −24,71% | 33,96% | −24,71% |
| Indice europeo EXSA | 9,38% | −35,22% | 14,04% | −16,39% |
| Coppie pubblicate U91, 50/50 mensile | 8,87% | −44,79% | 14,05% | −24,45% |
| Controllo U93, con gestione del rischio | 8,04% | −45,09% | 9,42% | −21,92% |
| Nuova coppia regionale U94, 50/50 mensile | 12,16% | −44,10% | 19,83% | −18,52% |
| **Nuova coppia regionale U94, gestione U93** | **14,33%** | **−25,76%** | **16,41%** | **−15,95%** |

La gestione U93 è utile sulla nuova coppia nell'intero periodo. In verifica riduce la crescita rispetto al 50/50, insieme al drawdown. I pesi mensili 2/3–1/3, la protezione degli utili, gli stop e i rientri del conto completo sono gli stessi del controllo. La coppia semplice U94 ha 19,83% di CAGR dal 2024, ma nel periodo completo ha ancora un drawdown del 44,10%.

![Equity e drawdown degli stessi tre conti europei. La linea verticale indica gennaio 2024.](europa.png)

[Conti di tutti i metodi, costi e ritardi](results/conti.csv.gz) · [NAV giornaliere](results/nav_standard.csv.gz) · [Ordini](results/ordini.csv.gz)

## Dove è finito il rendimento di U90

Abbiamo ricostruito la posizione di ogni ETF del conto U90 dagli ordini a prezzo effettivamente simulato, compresi gli stop. Il libro quantità e cassa riproduce la NAV pubblicata in ogni apertura e i contributi giornalieri sommano alle variazioni di capitale.

| Provenienza del risultato 2020–2026 | Euro |
|---|---:|
| ETF oggi ammessi | +9.710,54 |
| ETF oggi esclusi | +30.511,62 |
| Commissioni e impatto addebitati | −4.770,58 |
| **Guadagno netto** | **+35.451,58** |

Il solo VVSM sui semiconduttori globali apporta 19.545,45 euro. Seguono QDVE con 4.689,88 euro e XDWT con 3.685,35. Sono contributi contabili al percorso effettivo. Per stimare il risultato di una sostituzione occorre rifare gli ordini. La prova in cui il conto geografico legge solo le variazioni U90 della seduta già conclusa e replica le esposizioni esterne con ETF locali porta all'8,28% di CAGR integrale. Con l'indice locale come sostituto si ottiene il 7,62%, con la quota in cassa il 5,62%.

Il registro mensile dei pesi di U90 presenta 32 mesi senza una coppia completa su 83 fotografie europee. Il 2 gennaio 2020 il registro è vuoto, mentre il conto ha effettivamente comprato tre ETF. Le righe di confronto `U90_VECCHIE_COPPIE` e `U90_SOSTITUISCI_ESCLUSI_CON_INDICE` riproducono il solo registro dei pesi, interpretando l'assenza del segnale come cassa. Nella tabella principale U90 è sempre il portafoglio effettivo riconciliato.

[Attribuzione in euro](results/attribuzione_u90_eu.csv) · [Singoli ETF](results/contributi_u90_eu.csv) · [Portafogli sostitutivi negoziabili](results/trasferimento_conti.csv) · [Metodo di riconciliazione](TRASFERIMENTO.md)

## Cosa aggiungono ETF Trader e gli esperimenti Perseo

Nel 2024–agosto 2026 il segnale nativo archiviato ETF Trader V2_FULL_HYBRID, applicato esclusivamente a famiglie EU159 con cluster distinti, ha prodotto un CAGR del **25,00%** su 31 cicli. EXSA rende il 15,81% sulle stesse aperture. Estendendo il confronto ai 79 cicli disponibili dal 2020, V2 scende al **6,07%** con drawdown **−39,09%**, contro 9,87% e −35,22% di EXSA. Il conto mensile usa i punteggi originali disponibili dal mese precedente e non usa le etichette archiviate. È un replay della selezione V2. Il motore storico Stage19 è documentato separatamente nella ricognizione.

Perseo U91 sceglie meglio di molte coppie casuali: sui 199 portafogli casuali estratti nell'intero paniere tra famiglie e cluster diversi, il CAGR mediano integrale è 1,85%. La coppia mensile U91 all'8,87% supera 195 traiettorie su 199 e rimane sotto il 9,38% di EXSA. Nel paniere europeo osserviamo a posteriori 8.158 esiti su 8.327 opportunità famiglia-mese. Tra i vincitori osservabili, 67 su 82 erano rappresentati nella graduatoria originaria e 25 su 82 nelle prime dieci famiglie. Nei mesi in cui la Top10 contiene due cluster con esito disponibile, la migliore coppia possibile a posteriori rende in media 4,89% lordo mensile. La coppia U91 realizza in media 1,08% lordo sui suoi 82 mesi. I denominatori sono diversi, le classifiche ex post sono irrealizzabili e i cataloghi retrospettivi possono omettere ETF cessati.

Il primo modello U94, fissato prima dei nuovi conti, viene respinto. Abbiamo riaddestrato ogni mese una ridge locale sul rendimento futuro relativo al benchmark, usando momentum a più orizzonti, beta, forza dei pari, efficienza e ATR. In EU **nessun mese** dei primi 82 presenta una previsione attiva superiore ai 30 pb richiesti. La quota tattica rimane in cassa. Il conto primario ottiene 3,59% di CAGR e −8,32% di drawdown sull'intero periodo. Forzare le due scelte ML porta il CAGR a −0,89%. I punteggi delle singole famiglie e i coefficienti per data sono archiviati.

[Ricognizione ETF Trader e Perseo](MEMORIA_ESPERIMENTI.md) · [V2 e riferimenti su date identiche](results/v2_stesse_date.csv) · [Opportunità per mercato e mese](results/opportunita.csv) · [Tutte le estrazioni casuali EU](results/coppie_casuali_eu.csv.gz) · [Fit cronologici](results/fit.csv.gz)

## La modifica che funziona meglio in Europa

Ogni mese si parte dalle prime dieci famiglie regionali classificate da Perseo. Per la famiglia si usa la linea locale eleggibile con più osservazioni recenti e, a parità, maggior controvalore mediano. Il primo posto va alla famiglia col migliore rango originario ancora rappresentata nella rosa. Per il secondo si sceglie, tra famiglie di un altro cluster, l'ETF col miglior rendimento nelle 252 sedute concluse. Con dato annuale mancante prevale il rango originario. Famiglie e cluster si determinano prima dell'apertura.

La nuova prima linea coincide con quella pubblicata da U91 in 68 mesi su 82, e la famiglia in 74. L'ablazione che usa il rango originario per entrambe le posizioni sulle medesime rappresentanti e sugli stessi cluster produce **8,84%** CAGR e **−41,31%** MaxDD con gestione U93. Scegliere la seconda per forza annuale porta ai **14,33% e −25,76%** della prova principale. Un’altra ricostruzione che conserva esattamente il primo ticker e i vecchi cluster di U91 e usa la forza annuale per il secondo rende solo **5,36%**, con drawdown −28,72%. L'effetto osservato richiede l'intera procedura di formazione della coppia.

| Europa da gennaio 2024 | U93 | U94 | EXSA | U94 meno U93 | U94 meno EXSA |
|---|---:|---:|---:|---:|---:|
| 15 pb | 9,42% | 16,41% | 14,04% | +6,99 pp | +2,37 pp |
| 30 pb | 6,04% | 12,61% | 14,04% | +6,57 pp | −1,43 pp |
| 15 pb, un'apertura di ritardo | 10,95% | 14,19% | 14,04% circa | +3,24 pp | +0,15 pp |
| 30 pb, un'apertura di ritardo | 7,56% | 10,50% | 14,04% circa | +2,94 pp | −3,55 pp |

Nei 47 cicli di sviluppo il CAGR della coppia con gestione U93 è 11,57% contro 4,53% del controllo. La scelta di esplorare la rosa è successiva all'analisi di U94 sul periodo completo. Questi sottoperiodi non sono una nuova validazione indipendente. In verifica la differenza mensile media rispetto a U93 è +0,54 punti, positiva in 20 mesi su 34. L'intervallo simultaneo al 95% comprende zero, da −1,58 a +2,65 punti mensili. Sostituendo col rendimento del controllo il mese più favorevole nel confronto a 15 pb, il vantaggio di CAGR su U93 resta +3,63 punti. Con lo stesso test rispetto a EXSA il vantaggio sull'indice scende a −0,03 punti. Il metodo usa 6.000 bootstrap con blocchi di sei mesi sincronizzati fra mercati e 42 confronti. La correzione non comprende tutte le varianti mai studiate nel progetto.

Nel periodo successivo al limite degli 82 cicli, **2–12 novembre 2026**, le otto sedute comuni danno −3,04% a U94, −4,54% a U93 e +3,25% all'indice. La verifica aggiuntiva è breve e resta retrospettiva. [Novembre](results/novembre.csv) · [Robustezza al miglior mese](results/dipendenza_mese.csv) · [Intervalli](results/intervalli.csv) · [Anni e parte del 2026](results/anni.csv)

## Quanto conta il settore bancario

Ribasando entrambi i conti allo stesso capitale all'apertura di gennaio 2024, tra allora e novembre 2026 la differenza finale è **+24,75 punti di capitale**. Il contributo differenziale di due ETF bancari è **+14,38 punti da EXX1 e +11,77 da EXV1**. I contributi comprendono le quantità realmente mantenute, le vendite e i fill di stop. Altri strumenti ne compensano una parte.

Abbiamo rieseguito i due conti mettendo in liquidità il peso diretto di tutti gli ETF del gruppo BANCHE. Famiglie, segnali, stati e costi vengono trattati allo stesso modo nei due portafogli. In verifica il CAGR U94 scende **dal 16,41% al 9,49%** e U93 dal **9,42% all'8,92%**. Il vantaggio recente passa così da **6,99 a 0,57 punti**. Nel periodo integrale, con questo stress, U94 mantiene il **9,90% contro 5,44%**, con drawdown **−18,74% contro −47,11%**. Lo stress rimuove le posizioni settoriali dirette. L'indice ampio può continuare a contenere banche. I bancari restano ammessi nel metodo descritto.

[Contributi per ETF](results/attribuzione_rosa_eu.csv) · [Conti con il settore bancario diretto azzerato](results/stress_banche.csv)

## Decisione per i tre panieri

| Paniere | U93 CAGR / MaxDD integrali | Coppia U94 con gestione U93, CAGR / MaxDD integrali |
|---|---:|---:|
| Europa | 8,04% / −45,09% | **14,33% / −25,76%** |
| USA | 20,39% / −36,33% | 7,42% / −40,83% |
| TR | 18,43% / −36,92% | 15,62% / −38,48% |

Tenere **U94 come candidata solo europea**. Il criterio di adozione richiede anche vantaggio sui costi elevati contro il benchmark. Negli Stati Uniti e su TR la stessa modifica peggiora il CAGR integrale. Il confronto che merita nuove osservazioni in Europa è fra EXSA, Perseo U93 e la nuova formazione della coppia. La verifica dovrà stabilire se il rendimento aggiuntivo sopravvive a leadership settoriali diverse da quella bancaria, controllando separatamente commissioni e contributi per settore. I pesi, la finestra annuale, il numero di famiglie e la scelta delle rappresentanti sono fissati nel codice.

## Riproduzione

Python con NumPy, pandas, SciPy e Matplotlib. Dalla directory U94, con INPUTS contenente i quattro archivi verificati da U92 e il modulo U30 originale verificato da U93; CACHE è una directory temporanea. La NAV del controllo U93 è confrontata apertura per apertura con quella pubblicata. I segnali nativi e i portafogli fino a giugno 2024 sono stati ricalcolati su uno storico troncato. L'errore massimo delle NAV native sul prefisso è inferiore a un milionesimo dell'unità monetaria. Gli acquisti usano aperture osservate. La liquidità rende zero. I dati del fornitore e la composizione storica delle linee cessate restano limiti per confronti di lungo periodo, soprattutto su TR.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python ../u92/bars.py "$INPUTS" "$CACHE"
for m in USA EU TR; do
  python panel.py "$m" "$CACHE"
  python panel.py "$m" "$CACHE" --cut 2024-06-14
  python study.py "$m" "$CACHE" "$INPUTS"
  python shortlist.py "$m" "$CACHE" "$INPUTS"
  python gamba.py "$m" "$CACHE" "$INPUTS"
  python nativo.py "$m" "$CACHE" "$INPUTS"
done
python opportunity.py EU "$CACHE" "$INPUTS" --random 199
python opportunity.py USA "$CACHE" "$INPUTS"
python opportunity.py TR "$CACHE" "$INPUTS"
python transfer.py "$CACHE" "$INPUTS"
python settore.py "$CACHE" "$INPUTS"
python attribuzione.py "$CACHE" "$INPUTS"
python synthesis.py "$CACHE"
python grafico.py
```

[Protocollo iniziale](PROTOCOLLO.md) · [Estensione sul trasferimento](TRASFERIMENTO.md) · [Estensione sulla rosa](ROSA.md) · [Decisioni mensili](results/decisioni.csv.gz) · [Controllo dei prefissi](results/prefisso_nativo.csv)
