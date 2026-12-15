#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
if [ "$#" -gt 0 ]; then
    python input46.py "$1"
fi
test -s out/signals.csv
python train.py
python accounts46.py
python evaluate46.py
python europe.py
python evaleu.py
if [ "$#" -gt 0 ]; then
    python check54.py "$1/london.csv"
else
    python check54.py
fi
sha256sum -c SHA256SUMS
