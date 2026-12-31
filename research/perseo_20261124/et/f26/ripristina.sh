#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="${1:?Indicare la cartella degli archivi privati}"
BASE="$PWD"
(cd "$A" && sha256sum --quiet -c "$BASE/f26/archivi.sha256")
mkdir -p tmp8/data sim8 out f26/risultati
python3 - "$A" <<'PY'
import sys,zipfile
from pathlib import Path
src=Path(sys.argv[1])
files=[x.split('  ',1)[1] for x in Path('f26/ingressi.sha256').read_text().splitlines()]
sets={'F06':'orig','F07':'sim3','F13':'sim13r','F17':'sim17r','F23':'sim23','F23_TR':'simtr','W17':'tmp8/data/W17','F29_Ricerca':'tmp8/data/Perseo_F29'}
for tag,prefix in sets.items():
    with zipfile.ZipFile(src/('Perseo_'+tag+'.zip')) as z:
        for path in files:
            if path.startswith(prefix+'/'):
                key=path.removeprefix('orig/').removeprefix('tmp8/data/')
                assert '..' not in Path(path).parts and not Path(path).is_absolute()
                Path(path).parent.mkdir(exist_ok=True,parents=True)
                Path(path).write_bytes(z.read(key))
PY
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d tmp8/data
unzip -qo "$A/Perseo_F08.zip" 'f08/mercato.py'
python3 -B f08/mercato.py tmp8/data orig sim8
sha256sum --quiet -c f26/ingressi.sha256
unzip -qo "$A/Perseo_F25.zip" "sim25/TR/stallo.npz"
echo "dff9f3af2b797df28b42bbdab3ab357b131882f1c761ad9d7dd1ddc8d4b21bcf  sim25/TR/stallo.npz" | sha256sum --quiet -c -
echo OK
