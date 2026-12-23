set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p tmp18
if [ ! -f tmp18/fonti/bce.csv ];then
 for i in fonti piazze extra swiss estero; do python eq18/$i.py; done
fi
for i in verifica vuoti conti controlli; do python eq18/$i.py; done
