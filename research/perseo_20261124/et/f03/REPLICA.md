# Riprodurre F03

29 dicembre 2026 · Dal ramo di ricerca usare la directory di questa revisione. Il [piano](PIANO.md) precede le nuove simulazioni, ma la scelta di H segue l'esplorazione dello stesso storico.

## Conti e incertezza

Conservare questa cartella intatta e scegliere una radice di lavoro vuota. Occorrono Linux, Python 3.12.16 con asserzioni attive, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++, bash, unzip e sha256sum. I moduli complementari indicano le proprie dipendenze. Prima di eseguire controllare sorgenti e impronte degli archivi nelle copie private. Alcuni passaggi caricano file pickle ed eseguono sorgenti nativi. Usare un ambiente isolato e archivi verificati. Non occorre trasmettere prezzi o credenziali.

Impostare P alla cartella di questo README, A alla cartella degli ZIP privati identificati da [archivi.sha256](archivi.sha256), R a una nuova cartella di lavoro e LIB alla radice degli archivi privati anche storici. Gli esempi presuppongono percorsi assoluti. I file elencati in [privati.sha256](privati.sha256) sono in Perseo_F03.zip nella cartella ricerca. Le impronte verificano l'identità di un file. A parità di contenuti numerici possono variare a seconda della piattaforma o del contenitore.

```bash
mkdir "$R"
cd "$R"
bash "$P/prepara.sh" "$A"
for file in anni bande cataloghi concentrazione controlli mesi_cataloghi meta ripetizione
do
  cmp "$P/$file.csv" "esiti/$file.csv"
done
cmp "$P/controllo_BP.csv" controllo_BP.csv
mkdir origine
(cd origine && bash "$P/dati/ripeti.sh" "$LIB" "$R")
for m in TR USA EU
do
  python3 filiera.py "$m" "$R/origine/nuovi"
done
sha256sum --quiet -c "$P/privati.sha256"
mkdir controprova
python3 "$P/revisore/verifica.py" "$R" "$R/controprova"
python3 "$P/revisore/bande.py" "$R" "$R/controprova"
```

[prepara.sh](prepara.sh) ricostruisce le griglie W16 senza innesti, seleziona le sole matrici W19 necessarie tramite [piani19.py](piani19.py), ricalcola con attribuzione.py la base W31 ed esegue [f03.py](f03.py) e [inferenza.py](inferenza.py). Il primo controllo della cassa usa la funzione adatta di code/prenota.py, con riesame attivo e margine 0,02. I due programmi ereditati e la tabella di controllo provengono da Perseo_Verifiche.zip, SHA-256 `3978a741576688517187ccba6b88d671f78486aaf37aa5d70d385725e43b4b56`. [filiera.py](filiera.py) sostituisce le proposte W19 e il segnale S11 con le versioni rigenerate e confronta gli array a ogni taglio. [catena.csv](catena.csv) raggruppa i file per area, ramo, scenario e termine. [esecuzione.csv](esecuzione.csv) affianca attribuzione.csv e cataloghi.csv su area, scenario e ramo, con catalogo intero a 82 mesi e cassa prenotata.

Per aprire una traiettoria, usare `numpy.load` con il file AREA_nav.npz, chiave days per le date e ad esempio FULL_cap_rit_prenotata_H per i saldi. Stessa chiave nel file AREA_ordini.npz. L'indice day si riferisce a days e id alla griglia W16 dell'area. I saldi comprendono i dividendi previsti dal motore. I dati giornalieri e le matrici individuali restano privati.

## Repliche storiche e livelli di prova

Usare ogni volta una copia nuova. I comandi sono quelli degli ZIP identificati dalle impronte, salvo le precisazioni seguenti. I manifesti interni consentono il confronto separato dal codice produttore. Evitare di verificare solamente gli output già estratti. Conservarli fuori dalla directory di esecuzione quando il programma li rigenera.

- Per ET12–14 eseguire replica.sh in et12 dopo aver spostato results. Per ET175, EQ19 ed ET202B seguire il [modulo storico](storico/README.md). U47 richiede [l'archivio originale](https://github.com/AM1975MA/Test/blob/90621fcc563e3b99d5b8fb1524049b7f03f2ec14/research/perseo_20261124/u47/PERSEO_U47_TEST_SU_U44_20261128.zip). Eseguire controllo47.py con il percorso dello ZIP e una cartella di uscita, poi la verifica distinta del [motore storico](dati/LEGGIMI.md).
- W10 è limitato a ridge.py per TR, USA ed EU sulle griglie di cui sopra con gli input W06. Per W11 e W12 usare i conti W10 archiviati, poi prova, statistiche, episodi per W11 o diagnosi per W12, revisione. W14 riutilizza le dipendenze di W13, compila trail.cpp ed esegue test e coda per area, poi verifica. W15 ripete analisi su rev e sost nei tre scenari, conti per area, controllo_trail, verifica, extra e rapporto. W16 ricostruisce i parametri, le griglie e i dieci esiti da W09–W13 e D2 con il proprio codice.
- W13 rimane condizionato. I tre file AREA_F7.csv di F29 sono stati sostituiti nella seconda esecuzione dagli esatti verifiche/AREAF7.csv dello ZIP W09. Rigenerato conto13.py con costruisci.py. Usati tagli.py, calibra.py, prova.py nei due modi per le tre aree, statistiche.py, verifica.py e diagnosi.py con le griglie e gli obiettivi W10 disponibili. Non completato il passaggio autonomo rigenera.py dell'archivio. I 31 esiti concordano anche nella seconda esecuzione. [Due input](ingressi_W13.csv) differiscono dal manifesto originario. La versione W09 reperita di ridge_full.csv.gz entra nel controllo delle scadenze. Il file pairs.pkl ricostruito entra nella calibrazione. Non si presume l'equivalenza delle versioni assenti.
- W21 usa W19 e W20 verificati e le griglie ricostruite. Eseguire estrai.py, prefissi.py, esegui.py, statistica.py, verifica.py e rientri.py come in replica.sh. Per W22 eseguire calcola.sh con cartella privato inizialmente assente. Per W21N usare il solo collaudo storico con prefissi W21, collaudo.py, stop.py, verifica.py e test_registro.py, conservando il modello vuoto di gennaio. I dati simulati nei test del validatore non alimentano il registro.
- [riscontri.py](riscontri.py) prende in ordine la directory degli ZIP, et12, la radice con W11–16 ricalcolati, quella con W21, W21N e W22, la radice W10 e il percorso di uscita per impronte.csv. Il riepilogo raccoglie 478 riscontri, inclusi il modello vuoto e il prefisso riutilizzato. I 64 esiti ET175 sono [separati](storico/esiti_ET175.csv). Le istruzioni per LightGBM e gli spareggi sono nel [modulo ranking](ranking/README.md). La copertura integrata si ottiene con assembla.py in una copia, a partire dalla mappa storica e dalle prove aggiuntive elencate nel programma. Una scheda rappresenta una voce del registro, anche quando il pacchetto contiene più varianti.

## Convenzioni di lettura

cap_rit indica lo scenario centrale. vol1 è lo stress congiunto. prenotata applica entrambi i tetti di volume, mediana solo quello storico, sempre con prenotazione finanziaria. FULL indica il catalogo intero. Le metà sono quindici coppie complementari per area con sovrapposizioni fra coppie. I tagli temporali conservano lo stato del conto. dopo_avvio parte dalla prima apertura mensile successiva alla prima stima Ridge. I mesi sono valorizzati da apertura ad apertura. Il CAGR annualizza con 365,2425 giorni, il MaxDD usa il massimo progressivo alle aperture. Il Calmar divide il CAGR per il valore assoluto del MaxDD. Il Sortino usa media dei rendimenti giornalieri per radice di 252, divisa per la radice della media dei quadrati delle sole parti negative, includendo gli zeri degli altri giorni. Le bande usano differenze mensili logaritmiche espresse in punti e moltiplicate per 12 dopo la media.
