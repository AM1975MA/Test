"""X9. Eseguire nella cartella tmp8 preparata con gli archivi X8."""
from pathlib import Path
import numpy as np,pandas as pd,sys,os
from scipy.sparse.csgraph import connected_components
sys.path[:0]=['tc09']
import conto as tc
from types import SimpleNamespace
P=Path('../private9'); O=Path('../x9/out')
P.mkdir(exist_ok=True);O.mkdir(exist_ok=True)
areas=['TR','USA','EU']
periods={'2022-24':('2022-01','2025-01'),'2022-23':('2022-01','2024-01'),'2024':('2024-01','2025-01'),'2025-26':('2025-01','2026-11'),'2020-26':('2020-01','2026-11'),'2022-26':('2022-01','2026-11')}
methods=['V','X','S','G']
def save(frame,key):
    pd.DataFrame(frame).to_csv(O/(key+'.csv'),index=False,float_format='%.12g')
def market(m):
    e,d,_,names,j,w,q,run=tc.markets(m)
    fx=tc.rates(m,d);cap=round(10000*fx[0],2);bm=int(e['bm'])
    wt=w[:,1]*q['Z'][:,0]
    valid=(wt>0)&(j[:,0]!=j[:,1])&(j[:,1]<len(names))
    mo=np.flatnonzero(~d.to_period('M').duplicated())
    months=d[mo[:-1]].strftime('%Y-%m').to_numpy()
    return SimpleNamespace(**locals())
def stop_at(u,t,h):
    # La pianificazione usa solo le variazioni di Z osservate giorno per giorno.
    b=t
    while b<min(t+h,len(u.d)) and u.valid[b] and (u.j[b]==u.j[t]).all():b+=1
    return b
def plan(u,events,h):
    a=u.j.copy()
    for t,j in events:
        assert j not in u.j[t] and u.valid[t]
        b=stop_at(u,t,h);a[t:b,1]=j
    assert (a[:,0]==u.j[:,0]).all()
    assert (a[~u.valid]==u.j[~u.valid]).all()
    return a
def history(u):
    m=u.m
    # Utilizzare soltanto la storia comune del conto.
    if m=='TR':
        with np.load('data/fonte/conto_TR/barre.npz') as z:
            o,l,hi,c,v,div,sp,obs=np.moveaxis(z['raw'],2,0)
        assert np.all((sp==1)|~np.isfinite(sp))
    else:
        with np.load('data/fonte/Perseo_F29/frozen/corrette/'+m+'.npz') as z:
            k=pd.DatetimeIndex(z['dates']).get_indexer(u.d)
            assert np.all(k>=0)
            o,l,hi,c,v=[z[i][k].astype(float) for i in ('open','low','high','close','volume')]
            obs=np.isfinite(o);div=np.zeros_like(c)
    valid=(obs==1)&(o>0)&(c>0)&(hi>=l)&(l>0)&(v>0)&(o<=hi*1.00001)&(o>=l*.99999)&(c<=hi*1.00001)&(c>=l*.99999)
    c=np.where(valid,c,np.nan);div=np.nan_to_num(div)
    ar=pd.DataFrame(np.where(valid,v*c,0)).rolling(21).mean().to_numpy()
    r=(c+div)/np.roll(c,1,axis=0)-1;r[0]=np.nan
    cash=div.cumsum(0)
    w=pd.read_csv('data/fonte/W17/privato/universo.csv').query("market==@m").set_index('ticker').loc[u.names]
    assert w.ammesso.all() and w.gruppo17.notna().all()
    after=pd.to_datetime(w.listing,errors='coerce').to_numpy()
    gr=pd.factorize(w.gruppo17)[0]
    count=pd.DataFrame(np.isfinite(r)).rolling(126).sum().to_numpy()
    return SimpleNamespace(c=c,r=r,ar=ar,cash=cash,after=after,gr=gr,count=count)
def leaders(u,y,t):
    j=np.flatnonzero((y.ar[t]>=1e6)&(y.count[t]==126)&(np.isnat(y.after)|(u.d[t].to_datetime64()>=y.after)))
    if len(j)<5:return {}
    def lead(j,g):
        idx=np.lexsort((j,-y.ar[t,j],g))
        return j[idx[np.r_[True,np.diff(g[idx])!=0]]]
    j=lead(j,y.gr[j]);block=y.r[t-62:t+1,j]
    ok=np.ptp(block,0)>0;j=j[ok];block=block[:,ok]
    if len(j)<5:return {}
    x=block-block.mean(0);x/=np.linalg.norm(x,axis=0)
    lab=connected_components(x.T@x>.98,directed=False)[1]
    j=lead(j,lab)
    if len(j)<5:return {}
    mom=(y.c[t-21,j]+y.cash[t-21,j]-y.cash[t-126,j])/y.c[t-126,j]-1
    freq=np.sign(y.r[t-125:t-20,j]).mean(0)
    z={}
    for i,score in [(2,mom),(4,freq)]:
        pick=next((v for v in j[np.lexsort((j,-score))] if v!=u.j[t,0] and v!=u.bm),None)
        if pick is not None and pick!=u.j[t,1]:z[pick]=z.get(pick,0)|i
    return z
def signals(u,y,cut=None):
    rows=[];qs={}
    for h in [5,21]:
        a=pd.read_parquet('../private8/seg_'+u.m+'_'+str(h)+'.parquet')
        assert a.index.equals(u.d)
        qs[h]=a[['R0','R1']].fillna(-1).to_numpy().astype(int)
    age=0
    for t in range(1,len(u.d) if cut is None else cut):
        age=age+1 if (u.j[t]==u.j[t-1]).all() else 0
        if t<126 or not u.valid[t]:continue
        one,two=u.j[t]
        z=leaders(u,y,t)
        for h in (5,21):
            p=z.copy();v=qs[h][t];a=v[0] if v[0]!=one else v[1]
            if a>=0 and a!=two and a!=u.bm:p[a]=p.get(a,0)|1
            if not p:continue
            for b,src in sorted(p.items()):
                assert b!=one and b!=two
                ids=[one,two,b,u.bm]
                block=y.r[t-62:t+1,ids]
                if not np.isfinite(block[:,1:3]).all():continue
                block=np.nan_to_num(block)
                def r(n):return np.prod(1+block[-n:],axis=0)-1
                def corr(x,j):
                    a=x-x.mean(0)
                    d=np.linalg.norm(a,axis=0)
                    return (a[:,j]@a)/np.maximum(d*d[j],1e-12)
                r5,r21,r63=r(5),r(21),r(63)
                vol=block[-21:].std(0)
                c=corr(block,0);k=corr(block,1)
                freq=np.sign(block[-21:]).mean(0)
                dvol=np.minimum(block[-21:],0).std(0)
                liq=y.ar[t,ids];wt=u.wt[t]
                features=[wt,np.log1p(age),int(bool(src&1)),int(bool(src&2)),int(bool(src&4)),r21[0],r21[3],vol[3],r21[1],r63[1],vol[1],c[1],k[2],np.log1p(max(0,liq[2]))-np.log1p(max(0,liq[1]))]
                for z1 in (r5,r21,r63,vol,c,freq,dvol):
                    gap=z1[2]-z1[1]
                    features+=[gap,wt*gap]
                assert np.isfinite(features).all()
                rows.append(dict(t=t,date=u.d[t],h=h,j=int(b),src=src,second21=r21[1],**{'x'+str(i):v for i,v in enumerate(features)}))
    return pd.DataFrame(rows)
if __name__=='__main__':
    m=sys.argv[1];u=market(m);y=history(u)
    s=signals(u,y);s.to_parquet(P/f's_{m}.parquet',index=False)
    print(m,len(s),flush=True)
