#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum -c W11/fonti.sha256
python W11/prova.py
python W11/statistiche.py
python W11/episodi.py
python W11/revisione.py
python W11/rapporto.py
sha256sum -c W11/esiti.sha256
