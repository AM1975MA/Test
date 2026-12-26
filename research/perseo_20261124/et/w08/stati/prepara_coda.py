from pathlib import Path
import sys,pandas as pd,numpy as np
from zipfile import ZipFile
sys.path.insert(0,str(Path('../../orig/Perseo_F29/frozen/project/u59').resolve()))
from rank59 import bridge
root=Path('../u75/lib')
with ZipFile(root/'PERSEO_U19_CODICE_RISULTATI.zip') as ar:
 for p in ar.namelist():
    if p.endswith('/V6_PORT_SOURCE.py'):ar.extract(p,'priv')
with ZipFile(root/'PERSEO_U19_DATI_COMPLETI.zip') as data, ZipFile(next(root.rglob('OLC108*.zip'))) as source:
 trade=pd.read_csv(data.open("data/TR1846_CLASSIFICATION.csv"))
 with np.load(data.open("data/TR1846_OHLCV.npz"), allow_pickle=False) as frozen:
    older = {k: frozen[k] for k in ("dates", "names", "C", "O", "observed", "open_observed")}
 bridge(trade,older,data,source,Path('priv'))
