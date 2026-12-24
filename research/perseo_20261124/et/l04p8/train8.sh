#!/bin/bash
set -euo pipefail
for m in TR USA EU; do for k in R GD G G0 D; do echo "$m $k"; done; done | xargs -P 7 -n 2 python -B p8/fit8.py
