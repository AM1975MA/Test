# W06 · Riscontro della seconda esecuzione

Il 26 dicembre 2026 la replica in una directory nuova, con gli stessi ingressi privati e senza copiare esiti W06, ha riprodotto il contenuto numerico di tutti i 64 file finali di dati e il rapporto HTML. I passaggi aggiuntivi separa.py, convalida.py e rapporto.py sono stati eseguiti in sequenza dopo stat.py e inclusi alla fine della procedura. La verifica riguarda la riproducibilità tecnica nello stesso ambiente.

Dopo bash W06/replica.sh eseguire `python W06/impronte.py | diff -u W06/contenuto.txt -`. Per gli NPZ lo script confronta gli array e tutti i campi registrati, escludendo i byte di allineamento delle strutture C++. Per il CSV gzip confronta il testo decompresso, escludendo l’ora di compressione. Per gli altri risultati confronta i byte. Gli ordini hanno giorno, identificativo, prezzo, quantità, commissione e indicatore di stop. Le impronte dei dati necessari sono in fonti.sha256.

La verifica non aggiunge informazioni sulla disponibilità storica delle fonti. I dati dei singoli strumenti e i registri degli ordini restano nell’archivio privato.
