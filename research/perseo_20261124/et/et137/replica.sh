#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
sha256sum --quiet -c et137/inputs.sha256
for step in lock score support check; do python3 et137/$step.py; done
sha256sum --quiet -c et137/outputs.sha256
