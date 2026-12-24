# Replica L04P17B

Estrarre l’archivio privato e lavorare dalla cartella che contiene p17b. Per consultare i risultati bastano i file inclusi. Per ricalcolare tutto servono i due archivi privati in /ETF, Perseo_EQ17_dati.zip e Perseo_L04P17.zip. Collocarli sotto input/ETF. Il file input.sha256 identifica i dati effettivi. Le versioni sono in versions.txt.

```bash
set -e
unzip -qo input/ETF/Perseo_EQ17_dati.zip 'pannelli/*'
unzip -qo input/ETF/Perseo_L04P17.zip 'p17/*'
sha256sum -c p17b/input.sha256
python p17b/fit.py
sha256sum -c p17b/locked.sha256
python p17b/score.py
python p17b/check.py
python p17b/verify.py
python p17b/render.py
sha256sum -c p17b/manifest.sha256
```

Per ricalcolare solo le statistiche con previsioni ed esiti inclusi usare `python p17b/review.py`. I CSV compressi riservati restano nel pacchetto. Il ramo contiene codice, risultati aggregati e impronte.

## Dizionario

- locked contiene le probabilità esterne e le variabili note all’origine. details aggiunge M2, copertura e differenziale futuro fra i tre settori ultimi e i tre primi. I nove settori seguono l’ordine dei ticker in fit.py. TR ed EU usano i simboli EXV3, EXV1, EXH1, EXV4, EXH4, EXV5, EXH3, EXH9 e EXV6 su Xetra. USA usa XLK, XLF, XLE, XLV, XLI, XLY, XLP, XLU e XLB. La classificazione è quella delle proxy L04S3. Il catalogo è multi-asset.
- W usa rendimenti a 1, 5, 10 e 20 giorni, volatilità a 20 e partecipazione a 5 e 20. OLD usa il taglio della prima origine settimanale. noB omette entrambe le partecipazioni, no5 solo quella a cinque. freq è la frequenza dei rialzi già maturi, cond la frequenza nello stesso regime. daily replica il modello giornaliero.
- R usa perdita positiva in valore assoluto divisa per volatilità a 20 per radice di 5 e distanza log dal massimo sul percorso delle ultime 20 variazioni di mercato. E usa differenza tra medie delle prime tre e delle ultime due sedute per perdita lorda ponderata e quota in discesa. D usa deviazione standard fra nove rendimenti e quota dei nove in rialzo meno partecipazione di catalogo. I tre blocchi sono azzerati fuori regime prima della standardizzazione. I modelli sono stimati su tutte le settimane.
- metrics riporta probabilità e classificazione, cases gli esiti per condizione, rotation gli scarti relativi. In bands e basket_summary il vantaggio è Brier del primo meno Brier del secondo, vedi pairs in score.py. B, joint, R, E, D sono i cinque primari. RW, EW, DW aggiungono un solo blocco a W. sh indica la media su tutti gli ordini. n è il numero di date. no24, no25 e no26 omettono gli esiti esterni dell’anno dal punteggio. Il modello non viene riaddestrato per queste omissioni.
- contrasts confronta sottogruppi. Le bande al 95% escludono repliche con un gruppo vuoto. Con pochissimi confronti sono inaffidabili. Le frequenze sono frazioni, i rendimenti in cases, rotation e nei contrasti di rendimento sono log rendimenti moltiplicati per cento. Le colonne in punti di Brier sono in unità naturali. ex ricalcola mercato e condizione escludendo i candidati. I nove ETF guida restano riferimenti fissi.
- audit registra le finestre, checks la controprova numerica, reconstruction il confronto sui prezzi, missing la sensibilità EU. extra, extra_locked ed explore sono controlli esplorativi successivi al punteggio. W_to_R_allweeks valuta solo le date deboli con variabili di rimbalzo attive durante tutte le settimane. La soglia di una deviazione standard è diagnostica.
