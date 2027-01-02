#!/bin/bash
set -euo pipefail
A="$(cd "${1:?Indicare la directory degli archivi Perseo}" && pwd)"
P="$PWD"
(cd "$A" && sha256sum --quiet -c "$P/pr3/fonti.sha256")
mkdir -p pr3/out private/tc private/pr3
if [ "${2-}" != pronto ];then bash pr2/prepara.sh "$A";fi
unzip -qo "$A/Perseo_G8_archivio.zip" g8priv/cambio.cpp 'g8priv/*_eventi.npz'
unzip -qo "$A/Perseo_G9_archivio.zip" 'g9priv/*_stime.npz' 'g9priv/*_conto.npz' g9priv/conti_tutti.csv
