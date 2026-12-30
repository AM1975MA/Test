# Replica di Perseo F19

30 dicembre 2026. Si usano Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, Matplotlib 3.10.8, unzip e sha256sum su Linux. Avviare da una cartella vuota con spazio libero sufficiente. I nove archivi di origine sono privati nella cartella ETF. I nomi e le impronte sono in [archivi.sha256](archivi.sha256). Non pubblicare gli ingressi o le tracce dei conti.

## Ispezione della consegna

Estrarre Perseo_F19.zip e controllare nella cartella di estrazione.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f19/privati.sha256
```

Perseo_F19.html è autonomo. Aprirlo in un browser con JavaScript per esplorare i 96 confronti. Perseo_F19_log.png riporta il caso TR c1. I CSV sono in f19/risultati. I percorsi sim19 includono la traccia riservata dei conti, omessa dalla copia su Test. La valutazione annuale si ferma a ottobre nel 2026. Le curve del file HTML sono mensili, la prima del PNG è giornaliera.

## Ricalcolo completo

Copiare solo la cartella f19 in una seconda cartella vuota. Posizionarsi nella seconda cartella e assegnare ad A il percorso degli archivi privati. Il ripristino estrae F06, H da F07, il generatore F08, gli universi W17, le barre F29 ed EQ17, il piano Z di F13 e il riferimento g di F17. Controlla gli ingressi già usati da F18, esclusi i filtri F14 che qui non servono.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A=/percorso/assoluto/ETF
bash f19/ripristina.sh "$A"
mkdir -p out
for m in TR USA EU
do
  python3 -B f19/conto.py orig sim3 sim8 sim13r sim19 "$m"
done
python3 -B f19/audit/collaudo.py
python3 -B f19/audit/verifica.py orig sim8 sim13r sim17r sim19 f19/audit TR USA EU
python3 -B f19/revisione/replica.py
python3 -B f19/revisione/ereditato.py
python3 -B f19/diagnosi.py
python3 -B f19/tempi.py
python3 -B f19/sensibilita.py
python3 -B f19/attribuzione.py
python3 -B f19/analisi.py
python3 -B f19/grafico.py
python3 -B f19/esplora.py
sha256sum --quiet -c f19/privati.sha256
```

Tenere attive le asserzioni. Le impronte verificano i byte depositati. Se cambiano librerie o piattaforma, confrontare anche valori e scelte con gli script indipendenti in [audit](audit/README.md) e [revisione](revisione/README.md).

## Tracce e unità di misura

- Per ogni area, chiavi lungo_GRUPPO_SCENARIO_REGOLA e breve_FULL_SCENARIO_REGOLA. Il periodo breve riparte da 10.000 nel gennaio 2024 conservando la storia di stima. I 30 panieri per area sono 15 coppie A e B. Ogni mese si chiude all’apertura successiva prima degli scambi. Il numero di eseguiti comprende i parziali.
- I file privati *_fit.npz descrivono gli eventi interni di Z. Le nove colonne di z sono indice della data del piano, indice dell’asta, uscita principale, entrata principale, capitale di vigilia senza dividendi accantonati, due controvalori assoluti, cassa e variazione dalla prima apertura di posizione. Le unità di z sono indici, euro o dollari e frazioni. Ciascun *_azioni.npz aggiunge il rinvio richiesto in sedute. *_attese.npz riporta gli indici delle attese effettive.
- x contiene intercetta, pesi delle due gambe, peso della cassa, guadagno del detenuto, due valori di liquidità e quattro blocchi da quattro variabili. Ogni blocco comprende due rendimenti, il differenziale e l’indice. Rendimenti non osservabili posti a zero. Il codice usa l’apertura precedente al piano e limiti su variabili normalizzate. I nomi delle famiglie di indice e il settore ricavato dal nome sono statici.
- y contiene differenziale lordo a 3 sedute, differenze di patrimonio a 10 sedute per i rinvii 1, 3 e 5 e gli stessi bersagli con penalità asimmetrica. fees misura il risparmio diretto di spesa come frazione del patrimonio precedente. dur misura le sedute effettive nei rami isolati. pred raccoglie stime globali, con ETF e con famiglia. base è la media storica. count registra numero di eventi maturi, previsioni interne concluse e ultimo indice di esito disponibile. La finestra interna di selezione si limita a 48 previsioni.
- Nei CSV, ord22 e ord47 designano gli ordinari locali nei 23 e 47 mesi iniziali delle rispettive finestre. Le numerosità effettive n22 e n44 dipendono da mercato e paniere. forti è il rendimento composto percentuale sulle date forti di H. rapporto_Z vale 100 volte il fattore del candidato diviso per quello di Z. Nel controllo su panieri, salvi richiede rendimento sui forti e numero di soglie entrambi preservati. La colonna tutti richiede i dieci criteri.
- Le differenze di rendimento e l’attribuzione sono in punti percentuali. L’attribuzione sostituisce in ordine cronologico i fattori mensili del riferimento con quelli del candidato. Somma esattamente movimento e dividendi delle quote, scarto del prezzo eseguito dall’apertura e commissioni. La ripartizione dipende dall’ordine di sostituzione. Le righe di errori, durate e deviazioni riportano risultati per evento in punti base quando riferiti a rendimenti. Le colonne di frequenza riportano conteggi o medie, mai un rendimento di conto.
- I prefissi dei conti e delle stime sono verificati ai mesi 36, 48 e 72. Le bande usano seme 31122026, 10.000 estrazioni, 3, 6 e 12 mesi per blocco, stesse date in ogni confronto. Sono simultanee entro finestra, scenario e lunghezza del blocco. Le serie costanti hanno intervalli vuoti. Non correggono la scelta storica delle ipotesi tra versioni.
