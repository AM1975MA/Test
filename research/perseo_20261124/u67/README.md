# U67 · Veto obbligatorio sui cluster del paniere TR deduplicato

Il [rapporto corretto](RAPPORTO_PERSEO_U67.md) sostituisce per queste due strategie i confronti Top 2 di U66. La funzione [scegli_coppia](veto.py) è il punto di selezione comune a BASE e CURVA. Richiede una graduatoria con una riga per famiglia e un cluster noto per ciascun ETF selezionato. L'esito in assenza di una coppia ammissibile è cash. U67 verifica le decisioni mensili del modello TR. I risultati del conto operativo completo U44 appartengono a un altro confronto.

[Protocollo](PROTOCOLLO.md) · [Costruzione originale dei cluster](../u46/universe.py) · [Regola di sostituzione U46](../u46/portfolio.py)

## Come riprodurre le decisioni

Con Python, NumPy, pandas, SciPy e scikit-learn, dalla cartella U67 in un checkout che includa U46 e U64–U66 eseguire:

```bash
export OPENBLAS_NUM_THREADS=1
python valuta.py
python verifica.py
```

Per ricostruire tutti i cluster richiamando cluster_sample da U46, passare a entrambi i comandi --prezzi seguito dal percorso del prices.npz di U64. Si usano solo i rappresentanti locali ammissibili alla data e le quotazioni fino alla chiusura precedente. La nuova appartenenza mensile è calcolata prima di leggere gli esiti. La verifica ripete indipendentemente con scikit-learn tre partizioni complete e controlla la scelta effettuata su tutte le date. I numeri di cluster non identificano settori permanenti e si interpretano esclusivamente all'interno dello stesso mese.

CLUSTER.npz allinea date e famiglie U64, usando −1 per le famiglie assenti o non classificate. SELEZIONI.csv riporta prima e seconda scelte precedenti, nuovi ISIN, famiglie, gruppi e posizione in graduatoria. COPERTURA.csv contiene numero di candidati e cluster per data. ESITI.csv include i due ritardi di osservazione sui cicli completi e una sola osservazione per la finestra parziale di novembre. CONFRONTI.csv misura i rendimenti e i percentili dei titoli selezionati su mesi appaiati, con intervalli su blocchi circolari di sei mesi e 5.000 estrazioni riproducibili. Per la copertura, il cash e i rendimenti cumulati verificare RENDIMENTI.csv. Una data priva dell'esito di una posizione non viene considerata rendimento zero.
