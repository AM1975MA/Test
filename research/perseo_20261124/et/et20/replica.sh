#!/bin/sh
set -eu
sh inizio.sh
for step in controlli calendario attribuzione coppia trasferimento registro verifica
do
 echo ">>> $step"
 python3 -B "codice/$step.py"
done
if [ "${PDF:-1}" = 1 ]; then python3 -B codice/rapporto.py; fi
