from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import softmax
from types import SimpleNamespace
def src(file,a,b):
 s=Path(file).read_text();return s[s.index(a):s.index(b,s.index(a))]
exec(src("et12/code/stima08.py","PRE=","def features"))
exec(src("et12/code/stima08.py","def predict(","def build("))
model=SimpleNamespace(PRE=PRE,CLASSES=CLASSES,predict=predict,BEGIN="2022-01-03")
import sys
sys.path.insert(0,'.')
from prova import rettifiche
exec(src("et182/prices.py","EXTERNAL =","def check("))
params=pd.read_csv("et12/results/D2_parametri.csv",parse_dates=['month'],float_precision='round_trip').set_index(['month','feature'])
T=Path('tmp15');T.mkdir(exist_ok=True)
q=prices('TR',np.load('et12/dati/D2/TR.npz'),np.load('et12/dati/D2/TR_aux.npz'))
trail(q)
brake(q,params)
np.savez_compressed(T/'prices_TR.npz',**q)
new=np.load('tmp12/prices_TR.npz')
for k in new:
 if not np.array_equal(q[k],new[k]):print(k,np.sum(q[k]!=new[k]))
np.savez(T/'prezzi.npz',**{k:v for k,v in q.items() if k not in ('sig','close','recover','width','UH','SA')})
for date in ['2024-01-01','2026-10-01']:
 model.BEGIN='2020-01-02'
 chosen=params.loc[pd.Timestamp(date)]
 fixed=pd.concat([chosen]*83,keys=pd.date_range('2020-01-01',periods=83,freq='MS'))
 brake(q,fixed)
 np.save(T/('freno'+date[:4]+'.npy'),q['dist'])
# Verifica della sorgente e controllo senza le rettifiche Q.
import hashlib
assert hashlib.sha256((T/'prices_TR.npz').read_bytes()).hexdigest()=='d7a19318455de97d7c0f4c009164cb13b9173c3c411932fceccb92f24dd44021'
base=rettifiche.carica
rettifiche=SimpleNamespace(carica=lambda m:base(m,base=True))
model.BEGIN="2022-01-03"
q=prices('TR',np.load('et12/dati/D2/TR.npz'),np.load('et12/dati/D2/TR_aux.npz'))
trail(q);brake(q,params)
np.savez(T/'senzaQ.npz',**{k:v for k,v in q.items() if k not in ('sig','close','recover','width','UH','SA')})
