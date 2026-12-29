# Verifica indipendente delle graduatorie di F12

Il controllo usa solo NumPy, pandas e SciPy, senza importare codice di calcolo F12. Ricostruisce le seconde sedute mensili, le 21 variabili e la normalizzazione dai pannelli congelati di F29 e dalle composizioni W17. Il programma legge da F08 calendario e identificativo del riferimento. Per ciascuna decisione ricava le variabili da 127 sedute fino alla vigilia e ritira dalla coda di apprendimento solo gli esiti a 21 sedute conclusi da almeno altre cinque. Ricalcola i coefficienti tramite minimi quadrati sui sistemi cumulati con penalità proporzionale al numero di mesi. Controlla graduatorie, primo e secondo, configurazioni e trattamenti dei pari merito. Solo a verifica conclusa apre le finestre successive per riscontrare i rendimenti lordi dei due ETF, le percentuali oltre le soglie e la presenza tra i due migliori a consuntivo.

Dalla radice di replica con asserzioni attive eseguire il comando seguente, impostando DEST sulla cartella di uscita.

```bash
python3 -B f12/revisione/verifica.py tmp8/data sim8 sim12 "$DEST"
```

- **ranking** · 6.386 revisioni su 93 composizioni. Tutte le 63.860 coppie coincidono. Lo scarto assoluto massimo dei punteggi è inferiore a 1,1 × 10⁻¹⁴. Il margine minimo osservato fra fine dell'ultima etichetta e decisione è 17 sedute, grazie alla cadenza mensile.
- **esiti** · 61.130 coppie valutabili, 1.800 escluse per mancanza di almeno un estremo di prezzo, altre 930 fuori orizzonte. Scarto massimo sui rendimenti sotto 5,1 × 10⁻¹² punti percentuali. Questi esiti a 21 sedute sono distinti dai conti simulati con costi.
- **parita** · Per C il primo è a pari merito in 843 di 6.386 revisioni, incluse 5 su 69 in TR, 9 su 69 negli USA e 13 su 68 in EU. Decide l'ordine degli strumenti. Il secondo di C differisce da CC in 6.356 revisioni, incluse tutte quelle dei cataloghi. L'ordine delle colonne può incidere sulle scelte a pari merito. Le metà si sovrappongono e i conteggi sono tecnici.

Il riscontro condiziona i risultati alle composizioni e alle serie disponibili. Non certifica la negoziabilità storica, l'assenza di selezione nei cataloghi o la disponibilità in tempo reale dei dati rettificati. Conti e selettori economici hanno una verifica separata.
