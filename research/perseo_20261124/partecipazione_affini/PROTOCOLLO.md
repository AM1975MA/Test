# Partecipazione affini — 2026-12-07
Stato: codice depositato, non eseguito. Base immutabile b024fadb1e3a4acbe037f00b9680e4917b31a7d6.
Ipotesi: informazione incrementale della partecipazione residua degli affini oltre AFFINI. Non equivale a breadth dei componenti azionari degli ETF.
Fase 1: ablation individuale, Brier appaiato sulle code, USA/EU/TR, full ed esclusione 2025, quinto superiore di rischio. Controllo prefix/full obbligatorio. Intervalli bootstrap esplorativi non corretti per confronti multipli; blocchi di tre date (non necessariamente tre mesi). Verificare anche stabilità annuale e placebo prima della promozione.
Nota: coherence5 nella prima implementazione è algebraicamente equivalente a 2*breadth5-1; non considerarla evidenza indipendente. Sostituire con persistenza del segno o dispersione prima di interpretare questa variante.
Fase 2, soltanto dopo evidenza predittiva: replay nativo con costi e pesi congelati e confronto U109, LOCALE e AFFINI; non ancora implementato.
Esecuzione nel runtime nativo, dopo impostazione PERSEO_WORK e INPUT_PERSEO come in direzione_affini/riproduci.sh:
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python features.py
python stima.py
```
Blocco: runtime chat privo dei file NPZ corretti e archivi nativi e di accesso di rete Git diretto. Nessun risultato finanziario nuovo.
