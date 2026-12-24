set -euo pipefail
sha256sum --quiet -c p9/data.sha256 p11/input.sha256 p11/data.sha256
{ for k in R P L D M C; do for m in TR USA EU; do for seed in 147 347; do echo "$m $k $seed"; done; done; done; } | xargs -P 8 -n 3 python -B p11/train11.py
