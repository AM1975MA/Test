# PR6 · Procedura di replica

2 gennaio 2027. Usare una directory pulita con il contenuto dell’archivio privato Perseo_PR6_replica.zip. Le fonti esterne all’archivio sono già nel progetto ETF. Raccogliere in una directory separata i file elencati in pr2/ingressi.sha256, pr3/fonti.sha256 e pr6/fonti.sha256. Mantenere i nomi originali. Servono Bash, unzip, sha256sum, compilatore C++, Python 3 e le dipendenze numeriche di PR5. Dalla radice estratta eseguire i comandi seguenti.

```bash
sha256sum --quiet -c priv6.sha256
bash pr6/replica.sh /percorso/archivi
sha256sum --quiet -c pr6/risultati.sha256
```

Per il PDF eseguire `python3 pr6/pdf.py Perseo_PR6_TR.pdf` con ReportLab e la variabile LATO impostata sulla directory contenente Lato_400Regular.ttf e Lato_700Bold.ttf.

## Controlli

1. [Tempi](tempi.py) e [Z](verifica_z.py). Riprodotti gli stati di Z e le previsioni F13 sui 31 panieri a partire dagli input interni conservati, senza riaddestrare i modelli. Verificati 2.893 cambi, 13 variabili e quattro previsioni alla base di RQ. Gli esiti di addestramento erano conclusi prima del piano. Le etichette settimanali usate risalgono ad almeno cinque sedute prima, le mensili ad almeno 18. Le date non attestano la consegna del fornitore.
2. [Conti](confronta.py). Due strategie per tre ritardi e 31 panieri. C++ e Python, controllo patrimoniale, volumi oscurati nella fase di esecuzione e confronto di 124 conti a uno e due giorni con PR5, ordini compresi. Nessuna variazione al piano per scegliere il ritardo.
3. [Vigilia](vigilia.py). Il motore usa l’ultima chiusura valida precedente. A zero sul completo coincide sempre con quella della vigilia per 1.048 movimenti. Nei 30 sottopanieri 89 movimenti su 31.911 risalgono più indietro, al massimo sette sedute. Nessun movimento irrisolto.
4. [Sensibilità](controlli.py). Nuova esecuzione a ogni singolo rinvio rimosso. 4.999 ricampionamenti circolari di blocchi di sei mesi con seme 20270102, stesse date per strategie, ritardi e panieri. Bande simultanee al 95% sui tre ritardi, calcolate separatamente per il completo e la media. La famiglia dei confronti differisce da PR5. Le 30 metà condividono titoli e periodi.
5. [TradingCalc](out/tc.csv). Dodici curve da 1.741 intervalli, completo e capitale medio, verificate con versione 2.17.0. La replica usa richieste e risposte archiviate e ricalcola le metriche localmente. Il calo della curva media può differire dalla media dei cali individuali.

Una seconda esecuzione in directory pulita ha riprodotto i dieci CSV per impronta. Dati puntuali, registri e risposte del servizio rimangono nell’archivio privato. [Tempi](out/tempi.csv) · [Origine](out/origine.csv) · [Prezzi](out/prezzi.csv) · [Chiusure](out/vigilia.csv)
