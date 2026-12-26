from pathlib import Path
import numpy as np,pandas as pd,sys
D=Path('D2/et12').resolve()
sys.path.insert(0,str(D/'code'))
import previsione as e
e.imposta('D2')
e.stima08.FEATS={'pre':e.PRE}
pred,ev,train,params=e.build('main')
assert (train.last_admission<train.month).all() and (train.last_target<train.month).all()
old=pd.read_csv(D/'results/D2_parametri.csv',parse_dates=['month'],float_precision='round_trip')
pd.testing.assert_frame_equal(params,old,atol=1.e-10,rtol=0)
train.to_csv('W09/stop_fit.csv',index=False)
params.to_csv('rebuild/param.csv',index=False)
for stop in ['2024-06-14','2025-06-30','2026-02-02']:
 e.imposta('D2',stop)
 small,_,_,_=e.build('cut')
 for m in e.MARKETS:
    before=small[m]['pre'];n=len(before);x=pred[m]['pre'][:n]
    np.testing.assert_allclose(x,before,atol=1.e-10,rtol=0,equal_nan=True)
    print(m,stop,n,np.nanmax(abs(x-before)),flush=True)
