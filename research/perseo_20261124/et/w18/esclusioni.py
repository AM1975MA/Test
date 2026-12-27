"""Esegue W17 su cataloghi completi meno famiglie TR. Nessun aggiornamento alle fonti."""
from pathlib import Path
import pandas as pd,sys,os,subprocess
root=Path.cwd()
p=root/'W18/privato/esclusioni';p.mkdir(exist_ok=True)
k=p/'W17/privato';k.mkdir(parents=True,exist_ok=True)
for path in ['D2','W09','W10','W16','W11','rebuild','conto_TR','W17/piani.py','W17/conti.py','W17/attribuzione.py','W17/privato/FULL']:
 if not (p/path).exists():(p/path).symlink_to(root/path)
z=pd.read_csv('W17/privato/titoli.csv').query("area=='TR' and serie=='G'")
best=z.groupby('indice').contributo.sum().nlargest(3)
a=pd.read_csv('W17/privato/universo.csv',keep_default_na=False)
b=a[(a.market=='TR')&a.indice.isin(best.index)]
tests={f'T{i+1}':[name] for i,name in enumerate(best.index)}
tests['T123']=list(best.index)
for tag,l in tests.items():
 g=b[b.indice.isin(l)].gruppo17
 a[tag]=~((a.market=='TR')&a.gruppo17.isin(g))
 print(tag,(~a[tag]).sum(),l,flush=True)
a.to_csv(k/'universo.csv',index=False)
os.chdir(p)
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
for tag in tests:
 with open(tag+'.log','w') as f:
  for name in ['piani','conti','attribuzione']:
   subprocess.run([sys.executable,'W17/'+name+'.py',tag],env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
 print(tag,'done',flush=True)
result=pd.concat([pd.read_csv(k/tag/'attribuzione.csv') for tag in tests]).query("area=='TR'")
result.to_csv(root/'W18/esclusioni.csv',index=False)
print(result.to_string(index=False))
