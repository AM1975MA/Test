# Replica di F12

Il file privato `Perseo_F12.zip` nella cartella ETF contiene le prove, il grafico, il codice, le stime e i conti. Dopo l'estrazione in una cartella nuova controllare il contenuto.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f12/privati.sha256
```

- `sim12` contiene le serie complete e le dieci graduatorie. Per i file di stima l'ordine è R, K, X, C, CC, A, B, V, D, W. La terza dimensione di score separa i due ruoli. Ogni riga di coppie contiene i due identificativi F29. Gli indici ends delimitano il profilo mensile. I coefficienti per ciascun blocco sono nell'ordine rango, rialzo, ribasso, rendimento penalizzato, confronti fra coppie.
- Nei conti, per esempio `lungo_FULL_c1_F`, i saldi sono valutati alle aperture. I registri contengono i movimenti simulati con giorno, strumento, quantità, prezzo, costo e indicatore di stop. Gli archivi dei pesi distinguono la scelta delle variabili da quella sullo stallo. I due voti sono utilità e crescita. Aprire gli archivi NPZ senza pickle.
- `sim12s` contiene la sensibilità sullo stallo di T, con identiche chiavi di conto. Il file `f12/risultati/contabilita.csv` aggrega anche i controlli del supplemento.

## Rigenerazione integrale

Usare la sola directory `f12` in una cartella nuova. A indica il percorso assoluto degli undici archivi privati identificati da [archivi.sha256](archivi.sha256). F29 ed EQ17 forniscono gli storici, W17 le composizioni, F02 le previsioni preesistenti, F06 i piani e i controlli di conto, F07 le curve H e I, F08 il pannello, F09 il controllo Z, F10 i confronti J e G, F11 i controlli T, Q, L e le stime da riscontrare. Non sostituire i cataloghi con versioni scaricate oggi. Usare Bash, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 e Matplotlib 3.10.8.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
BASE="$PWD"
(cd "$A" && sha256sum -c "$BASE/f12/archivi.sha256")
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
mkdir -p sim12 sim12s ris sens controprova
python3 -B f12/ranking.py tmp8/data sim8 sim11 sim12
python3 -B f12/revisione/verifica.py tmp8/data sim8 sim12 controprova
python3 -B f12/graduatoria.py sim12 ris
python3 -B f12/verifica_conto/collaudo.py
for m in TR USA EU
do
  python3 -B f12/conto.py orig sim3 sim8 sim11 sim12 "$m"
  python3 -B f12/supplemento.py orig sim3 sim8 sim11 sim12 sim12s "$m"
  python3 -B f12/verifica_conto/verifica.py orig sim8 sim11 sim12 controprova/base "$m"
  python3 -B f12/verifica_conto/controllo_stallo.py orig sim8 sim11 sim12s controprova/sens "$m"
  for k in conti piani
  do
    cmp "f12/verifica_conto/${k}_$m.csv" "controprova/base/${k}_$m.csv"
    cmp "f12/controllo_stallo/${k}_$m.csv" "controprova/sens/${k}_$m.csv"
  done
  for k in ranking parita esiti
  do
    cmp "f12/revisione/${k}_$m.csv" "controprova/${k}_$m.csv"
  done
done
python3 -B f12/analisi.py sim3 sim9 sim10 sim11 sim12 ris
python3 -B f12/analisi.py sim3 sim9 sim10 sim11 sim12 sens sim12s
python3 -B f12/diagnosi.py sim11 sim12 ris
python3 -B f12/grafico.py ris sim3 sim9 sim11 sim12 Perseo_F12_log.png
diff -qr f12/risultati ris
diff -qr f12/sensibilita sens
```

La controprova delle graduatorie usa un calcolo indipendente. La ricostruzione delle operazioni applica il verificatore per eventi del controllo principale e, nel supplemento, un adattamento delle verifiche sui piani. Il riferimento sim12 va mantenuto accanto a sim12s. La diagnosi legge i riepiloghi contabili già confrontati con cmp. Le impronte verificano i contenitori distribuiti. Per una rigenerazione su altre piattaforme confrontare dati, scelte e valori numerici tenendo conto degli arrotondamenti e delle parità di rango.
