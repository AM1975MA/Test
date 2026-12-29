# Replica di F08 e F08B

Usare Bash in una cartella vuota con la sottocartella `f08` del deposito Test, oppure nella cartella estratta da `Perseo_F08.zip`. Ambiente usato per la ricerca su Linux con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 e Matplotlib 3.10.8. Lasciare attive le asserzioni e usare un solo thread BLAS. Il grafico usa i caratteri presenti sul sistema.

## Controllo dell'archivio privato

Lo ZIP dei risultati contiene anche `sim8` per F08 e `sim8c` per la versione corretta di F08B. I file includono punteggi, coefficienti, pesi temporali, piani, saldi e ordini simulati. I file provvisori con il suffisso `_primi.csv` sono estratti già compresi nelle tabelle finali. Le barre di mercato si rigenerano dagli originali privati. Senza questi originali si possono leggere e controllare i risultati salvati e ridisegnare il grafico.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f08/privati.sha256
python3 -B f08/grafico.py f08/risultati /tmp/F08_controllo.png
```

## Ripristino degli ingressi

Impostare A sul percorso assoluto dei sei archivi originari nella cartella privata ETF. Le versioni esatte sono identificate in [archivi.sha256](archivi.sha256). F06 fornisce i piani e la verifica di EJ, F07 i percorsi di controllo, EQ17 le barre nominali TR, F29 le serie corrette, W17 le composizioni e i controlli storici, F02 i punteggi di riscontro. Il simulatore e i verificatori leggono soltanto i file locali.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
BASE="$PWD"
(cd "$A" && sha256sum -c "$BASE/f08/archivi.sha256")
mkdir -p tmp8/data sim8
unzip -q "$A/Perseo_F06.zip" -d orig
unzip -q "$A/Perseo_F07.zip" 'sim3/*'
unzip -q "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*' -d tmp8/data
unzip -q "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d tmp8/data
unzip -q "$A/Perseo_W17.zip" 'W17/privato/universo.csv' 'W17/privato/*/*ridge.npz' -d tmp8/data
unzip -q "$A/Perseo_F02.zip" 'F02/privato/pred*' 'F02/privati.sha256' -d tmp8/data
python3 -B f08/mercato.py tmp8/data orig sim8
sha256sum --quiet -c f08/mercati.sha256
```

## Nuovo calcolo

La cartella di destinazione D è separata dai risultati originali. Se cambia la libreria numerica, indagare anche differenze piccole prima di concludere che le scelte coincidono. Le impronte verificano i file originali. Un diverso ambiente può modificare i byte di un archivio compresso.

```bash
D=$(mktemp -d)
mkdir -p "$D"/{sim8,sim8c,risultati,ver,verb}
cp sim8/*_mercato.npz "$D/sim8/"
python3 -B f08/apprendi.py tmp8/data "$D/sim8" TR USA EU
for m in TR USA EU
do
  python3 -B f08/conto.py orig "$D/sim8" "$m"
  python3 -B f08/valore.py orig "$D/sim8c" "$m" tmp8/data sim3
done
python3 -B f08/analisi.py "$D/sim8" "$D/sim8c" sim3 "$D/risultati"
python3 -B f08/episodi.py tmp8/data "$D/sim8" "$D/risultati"
python3 -B f08/spiega.py tmp8/data "$D/sim8" "$D/risultati"
python3 -B f08/grafico.py "$D/risultati" "$D/Perseo_F08.png"
diff -qr f08/risultati "$D/risultati"
```

## Verifiche separate

Per controllare direttamente lo ZIP appena ripristinato, dopo il ripristino degli ingressi si può impostare D su una directory temporanea e usare `sim8` e `sim8c` della cartella estratta al posto delle due sottocartelle di D. I confronti indipendenti coprono graduatoria, conti primari e filtro supplementare. I resoconti di riferimento sono nelle tre cartelle dei verificatori.

```bash
python3 -B f08/verifica_ranking/verifica_apprendimento.py tmp8/data orig "$D/sim8" "$D/replica.csv"
python3 -B f08/verifica_conto/verifica.py orig "$D/sim8" "$D/ver" TR USA EU
python3 -B f08/verifica_valore/verifica_b.py orig "$D/sim8c" "$D/verb" sim3 TR USA EU
```

Per F08B usare solo il calcolo corretto. Per il confronto K, sommare i segni con i pesi esatti prima della divisione per la somma dei pesi. Il criterio è strettamente positivo.
