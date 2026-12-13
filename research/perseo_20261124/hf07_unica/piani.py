"""Recreate HF07 signals strictly before the decision. Export only anonymous derived fields."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(Path('../hf_mensile').resolve()))
from setup_data import Q,P,M,B,D
from prediction import common_bands
import conto as c
import portafoglio as t3
sys.path.insert(0,str(Q/'prova'))
import esposizione as exposure
from unica import integrate,decision,METHODS,EPS

OUT=Path('results')
TMP=Path('tmp')
KEY=['market','arm','scenario']
MAIN=METHODS[:3]
SENS='Complete'
ALL=METHODS+[SENS]
def save(d,name,compress=False):
    if compress:d.to_csv(OUT/(name+'.csv.xz'),index=False,compression=dict(method='xz',preset=3))
    else:d.to_csv(OUT/(name+'.csv'),index=False)

def select(left,right,w,days,date):
    started=days.searchsorted(date)
    x,y=left[:started],right[:started]
    v=decision(w,x,y)
    for label,price in [('a',x),('b',y)]:
        active=np.flatnonzero(np.isfinite(price)&(price>0))
        v['last_'+label]=days[active[-1]] if len(active) else pd.NaT
        v['gaps_'+label]=64-np.sum(np.isfinite(price[-64:])&(price[-64:]>0))
        if len(active):assert days[active[-1]]<date
    v['complete']=v['gaps_a']+v['gaps_b']==0
    v[SENS]=v['Insieme'] if v['complete'] else w
    return v

def make(m):
    control,_,sg=c.controls(m)
    pk,u=control['UNICA']
    dates=pk.plans.index[(pk.plans.index>=B)&(pk.plans.index<D)]
    assert len(dates)==(78 if m=='TR' else 58)
    with np.load(P/'corrette'/f'{m}.npz') as raw:
        x=raw['close']
        day=pd.DatetimeIndex(raw['dates'])
        names=pd.Index(raw['names'])
    rows=[];checks=[];errors=[]
    for date,stop in zip(dates,list(dates[1:])+[D]):
        plan=pk.plans.loc[date];ref=sg.loc[date]
        assert pd.Timestamp(ref.prior)<date and plan.known<date
        n=pk.days.get_loc(date);end=pk.days.get_loc(stop)
        ia,ib=pk.q['d1'][0,n],pk.q['d2'][0,n]
        a,b=pk.q['tickers'][ia],pk.q['tickers'][ib]
        assert a==plan.a and b==plan.b and a!=b
        assert (pk.q['d1'][0,n:end]==ia).all() and (pk.q['d2'][0,n:end]==ib).all()
        pair=u[n,[ia,ib]];eligible=pair.min()>1.e-10
        assert pair.sum()>0
        w=pair[0]/pair.sum()
        if eligible:assert abs(w-ref.CERTEZZA)<EPS
        else:assert abs(w-1)<EPS or w<EPS
        i,j=names.get_loc(a),names.get_loc(b)
        s=select(x[:,i],x[:,j],w,day,date)
        k=day.get_loc(date)
        left,right=x[:,i].copy(),x[:,j].copy()
        left[k:]=np.nan;right[k:]=1.e9
        shock=select(left,right,w,day,date)
        assert s==shock
        adjusted=integrate(*pair,left[:k],right[:k])
        assert abs(adjusted[0]-pair.sum()*s['Insieme'])<EPS
        np.testing.assert_allclose(adjusted,integrate(*pair[::-1],right[:k],left[:k])[::-1],rtol=0,atol=EPS)
        row=dict(market=m,date=date,end=stop,known=plan.known,prior=ref.prior,
                 a=ia,b=ib,
                 sessions=end-n,eligible=eligible,mass=pair.sum(),**s)
        rows.append(row)
        checks.append(dict(market=m,date=date,shock_equal=s==shock,api_error=abs(adjusted[0]-pair.sum()*s['Insieme'])))
        errors.append((date,i,j,n,end))
    pd.DataFrame(errors,columns=['date','i','j','start','stop']).to_pickle(TMP/f'ids_{m}.pkl')
    return pd.DataFrame(rows),pd.DataFrame(checks)

def main():
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(make,M))
    p,ch=[pd.concat(v,ignore_index=True) for v in zip(*r)]
    assert p.available.all() and len(p)==194 and p.eligible.sum()==191
    assert (p.loc[~p.eligible,ALL].sub(p.UNICA,axis=0).dropna().abs()<EPS).all().all()
    save(p,'piani')
    save(ch,'cronologia')
    print(p.groupby('market')[['eligible','complete','available']].sum())
    print(p[ALL].sub(p.UNICA,axis=0).abs().gt(EPS).groupby(p.market).sum())
if __name__=='__main__':main()
