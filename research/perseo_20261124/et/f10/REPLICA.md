# Riprodurre F10 e F10B

## Verifica del pacchetto privato

Estrarre `Perseo_F10.zip`. Nella cartella di estrazione usare `sha256sum --quiet -c CONTENUTI.sha256`. Le impronte [privati.sha256](privati.sha256) identificano i percorsi completi di F10 e F10B e [diagnosi.sha256](diagnosi.sha256) quelli con una modifica mensile isolata.

- `f10/risultati` contiene i riepiloghi per scenario, i confronti e i calendari dei tre cataloghi. Le cartelle di verifica comprendono i riscontri numerici.
- `sim10` conserva le previsioni, i piani e le scelte sui singoli gruppi, le stime interne, i saldi e gli eseguiti. `sim10b` conserva i due rientri condizionati. Nei file nav le chiavi indicano periodo (lungo o breve), gruppo, scenario e regola, ad esempio `lungo_FULL_c1_J`. L'asse days comprende l'apertura finale di valutazione. Aprire con `numpy.load` senza pickle.
- `sim10d` documenta le ripetizioni mensili con il numero del mese a partire da zero. La storia fino alla modifica è controllata durante la simulazione. Il file grafico alla radice è in scala logaritmica.

## Ripristino e calcolo

Usare una cartella pulita con la sola directory `f10`. Definire A con il percorso assoluto degli otto archivi privati in [archivi.sha256](archivi.sha256). Servono F06 per i piani, F07 per i conti interni, F08 per le serie allineate e i segnali, F09 per i controlli, EQ17 e F29 per i prezzi, W17 e F02 per i riscontri sulle graduatorie e gli universi. Usare Bash, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 e Matplotlib 3.10.8. Lasciare le asserzioni attive. I caratteri disponibili possono cambiare la resa del grafico.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
BASE="$PWD"
(cd "$A" && sha256sum -c "$BASE/f10/archivi.sha256")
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
D=$(mktemp -d)
mkdir -p "$D"/{sim10,sim10b,sim10d,risultati,conti,checkw,conferma}
python3 -B f10/settimane.py sim3 "$D/sim10"
for m in TR USA EU
do
  python3 -B f10/conto.py orig sim3 sim8 sim9 "$D/sim10" "$m"
  python3 -B f10/conferma.py orig sim3 sim8 "$D/sim10" "$D/sim10b" "$m"
done
python3 -B f10/verifica_settimane/verifica.py sim3 "$D/sim10" "$D/checkw" TR USA EU
python3 -B f10/verifica_piani.py sim3 sim8 sim9 "$D/sim10" "$D/risultati"
python3 -B f10/verifica_conto/verifica.py orig sim8 "$D/sim10" "$D/conti" TR USA EU
python3 -B f10/verifica_conferma/verifica_b.py orig sim8 "$D/sim10b" "$D/conferma" sim3 "$D/sim10" TR USA EU
python3 -B f10/analisi.py sim3 sim9 sim9b "$D/sim10" "$D/sim10b" "$D/risultati"
python3 -B f10/attribuzione.py orig sim8 sim9 "$D/sim10" "$D/sim10d" "$D/risultati"
python3 -B f10/grafico.py "$D/risultati" sim3 sim9 "$D/sim10" "$D/Perseo_F10_log.png"
diff -qr f10/risultati "$D/risultati"
for coppia in verifica_settimane/checkw verifica_conto/conti verifica_conferma/conferma
do
  for f in f10/"${coppia%/*}"/*.csv
  do
    cmp "$f" "$D/${coppia#*/}/$(basename "$f")"
  done
done
printf 'Replica in %s\n' "$D"
```

Per ripetere solo i riepiloghi dal pacchetto, dopo aver ripristinato gli ingressi usare gli ultimi comandi di analisi e grafico sostituendo i percorsi temporanei delle simulazioni con `sim10` e `sim10b` estratti. Confrontare i CSV generati in questa modalità solo con i loro omonimi. Gli altri CSV richiedono le verifiche dei piani e le prove di attribuzione. La ripartenza a gennaio 2024 azzera cassa investita e posizioni, mantenendo le stime già apprese.
