"""Griglia preapertura, input e misure dei due ETF dalla prossima apertura eseguibile."""
from pathlib import Path
import sys
import numpy as np,pandas as pd
sys.path.insert(0,'q172/prova')
from rettifiche import carica
D=Path('et177'); M=['USA','EU','TR']; START='2024-01-01'; END='2026-11-02'
K=['m','plan','date']
def rd(p,**kwargs):return pd.read_csv(p,float_precision='round_trip',**kwargs)
def save(t,name):
    extra=dict(compression={'method':'gzip','mtime':0}) if name.endswith('.gz') else {}
    pd.DataFrame(t).to_csv(D/name,index=False,**extra)
def read(n):return rd(D/(n+'.csv'))
def source(m):
    s=rd('q172/inputs/Perseo_F29/results/signals.csv',usecols='market date known a b CERTEZZA'.split())
    s=s[s.market==m].set_index('date')
    nav=rd('q172/prova/out/e_nav.csv.gz',usecols='market arm scenario date nav'.split())
    nav=nav[(nav.market==m)&(nav.arm=='UNICA')&(nav.scenario=='base')].set_index('date').nav
    d=carica(m);names=pd.Index(sorted(set(s.a)|set(s.b)))
    ix=pd.Index(d['names']).get_indexer(names);assert ix.min()>=0 and nav.index.is_unique and s.index.is_unique
    days=pd.Index(pd.DatetimeIndex(d['dates']).strftime('%Y-%m-%d'))
    assert nav.index.is_monotonic_increasing and s.index.is_monotonic_increasing and nav.index[-1]==END
    assert (days.get_indexer(nav.index)>=0).all() and (nav.index.get_indexer(s.index)>=0).all()
    return dict(m=m,names=names,days=days,s=s,nav=nav,**{k:d[k][:,ix] for k in ('close','volume','open')})
def prefix(d,last,poison=False):
    a=d.copy();j=d['days'].searchsorted(last,side='right')
    for key in ('close','volume','open'):
        if poison:
            a[key]=d[key].copy();a[key][j:]=1.e8
        else:a[key]=d[key][:j].copy()
    a['nav']=d['nav'].loc[:last].copy();a['s']=d['s'].loc[:last].copy()
    if not poison:a['days']=d['days'][:j]
    return a
F=['z5','z20','acc','lv','ratio','peak','neg','weak']
FULL=[k+'_'+side for side in 'ab' for k in F]+['rho','B','age']
SMALL=['age','lv_a','lv_b','rho']
def build(d):
    m=d['m'];s=d['s'];nav=d['nav'];days=d['days'];names=d['names']
    rows=[];dt0=None
    for i,dt in enumerate(nav.index):
        if dt>=END:break
        if dt in s.index:
            plan=dt;t=s.loc[dt];dt0=i
            ids=names.get_indexer([t.a,t.b])
            assert ids.min()>=0 and ids[0]!=ids[1]
        if dt0 is None or (i-dt0)%5:continue
        age=i-dt0;known=t.known if not age else nav.index[i-1]
        j=days.searchsorted(known,side='right')-1
        assert j>=20 and days[j]<=known<dt
        close=d['close'][j-20:j+1,ids];v=d['volume'][j-20:j+1,ids]
        ok=((close>0)&np.isfinite(close)).all(0)&np.isfinite(v[-1])&(v[-1]>0)&(((v>0)&np.isfinite(v)).sum(0)>=18)
        r=np.diff(np.log(np.where(close>0,close,np.nan)),axis=0)
        r[:,~ok]=np.nan
        fast=r[-5:].mean(0);slow=r[:-5].mean(0)
        weak=ok&(fast<0)&(fast<slow)
        sd=np.maximum(.0001,r.std(0,ddof=1))
        z=r-r.mean(0);n=np.linalg.norm(z,axis=0)
        rho=float(z[:,0]@z[:,1]/n.prod()) if (n>0).all() else 0.
        weight=t.CERTEZZA
        prior=nav.index.searchsorted(known,side='right')-1
        # The very first plan can precede the initial valuation. Cash is then 10,000.
        equity=nav.iloc[prior] if prior>=0 else 10000.
        assert 0<weight<1 and equity>0
        a=dict(m=m,plan=plan,date=dt,known=known,used=days[j],nav_date=nav.index[prior] if prior>=0 else '',
               a=t.a,b=t.b,age=age,rho=rho,B=int(weak.all()),available=ok.all(),w_a=weight,
               cost_a=.003+4/(weight*equity),cost_b=.003+4/((1-weight)*equity))
        feats=[r[-5:].sum(0)/(np.sqrt(5)*sd),r.sum(0)/(np.sqrt(20)*sd),(fast-slow)/sd,np.log(sd),
               r[-5:].std(0,ddof=1)/sd,np.log(close[-1]/np.max(close,axis=0))/sd,(r<0).mean(0),weak]
        for k,x in zip(F,feats):
            for l,y in zip('ab',x):a[k+'_'+l]=y
        rows.append(a)
    out=pd.DataFrame(rows)
    out['cut']=pd.PeriodIndex(out.date,freq='Q').start_time.strftime('%Y-%m-%d')
    assert np.isfinite(out[out.available][FULL].to_numpy(float)).all() and out.date.is_unique
    return out
def outcomes(d,rows,maturity):
    # Only actual plan renewals in the permitted prefix. No artificial exit.
    s=d['s'].loc[d['s'].index<maturity];nav=d['nav'];idx=d['days']
    ends=dict(zip(s.index,s.index[1:]));results=[]
    for t in rows.itertuples():
        end=ends.get(t.plan)
        if end is None:continue
        assert t.date<end<maturity
        j,k=nav.index.get_indexer([t.date,end]);assert k>j>=0
        ix=idx.get_indexer(nav.index[j:k+1]);assert ix.min()>=0
        ids=d['names'].get_indexer([t.a,t.b])
        op=d['open'][np.ix_(ix,ids)];v=d['volume'][np.ix_(ix,ids)]
        good=(op>0)&(v>0)&np.isfinite(op)&np.isfinite(v)
        valid=good[0]&good[-1]&(5*good[1:].sum(0)>=4*(k-j))
        share=((op[1:]<op[0])&good[1:]).sum(0)/np.maximum(good[1:].sum(0),1)
        with np.errstate(divide='ignore',invalid='ignore'):
            rf=op[-1]/op[0]-1
        mark=valid&(share>=.5)&(rf< -np.array([t.cost_a,t.cost_b]))
        y=int(mark[0])+2*int(mark[1]) if valid.all() else -1
        results.append(dict(date=t.date,renew=end,steps=k-j,valid=valid.all(),y=y,ret_a=rf[0] if valid[0] else np.nan,
                     ret_b=rf[1] if valid[1] else np.nan,frac_a=share[0],frac_b=share[1]))
    return pd.DataFrame(results)
