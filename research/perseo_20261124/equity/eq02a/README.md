# EQ02A · Perché le azioni hanno perso nel 2026?

22 dicembre 2026 · [Piano di diagnosi](https://github.com/AM1975MA/Test/blob/34c423575581adfc619aff36c3b98cef61ccf22c/research/perseo_20261124/equity/eq02a/PIANO.md) · [Approfondimento dopo i primi risultati](https://github.com/AM1975MA/Test/blob/1bb0e8d3a4d08d1ddfefcac9c253e931d814c407/research/perseo_20261124/equity/eq02a/ESTENSIONE.md) · [EQ02](../eq02/README.md) · [Dati e limiti di EQ01](../eq01/DATI.md)

**Il rendimento delle due azioni scelte si è invertito, mentre il mercato saliva.** La stima è progressiva sul catalogo bloccato. La ricostruzione dell'universo usa informazioni successive. Ricerca retrospettiva, senza nuova ottimizzazione né promozione.

## 1. Quali informazioni erano già disponibili?

Le decisioni mensili usano dati fino alla chiusura precedente la seconda apertura USA. Il 3 gennaio 2024 U94 aveva 40 mesi di esempi con ultimo esito il 4 dicembre 2023. Il 2 ottobre 2026 erano 73 con ultimo esito il 2 settembre. Gli esiti fra aperture sono calcolati nell'archivio completo ma la regressione ammette solo intervalli già terminati. Nei [19 controlli sui campi temporali](tempi.csv) ogni data osservata precede il rispettivo limite. Sono inclusi i registri di graduatoria, proposte e pesi e le stime B/C di DIN, O_7 e Freno. Le barre intragiornaliere servono a simulare l'attivazione dello stop già fissato. Il prezzo di esecuzione reale resta incerto.

Ho interrotto la storia al 5 gennaio e al 2 ottobre 2026 e alterato gli input di prezzo e volume dell'ultima seduta. [Stesse coppie, pesi iniziali e stati di ranking](controllo.txt) del controllo A, condiviso con B, fino a ciascun taglio nei 21 universi. La verifica riguarda il selettore a universo fisso. Non ripete ogni passaggio del conto a ogni singola data.

**Limiti fuori dal modello.** La composizione IWV del 18 dicembre 2026 è posteriore alla fine del test, 2 novembre. Le società uscite possono mancare. La selezione per disponibilità 2020–23 e controvalore 2023 condiziona anche gli esempi anteriori. Le serie rettificate sono quelle dell'estrazione. Non conosciamo il segno né l'entità della distorsione su questa strategia. La scelta delle varianti ha riutilizzato date già osservate. Serve una prova separata su composizioni storiche, comprese le uscite, e date nuove a regole congelate.

## 2. La qualità della selezione

A e B condividono le 34 coppie. B riaddestra i moduli di gestione. Il selettore azionario è un adattamento rispetto al progetto ETF. Le differenze di performance tra i due progetti non isolano la classe di strumento.

| Misura | 2024 | 2025 | 2026 fino al 2 novembre |
|---|---:|---:|---:|
| UNICA A netta | +154,29% | +128,70% | −39,25% |
| Coppie 50/50 lorde | +233,51% | +76,01% | −32,54% |
| Coppie 50/50 nette | +221,94% | +70,55% | −34,39% |
| SPY lordo | +26,43% | +17,71% | +11,62% |
| Mille azioni passive lorde | +14,44% | +11,43% | +11,82% |
| Coppie in perdita fra piani | 2/12 | 4/12 | 8/10 |
| Coppie sopra la media dei mille | 9/12 | 6/12 | 1/10 |
| Scelte sotto la mediana dei mille | 7/24 | 10/24 | 15/20 |
| Percentile mediano realizzato delle scelte | 76,7 | 66,3 | 22,4 |

I rendimenti di conto sono variazioni tra prime aperture annuali fino all'ultima data, comprensive dei titoli ereditati. Il paniere passivo parte equiponderato nel 2024 e poi mantiene le quantità. Le statistiche delle scelte usano intervalli fra seconde aperture, chiusi il 2 novembre per l'ultimo piano. I titoli ripetuti contano a ogni selezione. [Piani](piani.csv) · [Riepilogo](selezione.csv) · [Mercato](mercato.csv).

### La graduatoria distingue i vincitori?

Medie aritmetiche mensili delle differenze di rendimento lordo fra piani, in punti percentuali. Ogni gruppo è equiponderato. La correlazione di Spearman è calcolata sui mille titoli ogni mese e poi mediata. I pari sono, per ciascuna azione scelta, le dieci altre società dello stesso settore più vicine per volatilità nelle precedenti 63 variazioni di apertura. Non sono controllati dimensione, liquidità, eventi societari o altri fattori.

| Misura | 2024 | 2025 | 2026 parziale |
|---|---:|---:|---:|
| Correlazione fra graduatoria U94 e rendimenti successivi | −0,011 | −0,037 | −0,034 |
| Primi 100 meno universo | +0,15 | −0,57 | −0,46 |
| Primi 20 meno universo | −0,23 | +0,09 | −0,53 |
| Primi 2 meno universo | +10,21 | +4,73 | −4,89 |
| Coppia finale meno universo | +10,80 | +5,13 | −4,64 |
| Coppia finale meno pari | +9,95 | +3,52 | −7,97 |

Nel 2026 la coppia finale coincide con i primi due in 9 piani su 10. L'ordinamento complessivo non mostra una relazione positiva stabile neppure nei due anni di forte guadagno. Il risultato dipende dagli estremi. La debolezza dei primi 20 non dimostra che investire su 20 risolva il problema. Sono 34 periodi, di cui 10 nel 2026, con dipendenze fra scelte. [Dettaglio](ranghi_mese.csv) · [Medie](ranghi_anno.csv).

## 3. Volatilità, concentrazione e gestione

Nel 2026 la volatilità mediana delle singole azioni è 38,17%, contro 16,07% dei 76 ETF USA eterogenei e 12,15% di SPY. Deviazione standard campionaria dei rendimenti logaritmici fra aperture per radice di 252. Tra i mille titoli 651 guadagnano. Il decimo percentile rende −28,58%, il novantesimo +59,56%. La dispersione crea possibilità in entrambe le direzioni. Al momento della selezione la volatilità mediana storica a 63 sedute era 78,44% per le scelte A/B contro 37,24% per la mediana delle mediane mensili del catalogo. Sono finestre diverse dalla volatilità realizzata sull'intero periodo.

Nel 2025 CTMX ha contribuito per +62,90 punti del capitale iniziale dell'anno in UNICA A. Nel 2026 AAOI, ABAT e FORM pesano rispettivamente −16,50, −9,29 e −7,38 punti. MU apporta +15,75 punti. Tutti i sei settori negoziati hanno contributo netto negativo. [Contributi](contributi.csv) in USD e in punti sul patrimonio iniziale del periodo, comprese posizioni a cavallo d'anno e costi. Rimuovere una posizione cambierebbe le altre e il percorso del capitale.

| Conto 2026 | Prima degli oneri a quantità invariate | Oneri in punti | Netto | Ordini | Stop |
|---|---:|---:|---:|---:|---:|
| UNICA A | −31,86% | 7,38 | −39,25% | 175 | 50 |
| X A | −39,86% | 5,86 | −45,72% | 137 | 30 |
| X B | −38,28% | 4,39 | −42,67% | 91 | 17 |
| X C | −4,78% | 4,23 | −9,02% | 77 | 11 |

[Quadratura dei 18 conti annuali](gestione.csv) entro 0,000001 USD. Oneri simulati di 1 USD e 15 punti base a ordine. Arrotondamenti indipendenti. La riaggiunta contabile degli oneri lascia fissi gli eseguiti. Non separa l'effetto causale degli stop da esposizione e pesi. X B riduce gli stop rispetto a X A senza risolvere la selezione. In C, che cambia anche le coppie, il 50/50 netto fa +6,47% nel 2026 contro −9,02% di X C. Qui la gestione merita un esame distinto.

## Replica

Estrarre l'archivio privato originale Perseo_EQ02.zip, affiancare la cartella eq02a a eq02, usare le dipendenze e verificare le impronte secondo [le istruzioni EQ02](../eq02/RIPRODUZIONE.md). Eseguire dalla radice con un solo thread BLAS. Il codice non scarica dati.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B eq02a/prefisso.py > eq02a/controllo.txt
python -B eq02a/audit.py
python -B eq02a/graduatoria.py
```
