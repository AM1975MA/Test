#!/usr/bin/env bash
# Usare una directory nuova. Nessun input originale viene modificato.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset RESUME
src=$(cd "$(dirname "$0")" && pwd)
inputs=$(cd "$1" && pwd)
dst=$(mktemp -d "$PWD/replica_et182.XXXXXXXX")
echo "Cartella di lavoro $dst"
cd "$dst"
mkdir -p tmp et182/out
cp "$src"/*.py "$src"/*.cpp et182/
testhash() { printf '%s  %s\n' "$1" "$2" | sha256sum --check -; }
et173="$inputs/Perseo_ET173.zip"
et181="$inputs/Perseo_ET181.zip"
q="$inputs/Perseo_Q_Ricerca_20261213.zip"
testhash 92c942cc27f8af6139c50cfe3df42c60389c2f8a22ae471e4fc3bbe3c0f4e226 "$et173"
testhash 1a005967b5351e78f7b1d04093d687a77c98aae37d0068999012a9b2ff216305 "$et181"
if [[ ! -e "$q" ]]; then
 q="$dst/tmp/Perseo_Q_Ricerca_20261213.zip"
 unzip -p "$et173" 'private/ETF/Perseo_Q_Ricerca_20261213.zip' > "$q"
fi
testhash 471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424 "$q"
unzip -qo "$q"
unzip -qo "$et181"
e=private/ETF/Perseo_ET12_ET14_Ricerca.zip
testhash 342486d033db7b8f13ff9d778e309d7fe69d55b94378f210e258caf0907b9360 "$e"
unzip -qo "$e" 'et12/*'
unzip -qo "$et173" 'et119/*'
python -B et181/replica.py --verifica
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/trail.cpp -o tmp/trail.so
python -B et182/prices.py
cp tmp/checkprices.csv et182/out/
python -B et182/baskets.py
python -B et182/swap.py
python -B et182/select182.py
python -B et182/model.py
if [[ "${2:-}" = "--parita" ]]; then exit 0; fi
python -B et182/checkbroker.py > et182/out/parita_broker.txt
python -B et182/grid.py train
python -B et182/layers.py
python -B et182/cross.py train
python -B et182/grid.py valid
python -B et182/cross.py valid
python -B et182/finish.py
python -B et182/diagnostics.py
python -B et182/robust.py
python -B et182/orders.py
python -B et182/strati.py
python -B et182/post.py
python -B et182/orders.py post
python -B et182/sincroni.py
python -B et182/ulteriori.py
python -B et182/robust.py post
python -B et182/stress.py
python -B et182/verifica.py
echo "Risultati in $dst/et182/out"
