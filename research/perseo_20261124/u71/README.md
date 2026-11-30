# Perseo U71 · Precedenti storici e precisione delle scelte

[Rapporto](RAPPORTO_PERSEO_U71.md) · [PDF](RAPPORTO_PERSEO_U71.pdf) · [Protocollo iniziale](PROTOCOLLO.md) · [Protocollo sul percorso del mercato](PROTOCOLLO_TRAIETTORIE.md).

## Riproduzione

Usare la directory dei dati U62/U69, i file indicati nel [README U69](../u69/README.md) e i prezzi TR congelati di U64. I digest originari sono in [U69/INPUTS.sha256](../u69/INPUTS.sha256). Python con NumPy, pandas, SciPy e scikit-learn. Dalla directory di replay, assegnare alle variabili i percorsi effettivi. La verifica statistica con valuta71.py funziona anche sui soli risultati pubblicati insieme a U69.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python "$U71/studio71.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
python "$U71/valuta71.py"
python "$U71/controllo_periodi.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
```

Gli output MESI per mercato contengono le due posizioni ordinate, le famiglie, i cluster e i percentili a entrambi i ritardi. PRECEDENTI documenta tutte le finestre effettivamente scelte. Per PERIODI_U69 sono le più vicine per stato di mercato. Per SCENARI riguardano il singolo ETF. Per TRAIETTORIE comprendono distanza, date delle finestre e controllo dell'assenza di sovrapposizione degli esiti. RANK conserva l'ordine intero di tutte le famiglie a ogni data (zero = assente dal ranking). ORACOLO registra il limite retrospettivo certo e ottimista per rosa con due cluster distinti. Nel limite ottimista si ammette che ogni esito ignoto possa vincere.

In SINTESI, accuracy_calendar è il numero accertato di vincenti diviso per due volte il numero di decisioni; optimistic_calendar tratta le posizioni comprate con esito mancante come vincenti. accuracy_observed esclude gli esiti ignoti. Il percentile usato per la soglia è il rango medio centrato tra le famiglie ammissibili dal rendimento osservabile, comprese quelle senza punteggio nativo. delta_ref è lo scarto di precisione sul calendario rispetto a RIF_U69 nelle stesse date; delta_ic confronta la correlazione di rango. Gli intervalli del 95% mantengono insieme le due posizioni e ricampionano mesi in blocchi circolari di sei, con gli stessi indici temporali per tutti i mercati. I limiti marginali sulle percentuali sono descrittivi. I limiti simultanei riguardano le dodici differenze tra quattro candidati e riferimento locale, per l'esecuzione ordinaria. Il controllo sulle finestre distribuite nel tempo è diagnostico e usa intervalli marginali.

Le valutazioni storiche USA ed Europa usano le aperture, TR le chiusure. Per il ritardo alternativo si spostano entrambi gli estremi di una seduta senza cambiare la previsione. I cataloghi sono ricostruiti con gli archivi disponibili a novembre 2026 e possono omettere strumenti ritirati o riflettere denominazioni successive. Il paniere ampio TR comprende anche strumenti negoziati sulle materie prime. I risultati riguardano capacità di selezione e qualità dell'ordine. Per il confronto economico U44 su 34 mesi consultare [U70](../u70/CONFRONTO_DIRETTO_U44.md).

Il controllo diretto in controllo_periodi.py usa lo stesso numero di finestre non sovrapposte della regola TRAIETTORIE, distribuite regolarmente fra le prime e le ultime ammissibili e pesate allo stesso modo. È un controllo sull'intera scelta e ponderazione degli episodi. Su sei decisioni verifica anche che troncare fisicamente ai rispettivi limiti di data le serie dei prezzi e dei rendimenti per il nuovo fit restituisca i medesimi ordinamenti. QA.json confronta, fra l'altro, ordini e risultati 2024–26 con gli archivi U69 indipendenti.

[Origine mobile nelle verifiche di previsione](https://otexts.com/fpp3/tscv.html)
