#!/bin/bash
set -euo pipefail
A=$(realpath "${1:?Indicare la cartella della replica}")
(cd "$A" && sha256sum --quiet -c - ) < tabelle.sha256
(cd "$A" && sha256sum --quiet -c - ) < percorsi.sha256
echo "Corrispondenza integrale delle tabelle e dei file di calcolo"
