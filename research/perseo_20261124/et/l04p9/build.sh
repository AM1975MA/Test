#!/bin/bash
set -euo pipefail
mkdir -p priv9
printf 'TR\nUSA\nEU\n'|xargs -P 3 -n 1 python -B p9/daily.py
