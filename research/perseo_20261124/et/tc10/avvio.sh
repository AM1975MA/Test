set -eu
mkdir -p tc/results
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python tc10/previsione.py
python tc10/conti.py "$1"
python tc10/controlli.py
python tc10/supplemento.py
sha256sum -c tc10/risultati.sha256
