"""AD03: build strictly lagged signals, reconcile monthly experiments, price cash control."""
import os,sys,multiprocessing as mp
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ['AD03_ROOT'])
sys.path.insert(0,str(ROOT/'et35'))
import common as C
import pandas as pd,numpy as np
OUT=HERE/'out'
OUT.mkdir(exist_ok=True)
def save(x,f):
    pd.DataFrame(x).to_csv(OUT/(f+'.csv'),index=False,float_format='%.16g')
def path_features(prefix):
    p=prefix[-64:]
    assert len(p)==64
    r=np.diff(np.log(np.where(p>0,p,np.nan)),axis=0)
    ok=np.isfinite(r).all(1)
    n=ok.reshape(9,7).sum(1)
    res=dict(n63=ok.sum(),n21=ok[-21:].sum(),block_min=min(n))
    if res['n63']<50 or res['n21']<15 or min(n)==0:return res
    v=r[ok];sd=v.std(0,ddof=1)
    if min(sd)<=0 or (v[:,0]<0).sum()==0:return res
    weekly=7*np.where(ok[:,None],r,0.).reshape(9,7,2).sum(1)/n[:,None]
    rel=weekly.std(axis=0,ddof=1)/(np.sqrt(7)*sd)
    eff=v.sum(0)/np.abs(v).sum(0)
    spread=v[:,1]-v[:,0]
    return dict(**res,m21=spread[-res['n21']:].sum(),m63=spread.sum(),corr=np.corrcoef(v.T)[0,1],
                vol_ratio=np.log(sd[1]/sd[0]),eff=eff[1]-eff[0],smooth=rel[0]-rel[1],
                protect=(v[v[:,0]<0,1]>=0).mean())
def inputs(m):
    c=C.load(m)
    with np.load(ROOT/'et20/dati'/f'{m}.npz') as raw:
        ix=pd.DatetimeIndex(raw['dates']);nm=pd.Index(raw['names']);mat=raw['close']
    original=pd.read_csv(HERE.parent/'et35/out/signals32.csv')
    ref=original[original.market==m].sort_values('month').reset_index(drop=True)
    signals,rev=C.inputs(m)
    rows=[]
    for i,rec in enumerate(signals):
        v=ref.iloc[i]
        assert all(rec[k]==v[k] for k in ['month','fav','other','market'])
        assert all(rec[k]==pd.Timestamp(v[k]) for k in ['date','cutoff','end'])
        assert abs(rec['base_w']-v.base_w)<1e-12
        j=ix.get_loc(rec['date']);li=nm.get_indexer([v.fav,v.other])
        assert min(li)>=0 and ix[j-1]==rec['cutoff']<rec['date']
        x=path_features(mat[:j,li]);assert x['n63']==rec['joint63']
        assert path_features(mat[j-64:j,li])==x
        if 'eff' in x:
            y=path_features(mat[j-64:j,li[::-1]])
            for key in ('m21','m63','vol_ratio','eff','smooth'):
                assert abs(x[key]+y[key])<1e-11
        rows.append(dict(market=m,month=v.month,date=v.date,cutoff=v.cutoff,fav=v.fav,other=v.other,
                 share=rec['base_w'],complete='eff' in x,**x))
    assert len(rows)==82
    return rows,rev
def cash_path(c):
    t=c.original.copy()
    mask=c.ok&(c.v!=.5)
    mask[-1]=False
    j=c.ids[mask,1]
    t[mask,c.cash]+=t[mask,j]
    t[mask,j]=0.
    assert abs(t.sum(1)-1.).max()<1e-10
    return t
def one(job):
    m,i=job;c=C.load(m);st,en=c.bound[i:i+2]
    h=C.trim(c,en)
    out=[]
    for r in ['E14','Solo','Cassa']:
        w=np.full(82,np.nan)
        if r=='Solo':w[i]=0.
        t=C.target(c,w)
        if r=='Cassa': t[st:en]=cash_path(c)[st:en]
        assert np.max(abs(t[:st]-c.original[:st]),initial=0.)<1e-11
        a=C.simulate(h,t[:en+1],h.dist)
        err=np.max(abs(a.nav[:st+1]-c.unit.nav[:st+1]))
        assert err<2e-6
        v=a.nav[st:]/a.nav[st]
        out.append(dict(market=m,month=C.MONTH[i],date=c.days[st],end=c.days[en],rule=r,
                        logret=np.log(v[-1]),floor=np.log(v.min()),orders=(a.i>=st).sum(),
                        cost=a.fee[a.i>=st].sum()/a.nav[st],stops=a.l[st:en,8].sum(),
                        blocked=a.l[st:en,11].sum(),stale=a.l[st:en,20].sum(),prefix_error=err,nav_error=a.err))
    return out
def main():
    save(sum([C.common(m) for m in C.M],[]),'parity')
    s=[inputs(m) for m in C.M]
    f=pd.DataFrame(sum([x[0] for x in s],[]))
    save(f,'signals')
    save(sum([x[1] for x in s],[]),'events')
    print(f.groupby('market')[['complete','n63','block_min']].agg(['min','sum']),flush=True)
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as pool:
        a=pd.DataFrame(sum(pool.map(one,[(m,i) for i in range(82) for m in C.M]),[]))
    ref=pd.read_csv(HERE.parent/'et35/out/episodes.csv',parse_dates=['date','end'])
    key=['market','month','date','end','rule']
    both=a.merge(ref,on=key,validate='one_to_one')
    assert len(both)==492
    for v in ['logret','floor','cost','orders','stops','blocked','stale']:
        e=np.abs(both[v+'_x']-both[v+'_y'])
        assert e.max()<1e-10,(v,e.max())
    save(a,'episodes')
    print('492 episodes matched ET35, 246 controls with cash. Prefix NAV error',a.prefix_error.max(),flush=True)
if __name__=='__main__':main()
