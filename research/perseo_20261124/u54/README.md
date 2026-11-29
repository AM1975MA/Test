# Riproduzione U54

Il [rapporto](RAPPORTO_PERSEO_U54.md) confronta il rientro ordinario U44 con tre attese sullo stesso ETF. Il [protocollo](PROTOCOLLO.md) è congelato nel [commit di protocollo](https://github.com/AM1975MA/Test/commit/10c4557cad6ded89dae67a23ec561af43a113caa).

Preparare gli archivi e i dati come indicato in [U48](../u48/README.md), [U51](../u51/README.md) e [U52](../u52/README.md). Mantenere `u52_conferma_coppia/results/NAV.csv` per la verifica di parità. Eseguire dalla radice dei dati, con il percorso della checkout adattato alla posizione locale.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B Test/research/perseo_20261124/u54/run54.py
python -B Test/research/perseo_20261124/u54/analyze54.py
```

| File in `results/` | Contenuto |
|---|---|
| `CONTI.csv`, `NAV.csv` | 48 conti completi, sottoperiodi e serie alle aperture |
| `ATTESA.csv` | Rinvii attivati, scadenze e acquisti effettivi |
| `EVENTI.csv`, `SINTESI_EVENTI.csv`, `COPERTURA_EVENTI.csv` | Confronti appaiati a 5 e 21 sedute, copertura e differenze per episodio |
| `INTERVALLI_CONTO.csv`, `INTERVALLI_EVENTI.csv`, `CONCENTRAZIONE.csv` | Intervalli simultanei e contributo dei mesi più favorevoli |
| `QA.json`, `QA_FINALE.json` | Parità con U44, verifiche temporali e contabili |

Le grandezze economiche sono frazioni. I NAV sono normalizzati a uno. `release` è la prima apertura a cui termina il vincolo U54 e `order` è l'acquisto effettivo, se osservato entro la finestra. Nei conti il numero di applicazioni conta gli inizi di un'attesa. Gli intervalli sugli eventi ricampionano medie per mese in blocchi di sei mesi e gli intervalli di conto usano sei mesi di rendimenti logaritmici appaiati. Un Δ MaxDD positivo indica una perdita massima più contenuta.
