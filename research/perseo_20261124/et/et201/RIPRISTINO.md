# Replica e uso di ET201

Estrarre Perseo_ET201.zip. Il rapporto HTML è autonomo. La consultazione per gruppo è locale e non invia dati. L’archivio privato include le serie di patrimonio, tutti gli eseguiti delle simulazioni principali e i piani congelati. I file TR sono storici e privi di istruzioni operative. Per una verifica del pacchetto estratto eseguire `sha256sum -c et201/SHA256SUMS` e `sha256sum -c et201/RAPPORTO.txt`.

1. Creare due cartelle affiancate lab e input. Copiare in lab la sola cartella et201. Disporre i sette archivi elencati in [FONTI.txt](FONTI.txt) nelle posizioni indicate. Sei ZIP Perseo in input/ETF e OLC108 in input. L'appendice D2 di ET200 non serve. [Provenienza](FONTI.md).
2. Da lab lanciare `bash et201/replica.sh`. Prima parte con `bash et201/motori.sh` e seconda con `bash et201/verifica.sh`. Vengono ricreati i piani, i conti e le 21 tabelle in [RISULTATI.txt](RISULTATI.txt). Il codice verifica la quadratura di L e P e l'accordo con il revisore su 80 confronti.
3. Per il rapporto eseguire `python et201/rapporto.py` e `sha256sum -c et201/RAPPORTO.txt`. Ambiente verificato su Linux, Bash, sha256sum, unzip, g++, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0. I file di lavoro possono avere differenti marcature temporali.

## File privati in tmp201

- L.npz e P.npz. Indice 91 × variante + j, poi modello, scenario e seduta. Varianti A, H, M in ordine da zero. Panieri 0–89, catalogo 90. Modelli UNICA, UO e X. Scenari base, costo, ritardo e congiunto. sizes segmenta fills per somme cumulative. In D2 usare pointers per i percorsi condivisi. Le finestre alternative conservano date, parametri e risultati finali in out/partenze.csv.
- ordini_storici.csv include le esecuzioni simulate dei cataloghi base, con confronto tra mediana precedente e volume successivamente osservato. Vendite negative. Per ricostruire gli stop nella stessa seduta unire i record con stop 1 con gli acquisti positivi su conto, variante, modello, data e ISIN. In L e P su A risultano otto coincidenze per UNICA e UO e sei per X. La barra giornaliera non prova la sequenza di trasmissione degli ordini.
- gruppi.json conserva per TR capogruppo e membri con il rango originale. riduzione_TR.npz conserva graduatorie, maschere e gruppi. In [riduzione.py](riduzione.py) si può riutilizzare reduce_month passando esclusivamente le chiusure precedenti alla decisione, l’ordine dei candidati e le maschere disponibili. Restano necessari i controlli sui dati a monte.
- appaiati.csv contiene la singola decisione economica su ciascun paniere. Rendimenti e cali nei CSV sono frazioni. I delta indicano sempre candidato meno riferimento. Per i risultati del controllo del segnale distinguere le esclusioni casuali dai 90 panieri della prova economica.
