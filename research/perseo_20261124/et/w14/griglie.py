import os,sys,numpy as np,pandas as pd
from pathlib import Path
out=Path('rebuild/senza').resolve()
out.mkdir(exist_ok=True,parents=True)
F=Path('orig/Perseo_F29/frozen').resolve()
os.chdir('D2')
sys.path.insert(0,str(Path('et182').resolve()))
import prices as p
sys.path.insert(0,str(F))
sys.modules.pop('prova',None)
from regenerate_f7 import native
macro=pd.read_csv(F/"macro.csv",index_col=0,parse_dates=True)
params=pd.read_csv('et12/results/storico_parametri.csv',parse_dates=['month'],float_precision='round_trip').set_index(['month','feature'])
load=p.rettifiche.carica
p.rettifiche.carica=lambda m:load(m,base=True)
for m in ['TR','EU','USA']:
 with np.load(p.DATA/(m+'.npz')) as ref,np.load(p.DATA/(m+'_aux.npz')) as aux:
    q=p.prices(m,ref,aux)
 a=pd.read_csv(F/'plans'/f'{m}_F7.csv',parse_dates=['date','known']).set_index('date')
 z=native.prepare(m,a,macro).q
 for c in ['ud1','uneg','recovery','cooldown_rule']:q[c]=z[c]
 q['g7']=z['g']
 q['g']=np.where(q['g7']==.945,1.,q['g7'])
 p.trail(q);p.brake(q,params)
 np.savez(out/('grid_'+m+'d2.npz'),**q)
 print(m,flush=True)
