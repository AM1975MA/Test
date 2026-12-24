set -euo pipefail
mkdir -p priv11
sha256sum --quiet -c p9/input.sha256 p11/input.sha256 p10/locked.sha256
if [[ ! -f priv9/TR_X.npy ]]; then bash p9/build.sh; fi
sha256sum --quiet -c p9/data.sha256
if [[ ! -f priv11/TR_ctx.npy || "${1:-}" = fit ]]; then bash p11/build.sh; fi
sha256sum --quiet -c p11/data.sha256
python -B p9/diagnose.py inputs
python -B p11/check_inputs.py
if [[ "${1:-}" = fit ]]; then bash p11/train.sh; fi
sha256sum --quiet -c p11/paths.sha256
python -B p11/select11.py
sha256sum --quiet -c p11/locked.sha256
python -B p11/check_weights.py
python -B p11/score11.py
python -B p11/check11.py
python -B p11/sensitivity.py
python -B p11/explore.py
sha256sum --quiet -c p11/results.sha256
echo REPLICA_OK
