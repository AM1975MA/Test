#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
P="$PWD"
A="$(cd "${1:?Indicare la cartella degli 11 archivi privati}" && pwd)"
if [ -e g6priv ] || [ -e g5priv ]; then
  echo "Usare una cartella di calcolo pulita contenente solo g6/" >&2
  exit 1
fi
(cd "$A" && sha256sum --quiet -c "$P/g6/ingressi.sha256")
mkdir -p g6priv g5priv out
unzip -qo "$A/Perseo_G4_archivio.zip" 'g4/*'
bash g4/prepara.sh "$A"
unzip -qo "$A/Perseo_G5_archivio.zip" 'g5/*' 'g5priv/*_FULL_G5E.npz' 'g5priv/*_FULL_G5F.npz' 'g5priv/panieri.tar.zst' 'g5priv/percorsi.sha256'
tar --zstd -xf g5priv/panieri.tar.zst --wildcards 'g5priv/*_G5E.npz' 'g5priv/*_G5F.npz'
grep -E '_G5(E|F)\.npz$' g5priv/percorsi.sha256 | sha256sum --quiet -c -
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_decisioni.csv' -d g6priv
for p in rami stima simula livello sintesi6 previsioni coda origine confronta ripartenze collaudo grafico; do
  echo "$p"
  python3 "g6/$p.py"
done
sha256sum --quiet -c g6/tabelle.sha256
echo 'Tutte le tabelle coincidono'
