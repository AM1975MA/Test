"""Casi minimi senza dati di mercato per i difetti e le correzioni di F06."""
import numpy as np
from motore_c import prepara
assert __debug__
def run(v='G',regola='',*,lag=0,missing=False,old=False,alert=False,alarm=False,down=False,blocked=False,restore=False,skip=(),later=False):
    n=14
    q=dict(O=np.zeros((n,5)),cooldown_rule=np.zeros(n),recovery=np.zeros(n))
    ids=np.tile([[0,1]],(n,1));w=np.tile([.5,0.],(n,1))
    op=np.full((n,3),100.);pc=op.copy();lo=op.copy()
    ok=np.ones_like(lo,bool);med=np.full_like(lo,100000.);vol=med.copy()
    conf=np.full((n-2,3),np.nan)
    if missing:pc[0,0]=np.nan
    if alert:
        op[0,0]=90.;lo[0,0]=89.;pc[1,0]=90.;op[1,0]=90.;lo[1,0]=90.
        w[1:,0]=.9
    if alarm:
        lo[5,0]=94.
        conf[2,0]=101. # chiusura 4, prima dell'allarme
    if down:
        pc[1,0]=97.;op[1,0]=97.;lo[1,0]=97.;w[1:,0]=.9
    if blocked:
        w[:]=[.45,.45];ids[1:]=[2,1];vol[1,0]=1.
    if restore:lo[0,0]=93.
    return prepara(q,(op,lo,pc,ok,conf,med,None),vol)('TR',ids,w,np.ones(n),np.full_like(op,.055),np.ones(n),0,n-1,lag,15,10,1,.1,False,variante=v,vincolo=regola,prudente=not old,escludi=skip,dopo=later)
def compra(res,j=0):
    f=res[1];return list(f['day'][(f['id']==j)&(f['qty']>0)])
def stop(res):return list(res[1]['day'][res[1]['stop']==1])
assert compra(run(missing=True,old=True))==[]
assert compra(run(missing=True))==[1]
assert compra(run('C',alarm=True,lag=2))==[2,7]
assert compra(run('G',alarm=True,lag=2))==[2,9]
assert stop(run('G',alert=True))==[0]
assert stop(run('E',alert=True))==[]
assert compra(run('E',alert=True))[:2]==[0,1]
assert compra(run('E','J',alert=True))==[0,7]
assert compra(run('E','K',down=True))==[0,2]
assert compra(run('E',down=True))==[0,1]
assert compra(run('E','X',blocked=True),2)[0]>=3
assert run('E','X',blocked=True)[3]['attivi_max']==2
assert compra(run('E',skip=[(0,0)]))[0]==1
assert stop(run('E',restore=True))==[0]
x=run('E',restore=True,later=True)
assert not stop(x) and x[1][1]['qty']<0 and x[1][1]['day']==1
print('14 controlli sintetici superati.')
