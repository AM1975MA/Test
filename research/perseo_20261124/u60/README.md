# Riproduzione U60

[Risultato](RAPPORTO_PERSEO_U60.md) · [Protocollo](PROTOCOLLO.md) · [Diagnosi degli strati](NOTA_ATTRIBUZIONE.md)

Predisporre la radice del replay come in [U48](../u48/README.md), con il checkpoint U20–27 e gli input U45 elencati in quel pacchetto. Estrarre U46, U47, U48 e U51 nelle rispettive cartelle originali. I tre pannelli originari U19 vanno sotto `review_src/u19_raw` come indicato nel [README U46](../u46/README.md). Gli input per il prolungamento sono i tre archivi OLC100 di [U55](../u55/README.md), `OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip` e `PERSEO_U19_DATI_COMPLETI.zip` di [U59](../u59/README.md). Gli score di giugno e precedenti sono quelli contenuti nelle fonti U40 e OLC99 già richieste da U45. I quattro nuovi score europei e TR sono nei CSV pubblicati con U55 e U59. Per gli USA si usa TOP2_CONTEXT_REVALUE_FUSION dell'archivio OLC100. Conservare le directory u55, u57 e u59 di questa checkout accanto a u60.

Comandi dalla radice del replay, con Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17 e scikit-learn 1.8. Sostituire le due directory di esempio con i percorsi della checkout e degli archivi. `cache_tr` è una cache della stessa procedura di raccordo U59, ricostruita in automatico se assente.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
u60_code=/percorso/Test/research/perseo_20261124/u60
u60_inputs=/percorso/archivi
python -B "$u60_code/ranking60.py" --inputs "$u60_inputs" --out u60data
for geo in USA EU TR; do
    python -B "$u60_code/account60.py" "$geo" --out u60data
done
python -B "$u60_code/summarize60.py" --out u60data
python -B "$u60_code/verify60.py" --out u60data --inputs "$u60_inputs"
(cd "$u60_code" && sha256sum -c RISULTATI.sha256)
```

| File | Contenuto e unità |
|---|---|
| COPERTURA, TOP10, COPPIE | Calendario e cutoff, score e statistiche note, direzione fissata ed esiti a entrambe le aperture. `hi` è l'ETF preferito dal nativo. Un valore negativo di `direction` indica preferenza per `lo`. |
| SINTESI_RANK, RANK_MESE, INTERVALLI_RANK | Log-rendimenti in frazioni, senza annualizzazione. L'incremento sul nativo include gli accordi a zero. Le coppie con uguale regolarità sono astensioni. Il 95% è simultaneo fra tre mercati e due ritardi. |
| SLOT, CAMBI_E_ESITI, COPERTURA_SLOT | Opportunità reali per A/B, motivi di astensione e risultati dei singoli cambi. Le righe per i due livelli di costo o i due ritardi rappresentano scenari dello stesso evento. |
| CONTI, NAV, CONTO_MESE, ROBUSTEZZA_CONTO | Conti completi e patrimonio giornaliero normalizzato all'avvio. La sensibilità azzera i tre migliori differenziali positivi di log-rendimento mensile e ricompone la ricchezza dell'intero periodo. |
| ATTRIBUZIONE, QA | Differenze di CAGR annuo in frazione, contributo marginale dei livelli e verifica indipendente di graduatorie, esiti e curve. |

Le aperture finali del periodo storico sono al 1º luglio 2026. Le valutazioni del solo ranking includono il 2 luglio per la sensibilità ritardata dell'ultimo mese e l'estensione fino all'inizio di novembre. I quattro conti economici di stress seguono l'orizzonte U44 comune. I soli controlli aggiuntivi sui livelli usano il caso nominale. Le righe economiche con costo zero mantengono il codice di scenario 15 nella colonna bps per identificare i piani congelati al costo nominale. Le commissioni effettive lì sono zero. I file di dettaglio dei conti sono separati per mercato e compressi con gzip.
