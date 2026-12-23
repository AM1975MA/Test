#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# Cartella nuova. ARCHIVI indica la directory dei pacchetti originali di Library.
: "${ARCHIVI:?Impostare ARCHIVI}"
for name in EQ12 EQ10 EQ11 EQ13 EQ13T ET201; do unzip -qn "$ARCHIVI/Perseo_$name.zip"; done
unzip -qn "$ARCHIVI/Perseo_ET195_input.zip" tmp/prices_TR.npz 'tmp185/*' tmp186/input_TR.npz et186/out/calendario_TR.csv et12/dati/piani.csv
unzip -p "$ARCHIVI/Perseo_ET12_ET14_Ricerca.zip" et12/results/D2_parametri.csv >eq15/D2_parametri.csv
# Nel pacchetto privato la tabella pubblica per il confronto è in eq15/annuali_origine.csv.
# Nel repository prendere ../annuali.csv da d81798bf0b7c5b30554c7b5e025b43eba98a44b8.
cp eq15/annuali_origine.csv tmp12/peer.csv
sha256sum --quiet -c eq15/ingressi.sha256
python eq13/prepara.py
python eq15/fisso.py
for t in S A C K F;do python eq15/replay.py "$t";done
for t in analisi91 scomponi ponte controllo91 rapporto91;do python eq15/$t.py;done
