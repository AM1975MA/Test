#!/bin/bash
set -euo pipefail
sha256sum p8/fit8.py p8/train8.sh priv8/*_{G,G0,R,D,GD}.npz >p8/paths.sha256
python -B p8/select8.py
sha256sum p8/select8.py p8/choices.csv p8/traces.csv priv8/*_locked.npz >p8/locked.sha256
