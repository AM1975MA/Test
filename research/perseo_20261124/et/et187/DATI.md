# ET187 · Come leggere e replicare

## Struttura

Il ramo Test conserva codice, protocolli e tabelle aggregate. L'archivio privato Perseo_ET187.zip conserva anche il rapporto HTML, le impronte, il diario retrospettivo e i dati per conto. Il diario di 419 righe comprende 143 letture TR, 143 USA e 133 EU. Non va importato nel registro prospettico.

- [out](out) raccoglie la prova primaria. I CSV compressi con gzip si leggono direttamente con pandas. Le misure economiche e gli errori sono in frazioni. Le differenze logaritmiche vanno moltiplicate per 10.000 per leggerle in punti base.
- [extra](extra) contiene le cinque combinazioni esplorative aggiunte. [tempo](tempo) contiene le tre varianti con calendario.
- [taglie.csv](taglie.csv) espone l'effetto della dimensione del paniere. Taglia 0 indica il gruppo dei 90 panieri di verifica, 40, 60 e 80 le percentuali di catalogo, 100 l'unico catalogo completo. diffMed sottrae le mediane, medDiff prende la mediana delle differenze individuali. entro4 conta i conti entro il limite di rischio rispetto a UNICA in tutti i quattro scenari.
- [durata.csv](durata.csv) separa gli esiti noti a posteriori per durata. La colonna date conta le aperture distinte. I casi su panieri diversi alla stessa data sono correlati.
- tmp187 conserva iso, pred, conti e ordini per mercato e diario_storico.csv. extra187 e tempo187 conservano conti e ordini aggiuntivi. Le tre cartelle restano private.
- [AVANTI.md](AVANTI.md) descrive i dati richiesti per la registrazione su nuove date. Tutti gli esempi del test del registro sono sintetici.

## Controllo dell'archivio estratto

Ambiente della replica Linux, Bash, Python 3.12, numpy 2.3.5, pandas 2.2.3, zstandard 0.25, unzip, sha256sum, g++ con C++17. Pandoc serve solo per rigenerare il rapporto. Eseguire i comandi dalla radice estratta, lasciando intatti i percorsi relativi.

```bash
bash et187/replica.sh
python -B et187/test_registro.py
python -B et187/dettagli.py
sha256sum --quiet --check et187/SHA256SUMS
python -B et187/rapporto.py copia.html
cmp Perseo_ET187.html copia.html
```

La prima istruzione controlla le impronte di tutti i file elencati e verifica direttamente il conto principale. Il file SHA256SUMS esclude solo sé stesso dal pacchetto. Il rapporto usa i numeri arrotondati del README e un grafico derivato dalle bande.

## Ricalcolo integrale da dati precedenti

Occorrono le sei versioni originali di Perseo_ET173.zip, Perseo_ET181.zip, Perseo_ET182.zip, Perseo_ET184.zip, Perseo_ET185.zip e Perseo_ET186.zip nella stessa directory. [replica.sh](replica.sh) ne controlla le impronte prima del ricalcolo. Non richiede connessioni a fonti di mercato. Sostituire gli esempi di percorso con quelli locali. Per la seconda variabile usare la directory mostrata a fine prima fase, quella che contiene tmp187 ed et182.

```bash
bash et187/replica.sh /percorso/archivi
nuova=/percorso/perseo187.XXXXXXXX/replica_et182.XXXXXXXX
bash et187/replica_extra.sh "$nuova"
bash et187/replica_tempo.sh "$nuova"
python -B "$nuova"/et187/dettagli.py
python -B "$nuova"/et187/diario.py
cmp et187/taglie.csv "$nuova"/et187/taglie.csv
cmp et187/durata.csv "$nuova"/et187/durata.csv
cmp tmp187/diario_storico.csv "$nuova"/tmp187/diario_storico.csv
```

La ricostruzione del diario richiede anche i dati precedenti nella nuova replica. I tre script confrontano i risultati con le tabelle distribuite e, quando presenti, le matrici private. Variazioni di librerie numeriche, compilatore o compressione possono modificare i byte. Verificare sempre gli scarti numerici prima di interpretare una differenza.
