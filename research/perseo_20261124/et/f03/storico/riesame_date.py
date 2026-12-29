"""Confronta le date delle segnalazioni iniziali con la scadenza corretta.
Uso: python riesame_date.py radice_checkout_o_cartella_con_tre_file
"""
import sys,csv,pandas as pd
from pathlib import Path
src=Path(sys.argv[1])
def read(k):
 p=(src/'research/perseo_20261124'/k) if (src/'research').is_dir() else (src/Path(k).name)
 return pd.read_csv(p)
r=read('et/et70/out/revisions.csv');u=read('u63/results/CICLI.csv');t=read('u63/results/TR_TITOLI.csv')
j=t.merge(u[['market','date','check','known','execution','lag']],on=['market','date','check','known'],how='left',validate='m:m')
assert len(j)==2*len(t) and j.lag.notna().all()
f=csv.writer(sys.stdout,lineterminator='\n')
f.writerow(['id','file','base','righe','known_prima','known_uguale','known_dopo'])
for id,path,z,a in [('ET70','revisions',r,'revision'),('U63','CICLI',u,'execution'),('U63','TR_TITOLI',j,'execution')]:
 for col in ('date',a):
  x=pd.to_datetime(z.known);y=pd.to_datetime(z[col]);assert x.notna().all() and y.notna().all()
  f.writerow([id,path,col,len(z),int((x<y).sum()),int((x==y).sum()),int((x>y).sum())])
 assert (x<y).all()
