# Replica e controlli F24

Archivio privato Perseo_F24.zip. Estrarre in una cartella vuota. I rapporti HTML e PNG in out sono autonomi. Sim24 contiene le tracce sintetiche e i dati privati della prova per mercato. I file f23 e f23tr riproducono le dipendenze in uso. Per verificare saldi e indici già consegnati, dalla radice estratta, prima di rigenerare file, eseguire

```bash
sha256sum --quiet -c CONTENUTI.sha256
python3 f24/verifica.py
```

Per una ricostruzione da zero usare un'altra cartella con le sole directory di codice f23, f23tr e f24. Non riutilizzare sim24, i processi saltano gli archivi di gruppo già chiusi. Preparare i 13 [archivi di ingresso](../f23/archivi.sha256) originari, Perseo_F23.zip per sim23 e Perseo_F23_TR.zip per simtr. La versione TR libera è solo un riferimento. [Impronte in ingresso](ingressi.sha256) · [File prodotti in privato](privati.sha256). Python con NumPy, pandas, SciPy e Matplotlib. Processi Linux con fork. Per controllare l'HTML servono Playwright per Node e un browser Chromium indicato da CHROMIUM.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash f23/ripristina.sh "$ARCHIVI"
unzip -qo "$ARCHIVI/Perseo_F23.zip" 'sim23/*'
unzip -qo "$ARCHIVI/Perseo_F23_TR.zip" 'simtr/*'
sha256sum --quiet -c f24/ingressi.sha256
for area in TR USA EU
do
  python3 f24/impara.py "$area"
  python3 f24/conti.py "$area" 2
  python3 f24/riesame.py "$area" 2
done
python3 f24/analisi.py
python3 f24/persistenza.py TR
python3 f24/estremi.py
python3 f24/verifica.py
python3 f24/grafico.py
python3 f24/rapporto.py
node f24/test.cjs
```

Una versione diversa delle librerie o del formato di compressione può cambiare le impronte delle rigenerazioni. Verificare anche la corrispondenza numerica. Le esecuzioni sono state separate per mercato e gruppo. Nessuna chiave di produzione è stata modificata.

## Dizionario

- O è E originale di F23, L è la precedente scelta libera TR, Z è F13. A–E sono le cinque regole cumulative con il dimensionamento di F23 E. R è la correzione aggiunta dopo la prima lettura. g e G richiedono il cambio intero sul piano originale e con la regola di scelta F24 completa rispettivamente, su stati autonomi.
- FULL è il catalogo. 01A–15B identificano le 30 metà per mercato. Fisso 1 unità per eseguito. Base c1 e c2 a 1 e 2 sedute, volume 10%, 15 punti base per lato, stop altri 10. Stress s1 e s2, 1%, 30 più 50. Sono simulazioni in euro per TR ed EU e dollari per USA. Volumi e aperture effettivi entrano nella fase di esecuzione, non nella scelta della stessa seduta.
- I CSV aggregati sono in risultati. I mesi sono conservati per [c1](risultati/mensili_c1.csv), [c2](risultati/mensili_c2.csv), [s1](risultati/mensili_s1.csv) e [s2](risultati/mensili_s2.csv). Il file unificato mesi.csv è ricostruito dal programma analisi.py. I nove criteri nel piano usano O come confronto tranne per G rispetto a g. I flag tecnici di O contro se stessa non misurano il superamento degli obiettivi. I due margini stretti richiedono miglioramenti. Le bande al 95% sono puntuali, non corrette per tutte le varianti. Le finestre più brevi di 24 mesi hanno solo statistiche descrittive.
- Per ogni gruppo conti.npz e R.npz contengono NAV, ordini, vincoli e proposte indicizzati per scenario e versione. I CSV scelte registrano soggetti, previsioni, alternative e risultati a 21 aperture. I campi identificativi fanno riferimento all'ordine del mercato sim8, con anagrafica W17 riallineata come in f23/collettivo.py. Nel riesame R suggerito precede il controllo finale degli errori. Le colonne paia e segno_invertito in decisioni sono compilate per A–E e G. In R valgono zero perché l'osservatore di entrambi i ritardi è E c1. I campi vuoti negli esiti indicano mancanza di dati futuri o assenza di eventi applicabili.
- Previsioni.npz nelle cartelle di mercato contiene per FULL giorno relativo h, indice del candidato, 4 rendimenti netti relativi stimati con livello storico aggiunto e probabilità del rialzo. Le matrici dei coefficienti di ogni gruppo sono nei file fit.npz. La selezione interna usa la perdita relativa per le prime quattro colonne e Brier per la quinta. Ingressi osservabili sino ad h−1 e capienza di vigilia. Stima ogni mese sulle etichette con h+2+21+5 entro l'inizio del mese. Prima della maturazione resta la proposta del piano.
- La quantità teorica per le etichette assume 5.000 unità, costo per due lati 34 o 64 pb e riempimento proporzionale alla capienza in ingresso. Il residuo resta in cassa. La permanenza aggiunge al punteggio la spesa evitata come approssimazione. Per misurare la permanenza si usa il rendimento lordo del detenuto già presente. Le misure a 21 non sono ricostruzioni del conto con stop.
- Il segnale previsto di rialzo è confrontato nelle tabelle segnale e TR_segnale con la stessa disponibilità dell'insieme dei cinque obiettivi. Forti_alti in segnale aggrega i casi del decile. La verifica successiva estremi usa solo l'orizzonte a una seduta, con pari peso per data a entrambi i gruppi. Le frequenze possono quindi differire. I risultati teorici non osservabili sono esclusi dalle medie.
- Conti principali pari a 2.628 più 372 di riesame. Ricalcolati O in tutti i gruppi e g sui cataloghi con uguaglianza di saldi ed eseguiti. Z è importato e ricontrollato, L è richiamato dalla prova precedente e non contato tra i 3.000. [Controllo contabile](risultati/verifiche.csv) separato con 5.202.000 saldi e 2.732.531 eseguiti. Scarto massimo inferiore a 0,000000001 unità. [Riscontro](risultati/riscontro.csv) delle serie aggregate. Per tutti i cataloghi sei tagli alla storia di addestramento e sei ripetizioni dei conti E e R c1 a dati temporali limitati per la simulazione, con stime congelate. Le quattro ricostruzioni di persistenza sono separate. Sono autocontrolli tecnici sullo stesso archivio, senza validazione prospettica.
