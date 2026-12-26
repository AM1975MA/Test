from pathlib import Path
import numpy as np,pandas as pd,sys,os
R=Path('rebuild').resolve()
os.chdir('D2')
sys.path.insert(0,str(Path('et182').resolve()))
import prices as p
params=pd.read_csv(R/'param.csv',parse_dates=['month'],float_precision='round_trip').set_index(['month','feature'])
load=p.rettifiche.carica
for m in ['USA','EU','TR']:
 for raw,tag in [(False,'d2'),(True,'risk')]:
    p.rettifiche.carica=lambda m:load(m,base=raw)
    with np.load(p.DATA/(m+'.npz')) as ref,np.load(p.DATA/(m+'_aux.npz')) as aux:
        q=p.prices(m,ref,aux)
    z=np.load(R/(m+tag+'.npz'))
    for c in ['ud1','uneg','recovery','cooldown_rule']:q[c]=z[c]
    q['g7']=z['g'];q['g']=np.where(z['g']==.945,1.,z['g'])
    p.trail(q);p.brake(q,params)
    if not raw:
        old=np.load('tmp/prices_'+m+'.npz')
        for k in q:
            if q[k].dtype.kind=='f':np.testing.assert_allclose(q[k],old[k],atol=1.e-12,rtol=0,equal_nan=True,err_msg=k)
            else:np.testing.assert_array_equal(q[k],old[k],err_msg=k)
    np.savez(R/('grid_'+m+tag+'.npz'),**q)
    print(m,tag,flush=True)
