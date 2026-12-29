# Replica di F17

L'archivio privato `Perseo_F17.zip` nella cartella ETF comprende la cartella f17 con sorgenti e aggregati, sim17 con i risultati riservati, sim17r con il supplemento e il grafico logaritmico. Verificare in una directory vuota dopo l'estrazione.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f17/privati.sha256
sha256sum --quiet -c f17/tranche/privati.sha256
```

- Una chiave come lungo_FULL_c1_P specifica periodo, composizione, scenario e regola. Gli scenari sono in criteri.py. Ogni gruppo ha la sua sequenza di osservazioni. La riga FULL è il catalogo. Non mescolare i saldi di gruppi o periodi diversi.
- Nei piani ids e w identificano le posizioni attive e i pesi di Z, q le quote attiva e indice, f il codice giornaliero di esecuzione. La rosa è Z M S A B D V X Y R nella prova principale e Z R a b i j g u nel supplemento. I tre selettori sono memorizzati come N C P in entrambe le cartelle. Nel testo le minuscole n c p identificano quelli del solo supplemento. Per il controllo delle ripartenze si riapre il conto sul primo piano del 2024 conservando la storia di stima.
- Nei file fit ogni proposta ha giorno di piano h e giorno di esecuzione k, con k uguale a h+1 sul riferimento di apprendimento. X descrive la proposta, c il costo stimato diviso per il controvalore mosso, y il beneficio lordo e l'indicatore di beneficio sopra costo. Nella serie principale legs conserva indice di proposta, strumento, variazione desiderata di quote, prezzo della vigilia e quantità precedente. Nel supplemento le colonne sono h, k, strumento, controvalore, quote proposte e quantità precedente. I rendimenti storici delle caratteristiche terminano a h−1. I preventivi usano prezzi e mediane di volume disponibili prima dell'asta k. Gli esiti futuri servono solo dopo la maturazione o per la valutazione ex post.
- Coeff e sel sono i coefficienti e le scelte mensili sui due obiettivi. Un valore di −1 indica media dei modelli o attesa. Il file pesi conserva selezioni esterne, pesi temporali, punteggi, risparmio medio, ammissibilità, veti e costi c1. Nei diari ogni riga è un mese. I conti esterni seguono la decisione a partire dal giorno eseguibile nel rispettivo scenario, mantenendo cassa e posizioni proprie.
- Nei file azioni della prova principale figurano h, k, strategia interna, quantità scelta (0, 1, 2 per mantenimento, metà o intero), rendimento previsto, probabilità, costo unitario, controvalore, patrimonio e termine del rinvio. Nel supplemento figurano h, k, strategia, rinvio, stima, margine, controvalore, patrimonio, quantità detenuta e strumento. Non sono istruzioni per un broker.

## Ricostruzione dalla catena privata

Copiare solo f17 in una nuova directory. A indica la directory degli archivi privati in [archivi.sha256](archivi.sha256). Ripristinare gli stessi input di F16. F16 è la diagnosi di partenza e la sua impronta è inclusa nella catena. F15 fornisce il confronto storico h. Gli archivi intermedi sono ripristinati anche per i controlli delle impronte. I formati NPZ non richiedono pickle. Usare le versioni della [replica F15](../f15/REPLICA.md) con le asserzioni attive. I test possono riscrivere gli aggregati nella nuova copia.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
BASE="$PWD"
(cd "$A" && sha256sum -c "$BASE/f17/archivi.sha256")
mkdir -p tmp8/data sim8
unzip -q "$A/Perseo_F06.zip" -d orig
unzip -q "$A/Perseo_F07.zip" 'sim3/*'
unzip -q "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*' -d tmp8/data
unzip -q "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d tmp8/data
unzip -q "$A/Perseo_W17.zip" 'W17/privato/universo.csv' 'W17/privato/*/*ridge.npz' -d tmp8/data
unzip -q "$A/Perseo_F02.zip" 'F02/privato/pred*' 'F02/privati.sha256' -d tmp8/data
unzip -q "$A/Perseo_F08.zip" 'f08/mercato.py' 'f08/mercati.sha256' 'f08/privati.sha256' 'sim8/*' 'sim8c/*'
sha256sum --quiet -c f08/privati.sha256
python3 -B f08/mercato.py tmp8/data orig sim8
sha256sum --quiet -c f08/mercati.sha256
unzip -q "$A/Perseo_F09.zip" 'f09/privati.sha256' 'sim9/*' 'sim9b/*'
sha256sum --quiet -c f09/privati.sha256
unzip -q "$A/Perseo_F10.zip" 'f10/privati.sha256' 'sim10/*' 'sim10b/*'
sha256sum --quiet -c f10/privati.sha256
unzip -q "$A/Perseo_F11.zip" 'f11/privati.sha256' 'sim11*/*'
unzip -q "$A/Perseo_F11_stime.zip" 'sim11/*'
sha256sum --quiet -c f11/privati.sha256
unzip -q "$A/Perseo_F12.zip" 'f12/privati.sha256' 'sim12*/*'
sha256sum --quiet -c f12/privati.sha256
unzip -q "$A/Perseo_F13.zip" 'f13/privati.sha256' 'sim13*/*'
sha256sum --quiet -c f13/privati.sha256
unzip -q "$A/Perseo_F14.zip" 'f14/privati.sha256' 'sim14*/*'
sha256sum --quiet -c f14/privati.sha256
unzip -q "$A/Perseo_F15.zip" 'f15/privati.sha256' 'sim15*/*'
sha256sum --quiet -c f15/privati.sha256
mkdir -p sim17 sim17r f17/{risultati,audit,revisione,tranche/risultati,tranche/audit}
for m in TR USA EU
do
  python3 -B f17/conto.py orig sim3 sim8 sim13r sim17 "$m"
done
python3 -B f17/revisione/verifica.py sim3 sim8 sim13r sim17 f17/revisione
python3 -B f17/verifica_conto/collaudo.py
python3 -B f17/verifica_conto/verifica.py orig sim8 sim13r sim17 f17/audit TR USA EU
python3 -B f17/analisi.py sim3 sim11 sim12 sim13r sim14 sim14b sim17 f17/risultati sim15b
python3 -B f17/diagnosi.py sim13r sim17 f17/risultati
python3 -B f17/costi.py sim8 sim13r sim15b sim17 f17/risultati
python3 -B f17/sintesi.py f17/risultati
for m in TR USA EU
do
  python3 -B f17/tranche/conto.py orig sim3 sim8 sim13r sim17r "$m"
done
python3 -B f17/tranche/verifica_stime.py sim3 sim8 sim13r sim17r f17/tranche/audit
python3 -B f17/tranche/verifica_conto.py orig sim8 sim13r sim17r f17/tranche/audit TR USA EU
python3 -B f17/tranche/analisi.py sim3 sim11 sim12 sim13r sim14 sim14b sim17r f17/tranche/risultati sim15b
python3 -B f17/tranche/costi.py sim8 sim13r sim15b sim17r f17/tranche/risultati
python3 -B f17/tranche/sintesi.py f17/tranche/risultati
python3 -B f17/riscontro.py sim17 sim17r f17
python3 -B f17/grafico.py f17 sim3 sim13r sim17 sim17r Perseo_F17_log.png
```

Confrontare prima gli array e gli ordini e poi i risultati aggregati. Le impronte identificano i file consegnati, non la compressione di una nuova esecuzione. Le verifiche indipendenti della prova principale sono descritte in [conto](verifica_conto/README.md) e [cronologia](revisione/README.md). Per le tranche si usano adattamenti di questi verificatori.
