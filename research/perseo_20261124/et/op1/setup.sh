set -eu
A=$(realpath "$1")
mkdir -p tmp/data/{sim8,orig,fonte,sim13r} tmp/x3 tmp/tc/results op1/out priv
(cd "$A" && sha256sum -c -) <op1/fonti.sha256
cd tmp
unzip -qo "$A/Perseo_TC09_replica.zip"
sha256sum --quiet -c CONTENUTI.sha256
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_piani.npz' 'f13/rientri/mesi_forti.csv' -d data
unzip -qo "$A/Perseo_F06.zip" 'run/*_piani.npz' 'work/W31/privato/distanze/FULL_I.npz' -d data/orig
unzip -qo "$A/Perseo_X1_X2_archivio.zip" 'x1/mercato.py' 'x1/criteri.py' -d data/fonte
unzip -qo "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*.npz' -d data/fonte
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d data/fonte
unzip -qo "$A/Perseo_W17.zip" 'W17/privato/universo.csv' -d data/fonte
unzip -p "$A/Perseo_X8.zip" x8/motore.py > x3/motore.py
unzip -p "$A/Perseo_X8.zip" x8/out/mesi_fasi.csv > mesi_fasi.csv
python3 data/fonte/x1/mercato.py data/fonte data/orig data/sim8
