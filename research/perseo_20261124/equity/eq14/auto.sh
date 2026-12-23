set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python eq14/rank.py auto
python eq14/audit.py &
audit=$!
python eq14/conti.py F auto
python eq14/conti.py P auto
python eq14/italia.py auto
python eq14/volume.py auto
wait "$audit"
python eq14/rose.py auto
python eq14/stat.py
