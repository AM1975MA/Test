#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c area_mese/inputs.sha256
python area_mese/pilot.py
sha256sum --quiet -c area_mese/locked.sha256
python area_mese/score.py
sha256sum --quiet -c area_mese/outputs.sha256
