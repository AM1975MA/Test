# Replica di F18

L’archivio privato Perseo_F18.zip contiene f18 con codice e aggregati, sim18 con stime interne, decisioni, piani, esiti, saldi ed eseguiti principali, sim18c con il supplemento e il grafico Perseo_F18_log.png. Estrarre in una cartella vuota. Prima della replica controllare il contenuto.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f18/privati.sha256
sha256sum --quiet -c f18/comparabili/privati.sha256
```

Per ricalcolare usare **un’altra cartella con la sola f18**. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3 e Matplotlib 3.10.8. I due blocchi usano le stesse dipendenze. Porre A uguale al percorso assoluto della cartella degli archivi privati ETF. [Archivio di provenienza](archivi.sha256) include l’intera catena F17 e [ingressi diretti](ingressi.sha256) identifica le copie effettivamente lette. Gli archivi intermedi non letti direttamente non sono richiesti.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
BASE="$PWD"
(cd "$A" && grep -E 'Perseo_(F06|F07|F08|F13|F14|F17|W17|EQ17_dati|F29_Ricerca)\.zip$' "$BASE/f18/archivi.sha256" | sha256sum -c -)
mkdir -p tmp8/data sim8 sim18 f18/{risultati,revisione,audit}
unzip -q "$A/Perseo_F06.zip" -d orig
unzip -q "$A/Perseo_F07.zip" 'sim3/*'
unzip -q "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*' -d tmp8/data
unzip -q "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d tmp8/data
unzip -q "$A/Perseo_W17.zip" 'W17/privato/universo.csv' -d tmp8/data
unzip -q "$A/Perseo_F08.zip" 'f08/mercato.py'
python3 -B f08/mercato.py tmp8/data orig sim8
unzip -q "$A/Perseo_F13.zip" 'sim13r/*'
unzip -q "$A/Perseo_F14.zip" 'sim14/*_filtro.npz'
unzip -q "$A/Perseo_F17.zip" 'sim17r/*'
sha256sum --quiet -c f18/ingressi.sha256
python3 -B f18/apprendi.py
python3 -B f18/controllo_ridge.py
for m in TR USA EU; do
  python3 -B f18/conto.py orig sim3 sim8 sim13r sim18 "$m"
done
python3 -B f18/audit/collaudo.py
python3 -B f18/audit/verifica.py orig sim8 sim13r sim17r sim18 f18/audit TR USA EU
python3 -B f18/revisione/verifica.py orig sim8 sim13r sim18 f18/revisione
python3 -B f18/analisi.py
python3 -B f18/diagnosi.py
python3 -B f18/attribuzione.py
python3 -B f18/riesame.py
bash f18/comparabili/esegui.sh
python3 -B f18/riepilogo.py
python3 -B f18/grafico.py Perseo_F18_log.png
```

## Leggere i file

- Nel blocco principale L, B, M, S, E e P corrispondono al [piano](PIANO.md). In sim18c e comparabili i campi B, M, S e P rappresentano b, m, s e p del [supplemento](COMPARABILI.md). Le minuscole sono già applicate nei riepiloghi insieme_quadro, insieme_annuali, insieme_panieri, insieme_dipendenza, insieme_mensili_c1 e panieri90. L ed E sono repliche di controllo. In insieme_fattori il campo blocco distingue le due serie.
- Le chiavi dei conti seguono il formato lungo_FULL_c1_P. Breve indica il riavvio a gennaio 2024 a capitale iniziale ripristinato. FULL designa il catalogo. I 30 altri gruppi per area sono 15 coppie di metà. In ogni composizione il modello riparte dai suoi dati. Identificativi, ordini e serie riservate sono solo negli archivi privati.
- Nei fit, ends delimita i candidati ordinati per identificativo per ciascun mese, scores e beta hanno la memoria lunga prima di quella breve. I valori y, ic e qualita contengono anche i consuntivi. Il selettore li usa con ritardo. I mesi senza stima hanno top uguale a −1. Nei piani ids e w si riferiscono ai due ETF e q alle quote attiva e passiva. I CSV azioni riportano i giorni di piano cambiati, distinti dagli eseguiti.
- I confronti delle finestre ord22 e ord47 dipendono dal calendario dei forti di H c1. I campi n22 e n44 ne indicano le numerosità locali. Il campo tutti23 usa l’intero intervallo da gennaio 2022 a novembre 2023. Nei dati dei panieri, salvi richiede sia il numero che il fattore composto dei rialzi, obiettivi richiede anche il miglioramento ordinario e tutti comprende i dieci criteri. Il campo costi dei panieri richiede una riduzione dei costi normalizzati su entrambe le finestre.
- Nel riepilogo delle regressioni la verifica diretta risolve il problema Ridge con righe impilate e minimi quadrati penalizzati. Confrontare gli array se cambiano formato o compressione. Per le verifiche di saldo e selezione vedere [conti](audit/README.md) e [cronologia](revisione/README.md). Il controllo delle otto sedute successive legge soltanto le aperture del vecchio archivio F29. Non riproduce le decisioni del mese di novembre.
