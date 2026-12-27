from pathlib import Path
import numpy as np,pandas as pd,sys,os
R=Path('rebuild/senza').resolve()
os.chdir('D2')
sys.path.insert(0,str(Path('et182').resolve()))
import prices as p
params=pd.read_csv(R/'param.csv',parse_dates=['month'],float_precision='round_trip').set_index(['month','feature'])
load=p.rettifiche.carica
p.rettifiche.carica=lambda m:load(m,base=True)
for m in ['USA','EU','TR']:
 with np.load(p.DATA/(m+'.npz')) as ref,np.load(p.DATA/(m+'_aux.npz')) as aux:
    q=p.prices(m,ref,aux)
 z=np.load('et12/dati/storico/'+m+'.npz')
 for c in ['ud1','uneg','recovery','cooldown_rule']:q[c]=z[c]
 q['g']=np.where(q['g7']==.945,1.,q['g7'])
 p.trail(q);p.brake(q,params)
 np.savez(R/('grid_'+m+'d2.npz'),**q)
 print(m,flush=True)
