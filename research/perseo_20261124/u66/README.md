# Perseo U66

**Correzione del confronto Top 2 TR.** Le coppie BASE e CURVA qui archiviate precedono l’applicazione obbligatoria del veto fra cluster. Per le scelte corrette di entrambe le versioni consultare [U67](../u67/RAPPORTO_PERSEO_U67.md).

I [risultati](RAPPORTO_PERSEO_U66.md) si riferiscono al paniere TR deduplicato di U64. U65 fornisce la base verificata. Il [primo protocollo](PROTOCOLLO.md) fissa la prova sui precedenti di famiglia e la correlazione del secondo ETF. La [prova successiva](PROTOCOLLO_CURVA.md) è stata formulata dopo la lettura del primo esperimento. I blocchi di ricampionamento misurano l'incertezza della singola prova. Le precedenti esplorazioni sugli stessi mesi possono aumentare l'ottimismo della valutazione.

## Riproduzione

Dalla cartella U66 in un checkout contenente U64 e U65, con Python, NumPy, pandas, SciPy e scikit-learn:

```bash
export OPENBLAS_NUM_THREADS=1
python selezione.py
python curva.py
python verifica.py
```

Per ricostruire gli input derivati e controllare tutte le correlazioni dai prezzi iniziali, eseguire ciascun comando con --prezzi seguito dal percorso del prices.npz generato da U64. Per la riproduzione dai file congelati, CORRELAZIONI.csv contiene coppie ordinate primo ETF / candidato effettivamente consultato. NOVEMBRE.npz contiene l'unico ciclo parziale, con caratteristiche, rappresentanti, esiti e date. È indicizzato nello stesso ordine del pannello U64. Il rappresentante viene determinato prima di consultare il rendimento successivo. Soltanto per questo ciclo i modelli usano la nuova stima di ottobre.

I file SCELTE e SCELTE_CURVA registrano due quotazioni di ingresso e uscita (ritardo zero o una seduta), con le identità fissate al segnale. La finestra parziale termina all'ultima quotazione archiviata e ha solo ritardo zero. Vincente e peggiore indicano quartili relativi, indipendentemente dal segno del rendimento in euro. In CONFRONTI e CONFRONTI_CURVA il saldo è il numero di successi meno il numero di scelte nel quarto inferiore, per coppia e per mese. Le colonne totale_base e totale_variante sono somme sui mesi appaiati per la metrica indicata. Per i rendimenti rappresentano somme aritmetiche. I cumulati nel rapporto sono composti sui cicli completi.

FIT_CURVA conserva i cinque coefficienti del modello base e i venti della variante. L'ordine è quello delle cinque caratteristiche U65 seguito dai gruppi di cinque termini per ciascun nodo −0,25, 0 e +0,25. PER_ANNO contiene i differenziali di saldo. Nella riga STORIA_SENZA_3 sono esclusi i tre differenziali mensili più alti e il 2026 anteriore a luglio è parziale. QA verifica la parità con U65, l'assenza di doppioni, la ricostruzione delle metriche e tre stime indipendenti della variante.
