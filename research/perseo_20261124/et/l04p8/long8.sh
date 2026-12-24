#!/bin/bash
set -euo pipefail
sha256sum --quiet -c p8/locked.sha256
{ for i in {0..4}; do echo TR "$i" 5; done; echo USA 0 1; echo EU 0 1; } | xargs -P 7 -n 3 python -B p8/long8.py
python -B p8/long8.py
