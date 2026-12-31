# Replica e controlli F26

Il pacchetto privato Perseo_F26.zip contiene le serie giornaliere, le stime, le scelte, i rami e gli eseguiti simulati sotto sim26. I due rapporti nella cartella out sono autonomi. La cartella f26 contiene la prova. Le dipendenze in f23 e f25 sono le stesse della simulazione. La pubblicazione su GitHub è limitata a codice, aggregati di strategia, protocolli e impronte.

## Verificare i risultati archiviati

Estrarre in una cartella vuota. Eseguire i comandi dalla radice estratta, prima di rigenerare altri file. Non servono gli archivi di ingresso per questa verifica.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f26/privati.sha256
python3 f26/verifica26.py
```

Per ricostruire segnali, addestramento e conti da zero usare un'altra cartella con le sole directory di codice f23, f25 e f26. I programmi saltano gli archivi di gruppo già chiusi. Preparare gli undici [archivi di ingresso](archivi.sha256) originari in una cartella indicata da ARCHIVI. Python 3.12 con NumPy, pandas, SciPy e Matplotlib. Esecuzione su Linux con fork. Per verificare l'interfaccia usare Playwright per Node e il percorso di Chromium nella variabile CHROMIUM.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash f26/ripristina.sh "$ARCHIVI"
for area in TR USA EU
do
  python3 f26/liste.py "$area" 2
  python3 f26/conti.py "$area" 2
  python3 f26/extra.py "$area" 2
done
python3 f26/analisi.py
python3 f26/verifica26.py
python3 f26/calibrazione.py
python3 f26/grafico.py
python3 f26/rapporto.py
node f26/test.cjs
```

Il ripristino ricostruisce le barre da fonti private e verifica i 525 [file di ingresso](ingressi.sha256) più il riscontro F25-S conservato nel suo archivio. Le date finali delle coppie sono usate solo per interrompere la sostituzione quando cessa di esistere. Nessuna durata futura entra nel modello. I controlli delle sei finestre troncate verificano le stime del secondo livello e le esecuzioni B ed E a liste già costruite. I coefficienti di F23, le stime e le scelte interne sono stati riprodotti su 186 addestramenti. La cassa, gli ordini e i vincoli vengono riscontrati con il verificatore F23 separato dal simulatore. Nelle rigenerazioni l'ordine dei file e la compressione possono cambiare le impronte. Verificare anche la corrispondenza numerica.

## Come leggere le prove

- FULL è il catalogo. 01A–15B identificano le trenta metà W17 di ciascun mercato. O è F23 E originale. Z è il riferimento di progetto F13. L esegue il piano libero c1 senza filtro. A, B, C, D ed E sono le cinque prove del [protocollo](PIANO.md). F applica le scelte di stallo di O c1 al piano libero c1, comprese le prove a due sedute. [R e X](DIAGNOSI.md) sono diagnosi successive. Solo per TR c2, J e K eseguono a due sedute i piani D ed E con la decisione di stallo di c1.
- Nei CSV in risultati, gli importi sono in euro per TR ed EU e dollari per USA. I rendimenti sono in percentuale. I confronti sono sempre contro O a parità di scenario. Il calo nel triennio usa i massimi storici già raggiunti. Le sedute di stallo si contano dal 63° giorno consecutivo sotto il massimo storico. La variabile attesa_max è la più lunga attesa consecutiva. I flag di O su sé stessa indicano sette pareggi, due criteri richiedono un miglioramento.
- In segnale, comuni conta le sostituzioni di entrambe le liste per data e nome proposto. Stesso_primo conta le graduatorie con la medesima prima scelta nelle tre finestre. Jaccard indica la media dell'intersezione dei tre decimi superiori divisa per la loro unione. Il numero di ETF idonei riguarda la prima selezione. Il numero di ETF classificati richiede almeno una graduatoria con capacità di distinguere gli strumenti.
- In decisioni, idonee e ammesse sono coppie prima della risoluzione dei conflitti. Conflitti e sedute_diverse si riferiscono a sedute. Le ultime quattro colonne descrivono l'opportunità del modello E, ripetuta a livello di scenario. In rami si confrontano le date, unendo le sostituzioni simultanee. Il confronto comune è sul capitale iniziale, in punti base dopo 21 aperture. I rami B e D partono dallo stato completo del controllo. La regola E seleziona un ramo oppure mantiene O. Le finestre possono sovrapporsi.
- In calibrazione sono inclusi soltanto i casi in stallo con stima disponibile. Le medie previste e realizzate riguardano quelli selezionati. Le prime 12 date servono alla stima, gli errori interni maturano successivamente. Il regressore del secondo livello usa il numero di coppie, peso, condizioni di mercato e di stallo, stabilità del primo, intersezione dei decili, minimo percentile del primo, variazione e distanza dei ranghi, conferma di D, accordo B/D e differenze di punteggio. Il campo storico acc dei file privati contiene il flag quiet di F23.
- In omissioni lo scarto è in punti percentuali di rendimento composto su mesi comuni, eliminando i tre contributi più favorevoli per scarto logaritmico. In bande la grandezza è in punti base logaritmici medi mensili e ogni famiglia contiene trenta differenze. Le serie costanti hanno variabile pari a zero. In incroci si contano i panieri che rispettano le condizioni simultaneamente nei due scenari base o in tutti e quattro.
- Le serie mensili dei cataloghi sono disponibili per [c1](risultati/mensili_c1.csv), [c2](risultati/mensili_c2.csv), [s1](risultati/mensili_s1.csv) e [s2](risultati/mensili_s2.csv). Il file pacchetto.sha256 resta su GitHub fuori dall'archivio. I dati correnti si fermano al 2 novembre 2026 per tutti i conti.
