# U65 · Addestramento locale su famiglie deduplicate

Il [rapporto](RAPPORTO_PERSEO_U65.md) riporta i risultati primari e l'esperimento successivo per fasce di volatilità. I due disegni sono archiviati nel [protocollo primario](PROTOCOLLO.md) e nel [protocollo esplorativo](PROTOCOLLO_VOLATILITA.md).

## Riproduzione

Servono Python, NumPy, pandas, SciPy e scikit-learn. Dalla cartella U65, con il [pannello congelato U64](../u64/results/PANNELLO_MENSILE.npz) e il registro U64 nel checkout, eseguire:

```bash
export OPENBLAS_NUM_THREADS=1
python addestra_tr.py
python controllo.py
python entro_fascia.py
```

NUMERO_CLASSI.npz conserva la molteplicità eleggibile di ogni famiglia e mese, comprensiva degli ISIN con storia sufficiente al segnale. Il solo controllo PESO_CLONI usa questi conteggi come pesi, mantenendo una riga per famiglia. Per ricostruire il file dai prezzi U64, eseguire addestra_tr.py con l'opzione --prezzi e il percorso di u64_cache/prices.npz prodotto da [catalogo.py](../u64/catalogo.py). La base riproduce esattamente i nomi U64 e i rendimenti con entrambi i ritardi.

FIT.csv e FIT_FASCE.csv includono i coefficienti dell'ultimo modello stimabile al 13 novembre 2026, identificato da ultimo=True. MESI.csv e MESI_FASCE.csv registrano le decisioni, gli ISIN, le famiglie e gli esiti ai due ritardi. CONFRONTI.csv e CONFRONTO_FASCE.csv usano solo mesi misurabili per entrambi i modelli in ciascuna metrica. Il rendimento in queste tabelle è la media aritmetica mensile della coppia lorda. Le colonne percentile sono frazioni da 0 a 1. CODE_SINTESI.csv conta ogni singola posizione con esito disponibile e quindi al ritardo di una seduta può avere un denominatore diverso dai confronti appaiati. CONFRONTO_FASCE_ANNI.csv identifica il periodo di calendario in cui cambia il segno. Il valore 2026 copre gennaio-giugno, LUG_OTT i quattro cicli successivi.

controllo.py ricalcola con scikit-learn 12 fit di riferimento, controlla il calendario di ogni stima, gli ISIN e i nomi scelti per ogni mese primario. entro_fascia.py ricalcola indipendentemente quattro fit della variante per fasce. Le verifiche ripetono il risultato dai dati congelati. I periodi finali del progetto sono già stati consultati.
