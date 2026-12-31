# Replica e controlli F25

Archivio privato Perseo_F25.zip. Estrarre in una cartella vuota. I rapporti HTML e PNG in out sono autonomi. Sim25 contiene le tracce sintetiche e i dati privati della prova per mercato. I file f23 e f24 riproducono le dipendenze in uso. Per verificare saldi e indici già consegnati, dalla radice estratta, prima di rigenerare file, eseguire

```bash
sha256sum --quiet -c CONTENUTI.sha256
python3 f25/riscontro.py
```

Per una ricostruzione da zero usare un'altra cartella con le sole directory di codice f23, f24 e f25. Non riutilizzare sim25, i processi saltano gli archivi di gruppo già chiusi. Preparare i 13 [archivi di ingresso](../f23/archivi.sha256) originari, Perseo_F23.zip per sim23 e Perseo_F23_TR.zip per simtr. La prova supplementare su TR riusa i piani della versione libera. [Impronte in ingresso](ingressi.sha256) · [File prodotti in privato](privati.sha256). Python con NumPy, pandas, SciPy e Matplotlib. Processi Linux con fork. Per controllare l'HTML servono Playwright per Node e un browser Chromium indicato da CHROMIUM.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash f23/ripristina.sh "$ARCHIVI"
unzip -qo "$ARCHIVI/Perseo_F23.zip" 'sim23/*'
unzip -qo "$ARCHIVI/Perseo_F23_TR.zip" 'simtr/*'
sha256sum --quiet -c f25/ingressi.sha256
for area in TR USA EU
do
  python3 f25/code25.py "$area"
  python3 f25/conti.py "$area" 2
done
python3 f25/stallo.py TR
python3 f25/ritardo.py TR
python3 f25/analisi.py
python3 f25/riscontro.py
python3 f25/grafico.py
python3 f25/rapporto.py
node f25/test.cjs
```

Una versione diversa delle librerie o del formato di compressione può cambiare le impronte delle rigenerazioni. Verificare anche la corrispondenza numerica. Le esecuzioni sono state separate per mercato e gruppo. Nessuna chiave di produzione è stata modificata.

## Dizionario

- O è E originale di F23. Z è il riferimento di progetto F13. A–E sono le cinque prove cumulative. g e G richiedono l'intera quantità rispettivamente su piano originale e su F25 completa. L è F23 libera di TR. S accoglie le sue candidature diverse solo nello stallo di O, P solo fuori. Queste ultime due prove sono successive. I registri di simulazione, gli ordini e le stime individuali rimangono nel pacchetto privato. Per le stime della prima fase previsioni.npz riporta nell’ordine indice di piano, strumento, probabilità giù e su, tre medie condizionate, punteggi A e B e probabilità giù e su con sola volatilità.
- FULL è il catalogo. 01A–15B identificano le trenta metà per mercato. Base c1 e c2 a una e due sedute, volume 10%, fisso 1 ed altri 15 punti base per lato, stop altri 10. Stress s1 e s2, 1%, fisso 1 e 30 più 50 per gli stop. Simulazioni in euro su TR ed EU e dollari negli USA. Le aperture e i volumi realizzati intervengono nell'esecuzione. Il periodo da inizio 2020 a chiusura del 2 novembre 2026 contiene 82 intervalli fra le prime aperture mensili.
- I CSV aggregati sono in risultati. Le serie mensili si trovano nei file mensili_c1, mensili_c2, mensili_s1 e mensili_s2. Le misure di rendimento sono percentuali in conti e anni. La riga O rispetto a sé stessa contabilizza sette pareggi, due test chiedono un miglioramento. I confronti sono con O eccetto G rispetto a g. Il calo nel triennio usa i massimi storici già raggiunti. Il conteggio delle sedute di stallo include ogni seduta dal 63° giorno consecutivo sotto il massimo in poi. È diverso dalla più lunga attesa consecutiva di un massimo (attesa_max).
- In segnale le colonne brier e riduzione_MSE esprimono la riduzione percentuale dell'errore rispetto al controllo indicato. Valori negativi indicano un peggioramento. Le colonne su, giu e r sono percentuali medie per data. Nei tre CSV grezzi per mercato sono frazioni e gli errori sono livelli. Le graduatorie usano le righe valide alla data e misurano il risultato dove disponibile. Le viste ripetute non sono casi indipendenti.
- In rami i valori medi e mediani sono punti base sul patrimonio della partenza comune a 26 aperture, con esecuzione e rientro simulati. Le durate sono limiti massimi. In decisioni le scelte sono deviazioni di piano su percorso autonomo. Le colonne sui veti indicano cause potenzialmente sovrapposte sul primo candidato B. Lo scarto in omissioni è in punti percentuali di rendimento composto su mesi comuni, eliminando in ordine decrescente di vantaggio logaritmico. In bande la grandezza è in punti base logaritmici medi mensili. Ogni famiglia di 30 comprende cinque versioni per tre mercati per due aggregazioni. Le serie identiche hanno variabile uguale a zero.
- In ritardo i valori 1 e 2 indicano il ritardo del piano libero e dell'osservatore di stallo. Le righe L e O controllano il piano libero ritardato e l'originale. Effetti contiene la scomposizione aritmetica della differenza S c2 meno S c1 per misura, con ricalcolo delle quantità.
- Il programma riscontro.py può verificare i risultati archiviati senza la catena storica degli ingressi. I rami, le simulazioni indipendenti e i controlli su periodi troncati sono ricalcolati solo nella replica integrale. Il file privati.sha256 si riferisce ai risultati originali. Il file pacchetto.sha256 è conservato su GitHub esternamente all’archivio. Ambiente usato con Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3 e Matplotlib 3.10.8.
