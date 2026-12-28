#!/bin/bash
# Dalla radice pulita contenente W22 e senza cartelle di lavoro precedenti.
# $1 = cartella dei quattordici input W21, $2 = cartella dello ZIP W21
set -euo pipefail
A=$(realpath "$1")
B=$(realpath "$2")
for folder in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 rebuild conto_TR W22/privato; do
 if [[ -e "$folder" ]]; then echo "Usare una radice pulita senza $folder"; exit 1;fi
done
(cd "$B" && sha256sum --quiet -c "$OLDPWD/W22/w21.sha256")
unzip -qo "$B/Perseo_W21.zip" 'W21/*'
bash W21/prepara.sh "$A"
bash W22/calcola.sh
sha256sum --quiet -c W22/esiti.sha256
sha256sum --quiet -c W22/privati.sha256
echo 'W22 replica OK'
