set -euo pipefail
mkdir -p priv11
sha256sum --quiet -c p9/input.sha256 p9/data.sha256 p11/input.sha256
printf 'TR\nUSA\nEU\n'|xargs -P 3 -n 1 python -B p11/build11.py
