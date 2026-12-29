# Replica di F13

Il pacchetto privato `Perseo_F13.zip` nella cartella ETF comprende la cartella f13 con piano, analisi, controlli, codice e risultati, il grafico logaritmico e gli archivi dei conti. Dopo l'estrazione in una cartella nuova controllare i contenuti.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f13/privati.sha256
```

- `sim13` contiene le previsioni con i prefissi m e w. Ogni file fit riporta date h, stati x, numerosità n, ultima osservazione maturata, stime p, scelta di memoria, numerosità di validazione, errore medio quadratico, previsione pred e controllo base. L'ordine delle memorie è uniforme, temporale, locale e combinata. I cinque obiettivi mensili sono probabilità di mese ordinario, differenziale I meno T, differenziale sui mesi ordinari, I e T condizionati ai mesi ordinari. L'obiettivo settimanale è la conferma di H contro I a due scadenze. Le classificazioni realizzate presenti nei CSV previsioni servono al riscontro successivo. Il simulatore legge solo gli archivi fit.
- `sim13s` contiene il confronto di soglie, `sim13r` il rientro confermato. Tenerli accanto a sim13 e sim12. I file piani contengono nomi, pesi nominali e quote di parte attiva e indice. Le chiavi dei conti, per esempio `lungo_FULL_c1_P`, distinguono durata, gruppo, scenario e regola. Gli ordini registrano i movimenti simulati. Aprire gli archivi NPZ senza pickle.

## Da zero con gli archivi storici

Usare una copia della sola cartella f13 in una directory nuova. A indica la cartella degli archivi privati in [archivi.sha256](archivi.sha256). Oltre alla [catena F12](../f12/REPLICA.md), F12 fornisce i conti di confronto e le quote di partenza di X, Y, Z. F11 fornisce T e Q, F07 le serie H e I. F08 contiene i pannelli che estendono quelli di F06. Non scaricare nuove versioni delle serie al posto di quelle congelate. Ambiente di calcolo Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8. Le verifiche numeriche richiedono le asserzioni attive.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
BASE="$PWD"
(cd "$A" && sha256sum -c "$BASE/f13/archivi.sha256")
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
mkdir -p sim13 sim13s sim13r ris/risultati ris/sensibilita ris/rientri prove
python3 -B f13/segnali.py sim3 sim11 sim13
python3 -B f13/revisione/verifica.py sim3 sim11 sim13 prove
python3 -B f13/verifica_conto/collaudo.py
for m in TR USA EU
do
  python3 -B f13/conto.py orig sim3 sim8 sim11 sim13 "$m"
  python3 -B f13/supplemento.py orig sim3 sim8 sim11 sim13 sim13s "$m"
  python3 -B f13/rientro.py orig sim3 sim8 sim11 sim12 sim13 sim13r "$m"
  python3 -B f13/verifica_conto/verifica.py orig sim8 sim11 sim13 prove/verifica_conto "$m"
  python3 -B f13/verifica_conto/strict.py orig sim8 sim11 sim13s prove/controllo_stallo "$m"
  python3 -B f13/verifica_conto/rientri.py orig sim8 sim11 sim13r prove/controllo_rientri "$m"
  for dir in verifica_conto controllo_stallo controllo_rientri
  do
    for k in conti piani
    do
      cmp "f13/$dir/${k}_$m.csv" "prove/$dir/${k}_$m.csv"
    done
  done
  cmp "f13/revisione/cronologia_$m.csv" "prove/cronologia_$m.csv"
done
python3 -B f13/analisi.py sim3 sim11 sim12 sim13 ris/risultati
python3 -B f13/analisi.py sim3 sim11 sim12 sim13 ris/sensibilita sim13s
python3 -B f13/analisi.py sim3 sim11 sim12 sim13 ris/rientri sim13r
python3 -B f13/diagnosi.py sim11 sim13 sim13s sim13r ris/risultati
python3 -B f13/attribuzione.py sim11 ris/risultati
python3 -B f13/grafico.py ris/risultati ris/rientri sim3 sim12 sim13 sim13r Perseo_F13_log.png
for d in risultati sensibilita rientri
do
  diff -qr "f13/$d" "ris/$d"
done
```

La diagnosi legge anche i riepiloghi contabili di f13 riscontrati con cmp. Le impronte verificano i file distribuiti. Le differenze di piattaforma possono influenzare i byte dei contenitori e gli ultimi decimali. Per un confronto tra ambienti verificare scelte, sequenze di movimenti e valori numerici. Le tabelle di incertezza riguardano famiglie separate e usano mesi sincronizzati. Le serie delle metà aggregano prima le differenze di ciascun mese sulle metà eleggibili. Le medie dei mesi ordinari non sono annualizzate.
