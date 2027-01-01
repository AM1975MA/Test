#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p out private
mode=${1:-replay}
if [[ "$mode" == full ]]; then
    A=$(realpath "${2:?Cartella con gli otto archivi}")
    (cd "$A" && sha256sum -c - ) < origini.sha256
    unzip -qo "$A/Perseo_TC10_replica.zip" -d tc
    unzip -qo "$A/Perseo_Kronos.zip" -d kr
    bash setup.sh "$A"
    python3 prepara.py
elif [[ "$mode" == replay ]]; then
    sha256sum --quiet -c percorsi.sha256
else exit 2
fi
python3 stima.py
if [[ "$mode" == full ]]; then python3 simula.py; fi
python3 risultati.py
python3 estensione.py "$([[ $mode == full ]] && echo input || echo replay)"
if [[ "$mode" == full ]]; then python3 simula.py _e; fi
python3 risultati.py _e
if [[ "$mode" == full ]]; then python3 rotazioni.py; fi
python3 componenti.py "$([[ $mode == full ]] && echo input || echo replay)"
if [[ "$mode" == full ]]; then python3 simula.py _a; fi
python3 risultati.py _a
python3 robustezza.py
python3 controllo_tc.py
python3 rientro.py
awk -F, 'NR==1||($2=="Z"&&$3=="c1")' out/conti.csv >out/conti_Z_c1.csv
awk -F, 'NR==1||($2=="Z"&&$3=="c1")' out/conti_e.csv >out/estensione_Z_c1.csv
awk -F, 'NR==1||($2=="Z"&&$3=="c1")' out/conti_a.csv >out/componenti_Z_c1.csv
awk -F, 'NR==1||$4=="VetoF"||$4=="VetoF5"' out/conti_e.csv >out/tenuta.csv
sha256sum -c tabelle.sha256
if test -f rapporto.py; then python3 rapporto.py; fi
