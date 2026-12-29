# Replicare F09

Usare Bash con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8. I caratteri installati possono modificare la resa del grafico. I programmi leggono solo file locali. Lasciare le asserzioni attive. I comandi sono relativi alla cartella di lavoro che contiene la sottocartella `f09`.

## Solo lettura degli esiti privati

Nella cartella di estrazione di `Perseo_F09.zip` è possibile verificare l'intero pacchetto con `sha256sum --quiet -c CONTENUTI.sha256`. I manifesti `f09/privati.sha256` e `f09/diagnosi.sha256` identificano rispettivamente le uscite F09 e F09B e le ripetizioni mensili aggiuntive.

- `sim9` contiene le stime B, M e U, il registro di validazione interna, i piani da B a X, gli estratti conto, gli ordini e i controlli cronologici.
- `sim9b` contiene T e W. Gli identificativi sono globali per l'area, come in F08. Le chiavi delle serie di conto identificano periodo, gruppo, scenario e regola.
- `sim9d` contiene le ripetizioni della diagnosi della quota. La chiave indica gruppo, regola e numero del mese a partire da zero. Ogni estratto copre soltanto il mese isolato, con la prima apertura successiva inclusa per la valutazione.
- Le tabelle per il confronto e i riscontri indipendenti sono in `f09`. Le quotazioni e gli archivi di origine restano separati.

## Ripristino degli ingressi in una directory pulita

Usare una cartella con la sola sottocartella `f09` dal deposito o dalla copia privata. Impostare la variabile A sul percorso assoluto dei sette archivi della cartella ETF. Le versioni sono identificate da [archivi.sha256](archivi.sha256). Servono F06 per i piani EJ, F07 per i conti interni e le decisioni, F08 per le stime congelate e i conti di confronto, EQ17 e F29 per le serie e W17 e F02 per le verifiche di composizione e graduatoria.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
BASE="$PWD"
(cd "$A" && sha256sum -c "$BASE/f09/archivi.sha256")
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
```

## Ripetizione completa in una cartella temporanea

Le cartelle di lavoro originali sono preservate. La replica scrive i risultati nella destinazione D. Il file di riscontro F08 del primo comando di verifica va passato con il percorso indicato.

```bash
D=$(mktemp -d)
mkdir -p "$D"/{sim9,sim9b,sim9d,risultati,conti,relativo}
python3 -B f09/memorie.py tmp8/data sim8 "$D/sim9"
for m in TR USA EU
do
  python3 -B f09/conto.py orig sim3 sim8 "$D/sim9" "$m"
  python3 -B f09/relativo.py orig sim3 sim8 "$D/sim9" "$D/sim9b" "$m"
done
python3 -B f09/verifica_memorie.py f09/verifica_apprendimento.py tmp8/data orig sim8 "$D/sim9" "$D/verifica_memorie.csv"
python3 -B f09/verifica_piani.py sim3 sim8 "$D/sim9" "$D/risultati"
python3 -B f09/verifica_conto/verifica.py orig sim8 "$D/sim9" "$D/conti" TR USA EU
python3 -B f09/verifica_relativo/verifica_b.py orig sim8 "$D/sim9b" "$D/relativo" sim3 "$D/sim9" TR USA EU
python3 -B f09/analisi.py sim3 sim8 "$D/sim9" "$D/sim9b" "$D/risultati"
python3 -B f09/attribuzione.py orig sim8 "$D/sim9" "$D/sim9b" "$D/sim9d" "$D/risultati"
python3 -B f09/grafico.py "$D/risultati" sim3 "$D/sim9" "$D/sim9b" "$D/Perseo_F09.png"
diff -qr f09/risultati "$D/risultati"
diff -q f09/verifica_memorie.csv "$D/verifica_memorie.csv"
```

I risultati di riferimento dei conti si trovano nelle due directory dei verificatori. Confrontare i CSV corrispondenti. In un ambiente numerico diverso esaminare le differenze di arrotondamento insieme a segnali, date, transazioni e saldi. I dati dei singoli strumenti sono destinati alla replica privata.
