set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
unzip -qo private/ETF/Perseo_Q_Ricerca_20261213.zip -d q172
sha256sum --quiet -c et168/inputs.sha256
for m in USA EU TR; do python et172/train.py "$m" all; done
python et172/score.py
python et172/account.py all
python et172/extra.py all
python et172/check.py
