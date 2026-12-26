set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p D2
cd D2
a=../input/ETF
unzip -p "$a/Perseo_ET173.zip" 'private/ETF/Perseo_Q_Ricerca_20261213.zip' > q.zip
unzip -oq q.zip
unzip -oq "$a/Perseo_ET181.zip"
unzip -qo private/ETF/Perseo_ET12_ET14_Ricerca.zip 'et12/*'
unzip -qo "$a/Perseo_ET173.zip" 'et119/*'
unzip -qo "$a/Perseo_ET182.zip" 'et182/*'
for k in 184 185 186 187 188;do unzip -qo "$a/Perseo_ET$k.zip" "et$k/*"; done
unzip -oq "$a/Perseo_ET188.zip" 'tmp188/conti*'
unzip -oq "$a/Perseo_ET185.zip" 'tmp185/*'
mkdir -p tmp
cp et182/disegno/* tmp/
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/trail.cpp -o tmp/trail.so
python -B et182/prices.py
