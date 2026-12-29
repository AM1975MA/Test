# Replica F07 e F06D

Fascicolo Perseo_F07.zip. Il materiale comprende la cartella f07 con codice e risultati aggregati, f06d per la diagnosi, sim3 con simulazioni private, tmpd per i conti diagnostici privati e il grafico Perseo_F07.png. Le impronte dei risultati privati sono in [privati.sha256](privati.sha256). I dati contenenti prezzi e quantità restano nell'archivio privato. Per rieseguire la simulazione occorre anche Perseo_F06.zip della stessa cartella ETF, SHA-256 `7ce725e3ef34cd7d4fbb4059e3f060b90e533acedb9abf6e4f5e4f74469d32a0`. Estrarlo in orig accanto a f07. [Replica a monte](https://github.com/AM1975MA/Test/blob/3f98e28b4c0f9342c932ae904ccc6ac4724d545b/research/perseo_20261124/et/f06/REPLICA.md).

## Comandi

Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e Matplotlib 3.10.8. Eseguire dalla radice estratta del fascicolo F07. Il programma non comunica con broker o servizi esterni.

```bash
set -euo pipefail
unset PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c CONTENUTI.sha256
(cd orig && sha256sum --quiet -c CONTENUTI.sha256)
sha256sum --quiet -c f07/privati.sha256
D=$(mktemp -d)
python3 -B f06d/calcola.py orig "$D/tmpd" "$D/diagnosi"
diff -qr f06d/risultati "$D/diagnosi"
for m in TR USA EU
do
  python3 -B f07/prova.py orig "$D/sim3" "$m"
done
diff -qr sim3 "$D/sim3"
python3 -B f07/analisi.py "$D/sim3" "$D/risultati"
python3 -B f07/concentrazione.py "$D/sim3" "$D/risultati"
diff -qr f07/risultati "$D/risultati"
python3 -B f07/verifica/verifica.py orig "$D/sim3" "$D/verifica" TR USA EU
for tabella in "$D"/verifica/*.csv
do
  cmp "$tabella" "f07/verifica/$(basename "$tabella")"
done
python3 -B f07/grafico.py "$D/sim3" "$D/Perseo_F07.png"
```

Per verificare le decisioni e la cassa dai movimenti inclusi è sufficiente eseguire il programma di verifica su sim3 e orig. Il controllo completo è stato ripetuto e ha dato tabelle identiche. Il confronto con il primo piano a otto regole, facoltativo, usa [la versione iniziale](https://github.com/AM1975MA/Test/tree/839a11975b2505b58b7afc979addc20909ec6e60/research/perseo_20261124/et/f07) per generare una cartella sim con gli stessi argomenti di prova.py. Con `python3 -B f07/identita.py sim sim3 tmpd` risultano identici tutti i 3.072 percorsi comuni e i conti I di F06D. Tutti i percorsi a sedici regole sono stati rigenerati da zero e confrontati con le esecuzioni per fasi. I saldi e gli ordini coincidono byte per byte.

## Convenzioni

Il primo obiettivo è 10.000 in euro per TR ed EU e in dollari per USA. L'ETF di mercato è quello indicato da bm nei piani congelati di F06. Non si presume che fosse disponibile su ogni piattaforma a ogni data. Gli ETF comuni al piano e al riferimento condividono la posizione, con precedenza alle uscite urgenti e ai blocchi da stop. Nel motore è stato esteso il riesame della scadenza del blocco anche al passaggio alla sola quota passiva. Nessuno stop sul riferimento nelle simulazioni osservate. Nessuna variazione nelle statistiche dopo la correzione.

- c1 e c2 includono 1 per eseguito, 15 punti base proporzionali, altri 10 per lo slittamento sugli stop e limite al 10% dei volumi. s1 e s2 usano 30 e 50 punti base e l'1% dei volumi. Il suffisso indica una o due sedute di ritardo. Quote intere, obiettivo massimo 95%, acquisti entro il 102% della chiusura precedente, disponibilità prima delle vendite, limite basato sulla mediana delle 20 sedute precedenti e sulla capienza osservata a posteriori per la simulazione. La cassa non rende. Distribuzioni accantonate su TR, prezzi rettificati in USA ed EU.
- Le date di piano sono gli inizi mese F06, con le decisioni di allocazione calcolate prima dell'esecuzione. Per gli indicatori di rendimento si arriva al massimo all'apertura della vigilia. Per L il rapporto usa aperture distanti 63 sedute, somma delle distribuzioni successive all'apertura iniziale più apertura finale al numeratore. Il valore di confronto è la media dei rendimenti, con i pesi positivi degli strumenti di H nel piano del nuovo mese rinormalizzati. Tolleranza di parità 1e−12. I filtri basati sul saldo usano c1 anche sotto stress. I sottoperiodi partono dalla prima apertura, con precedenza della valorizzazione sulle operazioni. Il 2 novembre 2026 serve solo a valorizzare ottobre.
- I risultati dei cataloghi riportano CAGR per inizio, fino2023, dal2024, fino2025 e rendimenti semplici per nel2023 e nel2026. Per breve il conto riparte da 10.000 alla prima apertura del 2024 con segnali maturati e costi ricalcolati. Costi è la somma di oneri fissi e proporzionali. Lo slittamento è nei prezzi. I cambi riguardano il piano mensile. Il segno positivo del differenziale sul calo indica minore perdita. Le pause sono intervalli tra massimi raggiunti o eguagliati, fino al termine disponibile se incompleti.
- I rendimenti successivi nelle tabelle segnali sono tra aperture con una seduta di ritardo, ultimo intervallo troncato. Le colonne mercato e vantaggio sono frazioni, rend indica percentuali. Il conteggio delle previsioni sul saldo inizia dopo tre mesi. Per errori si usano tutte le decisioni, separando indice e cassa. Le somme sono punti logaritmici. Il confronto indicativo di H con I o con zero individua le rinunce. I saldi delle politiche sono ricalcolati con la propria cassa. I delta degli altri mesi includono gli effetti successivi di quelle scelte. Saldi mensili e dipendenza usano invece i mesi di calendario. In dipendenza il rendimento di entrambi i conti viene posto a zero nei mesi indicati, lasciando invariata la durata ed evitando di reinvestire su percorsi ipotetici.
- Le bande usano serie mensili delle differenze di 100 volte il logaritmo dei fattori di crescita. Per le metà si usa la media aritmetica delle 30 serie. Le mediane dei CAGR appaiati sono separate. Si ricampionano mesi a blocchi circolari comuni di 6, 3 o 12 mesi, 10.000 volte con seme 29032026, e si prende il quantile al 95% del massimo scarto centrato assoluto diviso per la deviazione standard di ogni contrasto. Correzione su 72, 132 o 174 confronti secondo il piano. Ciascuna famiglia riguarda un unico scenario, durata e blocco. Le simulazioni non correggono tutta la ricerca precedente. Non si riaddestrano i piani H a monte. La selezione annidata N riguarda solo l'allocazione interna.

I piani in ordine cronologico sono [F06D](../f06d/PIANO.md), [F07](PIANO.md), [convenzioni](DETTAGLI.md), [F07B](PIANO_B.md) e [F07C](PIANO_C.md). Le ultime due prove nascono dalla lettura delle precedenti.
