#!/bin/bash
set -euo pipefail
A=$(realpath "${1:?Cartella degli undici archivi originali}")
(cd "$A" && sha256sum --quiet -c - ) < origini.sha256
mkdir -p out private/distanze
unzip -qo "$A/Perseo_TC10_replica.zip" -d tc
unzip -qo "$A/Perseo_Kronos.zip" 'inputs.py' -d kr
bash setup.sh "$A"
unzip -qo "$A/Perseo_G9_archivio.zip" 'g9priv/conti_tutti.csv' 'g9priv/*_conto.npz'
unzip -qo -j "$A/Perseo_F06.zip" 'work/W31/privato/distanze/*_I.npz' -d private/distanze
unzip -p "$A/Perseo_W17.zip" W17/privato/universo.csv > private/universo.csv
unzip -p "$A/Perseo_F13.zip" f13/rientri/mesi_forti.csv > private/mesi_forti.csv
unzip -p "$A/Perseo_KR30.zip" private/azioni_a.csv > private/KR27.csv
python3 - <<'PY'
from pathlib import Path
src=Path('tc/tc09/conto.py').read_text()
Path('private/audit.py').write_text('import numpy as np\n'+src[src.index('def audit('):src.index('def replicas(')])
PY
