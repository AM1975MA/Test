# Riprodurre U61

[Rapporto](RAPPORTO_PERSEO_U61.md) · [Protocollo mensile](PROTOCOLLO.md) · [Protocollo annunci Fed](PROTOCOLLO_EVENTI.md)

Usare la radice di lavoro U60 e i suoi input indicati nel [README U60](../u60/README.md). I richiami alla versione precedente riguardano i pannelli, le graduatorie di controllo, il calendario mensile del riferimento e i suoi titolari storici. La funzione di previsione mensile in run61.py si alimenta con le sole osservazioni di prezzo disponibili prima dell'apertura. Si richiedono Python 3.12, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17. Per il recupero facoltativo del foglio Excel serve openpyxl.

Dalla radice del replay, usare i percorsi effettivi della checkout e degli archivi.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
u61_code=/percorso/Test/research/perseo_20261124/u61
u61_inputs=/percorso/archivi
python -B "$u61_code/run61.py" --inputs "$u61_inputs" --out u61data
python -B "$u61_code/event61.py" --inputs "$u61_inputs" --out u61data --event-file "$u61_code/results/SHOCK_DERIVATI.csv"
python -B "$u61_code/summarize61.py" --out u61data
python -B "$u61_code/verify61.py" --inputs "$u61_inputs" --out u61data
(cd "$u61_code" && sha256sum -c RISULTATI.sha256)
```

Per rigenerare gli shock dal [file originario della San Francisco Fed](https://www.frbsf.org/wp-content/uploads/USMPD.xlsx), sostituire --event-file con --workbook e il percorso del file. Il codice controlla lo SHA-256 dell'edizione impiegata. Il database riporta le variazioni del tasso in punti percentuali. La colonna shock_bp le converte in punti base. Il timestamp è nell'ora locale di New York. La pubblicazione delle matrici di prezzo segue le condizioni degli archivi originari U60.

| File | Contenuto |
|---|---|
| SCORE per mercato e anno | Array NumPy in doppia precisione con identificativi, date, tutti i punteggi residui e totali prima della revisione. Il valore mancante segnala inammissibilità. |
| SCELTE, MESI | Ticker A/B fissati, cutoff, beta, numero di ETF ammissibili, esiti alle aperture. Il portafoglio esaminato investe metà capitale in ciascun ETF. |
| SINTESI_MESI, MESI_COMUNI, CORRELAZIONI_DI_RANGO | Differenziali di log-patrimonio, accuratezza mensile e Spearman. Le due posizioni possono avere più esiti osservabili della coppia completa. |
| SHOCK_DERIVATI, EVENTI, SCELTE_EVENTI | Eventi ammessi dal filtro economico, finestre reali del paniere, selezioni congelate e numero di precedenti usati nella stima. |
| SINTESI_EVENTI, EVENTI_COMUNI, INTERVALLI, QA | Risultati antecedenti, contemporanei e successivi, controlli di copertura e verifiche indipendenti. |

I rendimenti nei CSV sono in frazione. Gli intervalli al 95% sono simultanei entro ciascun esperimento nei tre panieri e due esecuzioni. Si usano 8.000 ricampionamenti, blocchi circolari sincronizzati di sei mesi per il mensile e di tre eventi per la Fed. Non sono intervalli estesi a tutte le ipotesi precedenti del progetto. Le osservazioni fino al 1º luglio 2026 distinguono lo storico dalla successiva estensione. L'esito lordo mensile termina alla prima apertura della revisione seguente e l'esito dei comunicati cinque intervalli di apertura dopo l'ingresso. Nessun esito assente viene imputato.
