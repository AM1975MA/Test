"""Pacchetto privato. Include scelte, stime, conti e nastri. Esclude serie sorgente di terzi."""
import zipfile,hashlib
from pathlib import Path
from importlib.metadata import version as dist_version
import xgboost
def version(k):return xgboost.__version__ if k=='xgboost' else dist_version(k)
R=Path('eq19');D=Path('tmp19')
(R/'ambiente.txt').write_text('\n'.join(k+'=='+version(k) for k in ['numpy','pandas','scipy','scikit-learn','xgboost'])+'\n')
def checksum(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def manifest(name,paths):
 s=''.join(checksum(p)+'  '+str(p)+'\n' for p in sorted(set(paths)))
 (R/name).write_text(s)
files=[p for p in D.iterdir() if p.is_file() and (p.name.startswith(('pairs','rank','traccia','conto_')) and p.suffix not in ['.py','.log','.so'] and p.name not in ['rank_close','rank_extc','rank_exth','rank_extlog','rank_log','conto_preliminare.csv.gz','conto_prova.npz'])]
manifest('privati.sha256',files)
manifest('input.sha256',[Path(x) for x in ['tmp17/TR2.npz','tmp17/EU.npz','tmp17/USA.npz','tmp17/barre.npz','tmp12/rose.npz','tmp12/prima/plans_TR_NO_CLUSTER.npz','tmp12/test_CM.npz','esecuzione/C/segnali.npz','esecuzione/C/piani.npz','orig/Perseo_F29/evidence/USA_union.npz','u19/data/FEATURES.json','u19/data/USA_COMPACT.pkl','u19/data/EU_HYBRID.pkl','u19/data/USA_HYBRID.pkl','eq14/ampio.py','eq12/scelta.py','eq13/conti.py','eq13t/conti.py','eq11/motore.cpp','eq14/fonti.sha256','eq17/input.sha256']]+list(Path('inputs/Perseo_F29/frozen/project/u76/results').glob('*/CANDIDATI_*.csv.gz')))
manifest('esiti.sha256',[p for p in R.iterdir() if p.is_file() and p.name!='esiti.sha256'])
with zipfile.ZipFile('../Perseo_EQ19.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for p in sorted(files+[p for p in R.iterdir() if p.is_file()]):
  z.write(p,'work/'+str(p))
 z.write('../Perseo_EQ19.html','Perseo_EQ19.html')
with zipfile.ZipFile('../Perseo_EQ19.zip') as z:assert z.testzip() is None
