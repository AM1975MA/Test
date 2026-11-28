# Riproduzione Perseo U47

Il rapporto è in `RAPPORTO_PERSEO_U47.md`. `PROTOCOLLO.md` e `PROTOCOLLO.sha256` identificano la campagna fissata prima dei conti. Il codice si appoggia agli stessi input originali dei replay U45 e U46. Estrarre i loro archivi accanto alla cartella `u47_robustezza`, seguire i README U45 e U46 per predisporre `review_src` e le serie `u46_causale/results/U44_INTERO_NAV.csv` e `U38_INTERO_NAV.csv`. Il ramo con la decisione U44 è il commit `cd11f30654db92ea97e0410a07d0839386f231ca` di `AM1975MA/Test`.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python u47_robustezza/run47.py
python u47_robustezza/decision47.py
python u47_robustezza/analyze47.py
```

| File | Contenuto |
|---|---|
| `TUTTI_CONTI.csv` | Risultati aggregati, quattro scenari, intero periodo, sottoperiodi e anni |
| `CONTI.csv` e `CONTI_DECISIONE.csv` | Conti per origine del nuovo modulo |
| `NAV.csv` e `NAV_DECISIONE.csv` | Curve alla valorizzazione di apertura |
| `PIANI.csv` e `PLACEBO_SINTESI.csv` | Scelte mensili aggiuntive, data della fonte e confronti casuali |
| `RAMI_DECISIONE.csv` e `FIT_DECISIONE.csv` | Rami pre-ordine, previsioni e maturità delle etichette |
| `INTERVALLI.csv` | Intervalli appaiati e simultanei, perdita di vantaggio omettendo i tre mesi migliori |
| `QA_PORTAFOGLI.json` e `QA_FINALE.json` | Omissioni, parità del riferimento e verifiche contabili e temporali |

Spese, ordini, esposizione media e perdita peggiore a 21 sedute sono statistiche del conto integrale e sono ripetute sulle righe dei sottoperiodi. Un delta positivo nel MaxDD rappresenta una riduzione della perdita massima. I delta logaritmici annualizzati negli intervalli non sono i delta di CAGR. Per una verifica dell'integrità eseguire `sha256sum -c MANIFEST_SHA256.txt` dalla cartella `u47_robustezza`.
