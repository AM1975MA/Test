# Replica di F15

L'archivio privato `Perseo_F15.zip` nella cartella ETF contiene le simulazioni, le analisi, il grafico logaritmico e il codice. Dopo l'estrazione in una cartella nuova controllare gli elementi consegnati.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f15/privati.sha256
```

- sim15 contiene le stime e i conti principali, sim15b il supplemento. La chiave `lungo_FULL_c1_P` indica durata, gruppo, scenario e regola, qui il selettore principale. Maiuscole e minuscole identificano regole diverse. La mappa dei gruppi è G in criteri.py. Aprire gli archivi NPZ senza pickle.
- Nel file fit di ogni composizione h è l'indice dell'apertura di decisione. s riporta le soglie di ribasso, x le variabili standardizzate. I cinque valori per ciascuno di Z, I e H sono i rendimenti normalizzati a 5, 21, 63 sedute, il logaritmo della volatilità rispetto all'1% e il tempo in stallo diviso per 63. Seguono le tre quote di partecipazione centrate e riscalate. In p le quattro memorie della prova principale sono analogie, analogie recenti, analogie con partecipazione, analogie recenti con partecipazione. Nel supplemento sono media uniforme, recente, locale e locale recente sugli avvii deboli. pred contiene le nove previsioni nell'ordine OBI di segnali.py. rid restringe la ricerca principale ai primi due modelli. Una scelta −1 indica media iniziale o mancanza di previsioni, da distinguere tramite pred. I diari contengono esiti ex post esclusi dal calcolo dei piani.
- I piani comprendono id degli strumenti, pesi e quote. I movimenti simulati, i voti e i saldi sono separati per scenario. Le scelte mensili usano solo c1. I settimanali del supplemento includono i soli avvii già in regime debole con storia generale sufficiente. Il file decisioni conta le sedute interessate. W, X, f, g e h richiedono anche la presenza della componente indice.

## Da zero con gli archivi storici

Usare una copia della sola cartella f15 in una directory nuova. A indica la cartella degli archivi privati in [archivi.sha256](archivi.sha256). Oltre alla [catena F14](../f14/REPLICA.md), F14 fornisce i controlli B e U. F13 fornisce J, K e Z. Il calcolo utilizza W17 per gli universi, F06 per i piani e le distanze, F07 per i conti H e I, F08 per le barre, F11 e F12 per i controlli. Alcuni archivi intermedi sono ripristinati soltanto per verificare le impronte delle dipendenze. Non sostituire le serie congelate con scaricamenti aggiornati. Ambiente di calcolo Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8. Le verifiche numeriche richiedono le asserzioni attive.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
BASE="$PWD"
(cd "$A" && sha256sum -c "$BASE/f15/archivi.sha256")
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
mkdir -p sim15 sim15b ris/{risultati,condizionato,sintesi,audit,verifica_conto/condizionato,revisione,revisione_condizionata}
python3 -B f15/segnali.py tmp8/data sim8 sim3 sim13r sim15
python3 -B f15/condizionale.py sim3 sim13r sim15 sim15b
python3 -B f15/revisione/verifica.py tmp8/data sim8 sim3 sim13r sim15 ris/revisione
python3 -B f15/revisione_condizionata/verifica.py sim3 sim13r sim15 sim15b ris/revisione_condizionata
for m in TR USA EU
do
  python3 -B f15/conto.py orig sim3 sim8 sim13r sim15 "$m"
  python3 -B f15/conto_cond.py orig sim3 sim8 sim13r sim15b "$m"
done
python3 -B f15/verifica_conto/collaudo.py > ris/verifica_conto/collaudo.txt
python3 -B f15/verifica_conto/verifica.py orig sim8 sim13r sim15 ris/verifica_conto TR USA EU
python3 -B f15/verifica_conto/quote.py orig sim8 sim13r sim15b ris/verifica_conto/condizionato TR USA EU
python3 -B f15/analisi.py sim3 sim11 sim12 sim13r sim14 sim14b sim15 ris/risultati
python3 -B f15/analisi.py sim3 sim11 sim12 sim13r sim14 sim14b sim15b ris/condizionato sim15
python3 -B f15/diagnosi.py sim3 sim15 sim15b ris/sintesi
python3 -B f15/sintesi.py ris/risultati ris/condizionato ris/sintesi
python3 -B f15/episodi.py sim13r sim15 sim15b sim3 ris/sintesi ris/audit
python3 -B f15/attribuzione.py sim8 sim13r sim15 sim15b ris/sintesi ris/audit
python3 -B f15/grafico.py ris/sintesi ris/audit sim3 sim13r sim15 sim15b ris/Perseo_F15_log.png
for d in risultati condizionato sintesi audit
do
  diff -qr "f15/$d" "ris/$d"
done
find ris/revisione ris/revisione_condizionata ris/verifica_conto -type f | while read -r f
do
  cmp "$f" "f15/${f#ris/}"
done
```

La sequenza richiede Bash. Il riscontro supplementare quote.py usa verifica.py dalla stessa cartella. Per confronti tra ambienti verificare scelte, sequenze di movimenti e valori numerici. Piattaforme diverse possono cambiare gli ultimi decimali, i caratteri del grafico e i byte dei contenitori compressi. Tutte le impronte in privati.sha256 riguardano il materiale distribuito.
