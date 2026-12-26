set -eu
mkdir -p orig archive workhist
sha256sum --quiet -c W07/fonti.sha256
unzip -qo input/ETF/Perseo_ET208.zip
unzip -qo input/ETF/Perseo_EQ14.zip 'tmp12/*109.csv'
unzip -qo input/ETF/Perseo_F29_Ricerca.zip -d orig
unzip -qo input/ETF/*F7*.zip -d orig/Perseo_F29/frozen
ln -sfn ../orig workhist/orig
ln -sfn ../input workhist/archivio
for a in input/ETF_Research/*/EU_Original39_RH50_Checkpoint_20261031.zip input/ETF_Research/*/OLC100_20261112_SOURCE_FINAL.zip;do ln -sfn "$PWD/$a" archive/;done
unzip -qo input/ETF/Perseo_ET190.zip 'tmp190/conti*'
bash W06/storia.sh
