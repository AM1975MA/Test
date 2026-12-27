"""W13. Conto giornaliero indipendente, con regole et186/lettura.cpp e stop SHOCK_DEPTH.
Indici assoluti. Oggi si valorizza all'apertura prima dei movimenti. L'ultima data serve solo al NAV.
"""
from functools import lru_cache
from pathlib import Path
from math import floor
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
FILL=np.dtype([('day','<u2'),('id','<u2'),('qty','<f8'),('price','<f8'),('fee','<f8'),('stop','u1')])

@lru_cache(None)
def carica(m):
    with np.load(ROOT/f'rebuild/senza/grid_{m}d2.npz') as z:
        return {k:np.ascontiguousarray(z[k]) for k in z.files if k not in ('calendar','close','UH','SA','sig')}

@lru_cache(None)
def griglia(m,nominale):
    q=carica(m)
    days=pd.DatetimeIndex(q['dates'])
    cl=np.where(q['low_observed'],q['C'],np.nan)
    rel=cl[2:]/cl[:-2]
    bm=list(q['tickers']).index(q['bm'].item())
    good=(cl[2:]>cl[1:-1])&(rel>rel[:,bm,None])
    if nominale:
        assert m=='TR'
        with np.load(ROOT/'conto_TR/assi.npz') as a:
            np.testing.assert_array_equal(a['names'],q['tickers'][:-2])
            np.testing.assert_array_equal(a['dates'],q['dates'])
        with np.load(ROOT/'conto_TR/barre.npz') as a:
            op,lo,hi,close,vol,div,sp,obs=np.moveaxis(a['raw'],2,0)
            assert np.all((sp==1)|~np.isfinite(sp))
            pc=a['pc']
            ok=(op>0)&np.isfinite(op)&(pc>0)
            mark=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
            valid=(obs==1)&(vol>0)&(lo>0)&(hi>=lo)&(close>0)&(op>0)&(op<=hi+1e-6)&(op>=lo-1e-6)
            med=pd.DataFrame(np.where(valid,vol,0.)).rolling(20).median().shift().to_numpy()
            np.testing.assert_allclose(med[20:],a['med'][20:])
            conf=np.where(good[:,:-2],close[2:],np.nan)
            return mark,lo,pc,ok,conf,med,np.nan_to_num(div)
    with np.load(ROOT/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        np.testing.assert_array_equal(raw['names'],q['tickers'][:-2])
        ix=pd.DatetimeIndex(raw['dates']).get_indexer(days)
        assert ix.min()>=20 and np.all(np.diff(ix)==1)
        med=pd.DataFrame(raw['volume']).fillna(0.).rolling(20).median().shift().to_numpy()[ix]
    return q['O'],np.where(q['low_observed'],q['L'],np.nan),q['PC'],q['observed'],np.where(good,cl[2:],np.nan),med,None

def simula(m,ids,w,mode,dist,cap,start,end,lag=0,bp=15,slip=0,intere=0,volume=0,shock=True,nominale=None,liquid=False,vols=None):
    """Output NAV locale, movimenti con giorno assoluto, numero di richieste d'acquisto ridotte per volume."""
    if nominale is None: nominale=(m=='TR' and bool(intere))
    q=carica(m)
    op,lo,pc,obs,conf,med,div=griglia(m,nominale)
    n,N=q['O'].shape
    assert 0<=start<end<n and 0<=lag and volume>=0
    assert ids.shape==w.shape==(n,2) and len(mode)==n
    shock=np.broadcast_to(shock,(n,))
    cap=np.broadcast_to(cap,(n,))
    if np.shape(dist)==(n,2):
        assert np.all(dist==.055)
        dist=.055
    dist=np.broadcast_to(dist,(n,N))
    retry=illiquid=0
    cash=10000.
    pos={}; gates={}; records=[]
    cd=0; last={}; last_f=-1.; last_cash=0.
    acc=0.; blocked=0; force=False; rate=bp/10000.; eps=1.e-12
    nav=np.empty(end-start+1)
    for k in range(start,end+1):
        h=k-lag
        if div is not None:
            acc+=sum(num*div[k,j] for j,num in pos.items())
        val=cash+sum(num*op[k,j] for j,num in pos.items())
        nav[k-start]=val+acc
        assert val>0
        if k==end or h<start:continue
        tar={}
        for i in (0,1):
            j=int(ids[h,i]); x=w[h,i]
            assert 0<=j<N and 0<=x<=1+eps
            if j<N-2 and x>0:tar[j]=tar.get(j,0.)+x
        plan_cash=max(0.,1.-sum(tar.values()))
        assert sum(tar.values())<=1+1e-10
        systemic=False
        if shock[h] and h>0:
            ud=q['ud1'][h-1];un=q['uneg'][h-1]
            if ud>=.70 or un>=.75:
                pg=sum(x*q['gap'][h-1,j] for j,x in tar.items())
                systemic=(pg<=-.032 and ud>=.70) or (pg<=-.044 and un>=.75)
        rule=q['cooldown_rule'][h]
        if rule==1 and cd and not systemic and q['recovery'][h]:cd=0
        f=1.
        if systemic:f=.25;cd=3
        elif cd:f=(4-cd)*.25 if rule==2 else .25;cd-=1
        f=min(f,cap[h])
        excluded=False
        for j in list(tar):
            if j not in gates:continue
            first,deadline,level=gates[j]
            if k>=deadline or any(conf[t-3-lag,j]>=level for t in range(max(first,lag+3),k+1)):
                del gates[j]
            else:
                excluded=True
                del tar[j]
        if excluded:
            mass=sum(tar.values())+plan_cash
            if mass>0:
                tar={j:x/mass for j,x in tar.items()}
                plan_cash/=mass
            f*=mass
        reb=force or abs(f-last_f)>eps or abs(plan_cash-last_cash)>eps or any(
            abs(tar.get(j,0.)-last.get(j,0.))>eps for j in tar.keys()|last.keys())
        if reb:
            force=True
            union=sorted(tar.keys()|pos.keys())
            assert all(np.isfinite(pc[k,j]) and pc[k,j]>0 for j in union)
            before=cash+sum(num*pc[k,j] for j,num in pos.items())
            target={j:floor(.95*before*tar.get(j,0.)*f/pc[k,j]) for j in union}
            if liquid:
                for j in union:
                    old=pos.get(j,0.)
                    if target[j]>old and not (med[k,j]*pc[k,j]>=100000 and np.count_nonzero(vols[k-20:k,j]>0)>=18):
                        target[j]=old
                        illiquid+=1
            if volume:
                for j in union:
                    old=pos.get(j,0.)
                    limit=floor(volume*med[k,j]) if np.isfinite(med[k,j]) else 0
                    if target[j]>old+limit:
                        target[j]=old+limit
                        blocked+=1
            success=all(obs[k,j] for j in union if target[j]!=pos.get(j,0.))
            amount=[(target[j]-pos.get(j,0.))*op[k,j] for j in union if target[j]!=pos.get(j,0.)]
            if not success or cash<sum(x+1+abs(x)*rate for x in amount):
                retry+=1
            else:
                if intere:
                    # A parità di data le vendite finanziano gli acquisti. Sulle frazioni
                    # il benchmark storico compensa simultaneamente i flussi.
                    union.sort(key=lambda j:target[j]>pos.get(j,0.))
                for j in union:
                    old=pos.get(j,0.)
                    delta=target[j]-old
                    px=op[k,j]
                    if abs(delta*px)<=max(1e-8,val*1e-10):continue
                    fee=1.+abs(delta*px)*rate
                    records.append((k,j,delta,px,fee,0))
                    cash-=delta*px+fee
                    if intere:assert cash>=-1.e-6
                    if old+delta>0:pos[j]=old+delta
                    else:pos.pop(j,None)
                assert cash>=-1.e-5,(m,k,cash)
                force=False
                last,last_f,last_cash=tar,f,plan_cash
        for j in sorted(pos):
            if not obs[k,j]:continue
            ref=pc[k,j];barrier=ref*(1-dist[h,j])
            if not (op[k,j]<=barrier or 0<lo[k,j]<=barrier):continue
            raw=min(op[k,j],barrier)
            px=raw*(1-slip/10000.)
            num=pos.pop(j)
            fee=1.+num*px*rate
            records.append((k,j,-num,px,fee,1))
            cash+=num*px-fee
            force=True
            if mode[h]==0:cd=3
            deep=raw<=.92*ref
            gates[j]=(k+(4 if deep else 2),k+(7 if deep else 4),.5*(ref+raw))
    return nav,np.array(records,dtype=FILL),blocked,retry,illiquid
