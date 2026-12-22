"""Simulatore indipendente in euro, solo esperimento primario ET196.
Da lab: python -B et196/revisione/replica.py oppure aggiungere 'tutti'.
"""
import numpy as np
from math import floor
from types import SimpleNamespace
import sys

def execute(q,p,r,b,s):
    strategy=[0,0,4,1,4][b]
    ids=p.ids[r,strategy];weights=p.w[r,strategy];mode=p.mode[r,strategy]
    first=p.mesi[24];D,N=q.O.shape;cashid=N-2
    alerts=p.alert[r,b-1] if b in [1,2] else np.zeros(D,int)
    plans=set(p.ix)
    mobile=b in [2,4]
    cost=.003 if s%2 else .0015
    slip=.002 if s==3 else .001
    lag=s//2
    held={};lock={};cash=10000.
    cd=until=pause=signal=0
    nav=np.zeros(D);actions=np.zeros(D)
    last=None
    trades=[]
    def trade(j,qty,px,stop=False):
        nonlocal cash
        if not qty:return
        fee=1.+cost*abs(qty*px)
        cash-=qty*px+fee
        held[j]=held.get(j,0)+qty
        if not held[j]:del held[j]
        assert cash>=-1.e-7
        trades.append((k,j,qty,stop))
    for k in range(first,D):
        op=q.O[k]
        amount={j:op[j]*num for j,num in held.items()}
        nav[k]=cash+sum(amount.values())
        if k==D-1:break
        h=k-lag
        w={}
        for j,x in zip(ids[h],weights[h]):
            if x>0 and j<cashid:w[j]=w.get(j,0.)+x
        c=max(0.,1.-sum(w.values()))
        cap=(1. if mobile and h<first else q.g7[h] if b==3 else q.g[h])
        gap=sum(x*q.gap[h-1,j] for j,x in w.items())
        shock=(not mobile or h>=first) and ((gap<=-.032 and q.ud1[h-1]>=.7) or (gap<=-.044 and q.uneg[h-1]>=.75))
        scale=1.
        if shock:scale=.25;cd=3
        else:
            if q.cooldown_rule[h]==1 and q.recovery[h]:cd=0
            if cd:
                scale=.25*(4-cd if q.cooldown_rule[h]==2 else 1)
                cd-=1
        scale=min(scale,cap)
        excluded=[]
        for j in w:
            if j in lock:
                begin,expire,level=lock[j]
                if k>=expire or (k>=begin and np.any(q.confirmation[begin-1-lag:h,j]>=level)):
                    del lock[j]
                else:excluded.append(j)
        for j in excluded:del w[j]
        if excluded:
            total=sum(w.values())+c
            scale*=total
            if total>0:
                c/=total
                for j in w:w[j]/=total
        if h in plans or h>=until:signal=0
        request=signal or (alerts[h] if h>=pause else 0)
        if request:
            j=request-1
            total=sum(w.values())
            if j in w and len(w)==2 and not excluded and scale>1.e-12 and w[j]<total*(2/3)-1.e-12:
                for t in w:w[t]=total*(2/3 if t==j else 1/3)
                if not signal:
                    signal=request;until=h+5;pause=h+20
                    actions[k]=request
        change=last is None or abs(last[0]-scale)>1.e-12 or abs(last[1]-c)>1.e-12 or any(abs(w.get(j,0.)-last[2].get(j,0.))>1.e-12 for j in (w.keys()|last[2].keys()))
        if change and all(q.observed[k,j] for j in (held.keys()|w.keys())):
            # Costo teorico delle quote frazionarie, per iterazioni in euro.
            universe=sorted(held.keys()|w.keys())
            net=nav[k]
            for _ in range(20):
                shifts=[abs(net*scale*w.get(j,0.)-amount.get(j,0.)) for j in universe]
                nxt=nav[k]-sum(1.+x*cost for x in shifts if x>nav[k]*1.e-10)
                if abs(nxt-net)<1.e-10:break
                net=nxt
            desired={j:floor(net*scale*w.get(j,0.)/op[j])-held.get(j,0) for j in universe}
            for j in universe:
                if desired[j]<0:trade(j,desired[j],op[j])
            buys=[j for j in universe if desired[j]>0]
            for j in sorted(buys,key=lambda z:-desired[z]*op[z]):
                qty=max(0,min(desired[j],floor((cash-1.)/(op[j]*(1.+cost+.05)))))
                trade(j,qty,op[j])
            last=scale,c,w.copy()
        for j in sorted(held):
            if not q.observed[k,j]:continue
            ref=q.PC[k,j];lim=ref*(1.-(q.dist[h,j] if mobile else .055))
            if op[j]<=lim or (q.low_observed[k,j] and 0<q.L[k,j]<=lim):
                raw=min(op[j],lim)
                trade(j,-held[j],raw*(1-slip),True)
                if not mode[h]:cd=3
                deep=raw<=.92*ref
                lock[j]=(k+(4 if deep else 2),k+(7 if deep else 4),(raw+ref)/2)
                last=None
    return nav,actions,np.array(trades)

def run(full):
    z=np.load('tmp/prices_TR.npz')
    q=SimpleNamespace(**{key:z[key] for key in 'O L PC dist g g7 gap observed low_observed cooldown_rule recovery ud1 uneg'.split()})
    cc=z['C'];cc[~q.low_observed|(cc<=0)]=np.nan
    bm=z['tickers'].tolist().index(z['bm'].item())
    rel=cc[2:]/cc[:-2]
    q.confirmation=np.full_like(cc,np.nan)
    q.confirmation[2:]=np.where((rel>rel[:,bm,None])&(cc[2:]>cc[1:-1]),cc[2:],np.nan)
    p=SimpleNamespace(**dict(np.load('tmp192/piani_TR.npz')))
    assert p.alert.min()>=0
    base=np.load('tmp196/base.npz')
    nav=base['nav'];act=base['azioni'];sizes=base['sizes'];fills=base['fills']
    begin=np.r_[0,sizes.ravel().cumsum()[:-1]].reshape(sizes.shape)
    start=p.mesi[24]
    err=0.;n=0
    for r in (range(90,-1,-1) if full else [90]):
        for b in range(5):
            for s in range(4):
                v,a,tr=execute(q,p,r,b,s)
                offset=begin[r,b,s]
                f=fills[offset:offset+sizes[r,b,s]]
                obs=np.column_stack([f['day'],f['id'],np.rint(f['qty']),f['stop']])
                n+=len(f)
                if not np.array_equal(obs,tr):
                    m=min(len(obs),len(tr));j=np.flatnonzero((obs[:m]!=tr[:m]).any(1))
                    k=j[0] if len(j) else m
                    raise AssertionError((r,b,s,len(obs),len(tr),obs[k:k+3],tr[k:k+3]))
                np.testing.assert_array_equal(a,act[r,b,s])
                err=max(err,np.abs(v[start:]-nav[r,b,s,start:]).max())
                assert err<1.e-6
        if r%30==0:print('Da 90 a',r,'ordini replicati',n,'scarto NAV',err,flush=True)
if __name__=='__main__':run('tutti' in sys.argv)
