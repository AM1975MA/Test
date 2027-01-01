#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="$(cd "${1:?Indicare la cartella degli archivi Perseo}" && pwd)"
P="$PWD"
if [ -d g3priv ] || [ -e g9priv/TR_conto.npz ];then echo 'Usare una cartella di calcolo pulita' >&2;exit 1;fi
(cd "$A" && sha256sum --quiet -c "$P/g9/ingressi.sha256")
mkdir -p g9priv out
unzip -qo "$A/Perseo_G8_archivio.zip" 'g8/*' 'g8priv/*'
sha256sum --quiet -c g8/percorsi.sha256
sha256sum --quiet -c g8/tabelle.sha256
mkdir -p g6priv g5priv g7priv g8priv/fonti out
unzip -qo "$A/Perseo_G4_archivio.zip" 'g4/*'
bash g4/prepara.sh "$A"
for n in 5 6;do unzip -qo "$A/Perseo_G${n}_archivio.zip" "g$n/*";done
unzip -qo "$A/Perseo_F13.zip" 'f13/*' -d g7priv
unzip -qo "$A/Perseo_G7_archivio.zip" 'g7/*' 'g7priv/*_libro.npz' 'g7priv/*_piani.npz' 'g7priv/*_stress.npz'
grep -E '_(libro|piani|stress)\.npz$' g7/percorsi.sha256 | sha256sum --quiet -c -
