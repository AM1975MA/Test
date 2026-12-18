#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
sha256sum --quiet -c et137/c/base.sha256 et137/inputs.sha256
for step in draw score review; do python3 et137/c/$step.py; done
sha256sum --quiet -c et137/c/outputs.sha256
