set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
# Eseguire nella radice di replica EQ16. Usare una cartella tmp17 nuova.
mkdir -p tmp17
python eq17/inventario.py
python eq17/base.py
# Con le cache private già estratte saltare il recupero da rete.
if [ ! -f tmp17/ft/G2X_full.csv.gz ]; then
 python eq17/fonti.py
 python eq17/yahoo.py
 python eq17/bonifica.py
 python eq17/completa.py
 python eq17/conferma.py
 python eq17/valuta.py
fi
for k in bonifica incroci scambi origini riuso verifica; do python eq17/$k.py; done
for k in B Q F G; do python eq17/stima.py "$k"; done
for k in controllo conti eseguiti liquidita opportunita stabilita verdetto rapporto;do python eq17/$k.py; done
