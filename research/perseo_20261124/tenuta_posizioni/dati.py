"""Segnali prima della seduta e confronto con famiglie realmente ammesse nel cluster."""
import os
import pickle
import sys
import warnings
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=Path(os.environ.get('PERSEO_PROJECT',HERE.parent)).resolve()
U110=Path(os.environ.get('PERSEO_U110',PROJECT/'u110')).resolve()
sys.path.insert(0,str(U110))
from rientri import market, native, family_table, work
from prova import frame,rotations
OUT=Path(os.environ.get('PERSEO_TENUTA',HERE/'risultati')).resolve()
OUT.mkdir(exist_ok=True,parents=True)
MARKETS=('USA','EU','TR')
FEATURES=['debolezza','decelerazione','diffusione']
def inputs(name,phase):
    with (work/f'{name}_{phase}.pkl').open('rb') as f:m,tape=pickle.load(f)
    with np.load(work/'corrette'/f'{name}.npz') as raw:
        ds=pd.DatetimeIndex(raw['dates'])
        n=ds.searchsorted(m.days[-1],side='right')
        bars={k:pd.DataFrame(raw[k][:n],index=ds[:n],columns=raw['names']) for k in ('open','low','close','volume')}
    return m,tape,bars

def reviews(name,m,tape,bars):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        panel=frame(name,work/'corrette',m.days[-1])[['date','known','ticker','family','cluster']]
    rosters={dt:g.set_index('family') for dt,g in panel.groupby('date')}
    dates=pd.DatetimeIndex(sorted(rosters))
    families=family_table(name)
    first=np.flatnonzero(~m.days.to_period('W-FRI').duplicated())
    boundaries=np.unique(np.r_[first,np.flatnonzero(m.q['events']),len(m.days)-1])
    close=bars['close'];logret=np.log(close).diff()
    last21=np.log(close/close.shift(21))
    adv=(close*bars['volume']).rolling(63,min_periods=42).median()
    rows=[]
    for k in first:
        if not k or m.q['events'][k] or k>=len(m.days)-1:continue
        day=m.days[k];loc=close.index.get_loc(day)
        rd=dates[dates.searchsorted(day,side='right')-1]
        roster=rosters[rd]
        assert roster.known.max()<day
        pair=[m.q['tickers'][m.q[z][0,k]] for z in ('d1','d2')]
        if len(set(pair))!=2 or any('CASH_' in t for t in pair):continue
        outday=boundaries[boundaries>k][0]
        for j,ticker in enumerate(pair):
            t=m.q['d1' if j==0 else 'd2'][0,k];w=tape[k,t]
            if w<=1e-12:continue
            fam=families.get(ticker,ticker)
            if fam not in roster.index:continue
            other=families.get(pair[1-j],pair[1-j])
            group=roster.loc[roster.cluster.eq(roster.at[fam,'cluster'])].drop(index=fam).ticker
            bm=market.BM[name]
            peers=group.tolist()
            refs=peers or [bm]
            h=logret.iloc[loc-63:loc]
            r=h[ticker]-h[refs].mean(axis=1)
            sigma=r.std()
            if r.notna().sum()<50 or r.iloc[-21:].isna().any():continue
            # A zero residual carries neutral relative features.
            scale=max(sigma,1e-8)
            rel=-r.iloc[-21:].sum()/(np.sqrt(21)*scale)
            bend=(r.iloc[-21:-5].mean()-r.iloc[-5:].mean())/(scale*np.sqrt(1/16+1/5))
            ref_breadth=peers or roster.drop(index=fam).ticker.tolist()
            rr=last21.iloc[loc-1].reindex(ref_breadth).dropna()
            if rr.empty:continue
            breadth=(rr<0).mean()*2-1
            benchmark=''
            if peers and other in roster.index and roster.at[fam,'cluster']!=roster.at[other,'cluster']:
                feasible=adv.iloc[loc-1].reindex(peers).where(close.iloc[loc-1].reindex(peers).notna()).dropna()
                if len(feasible):
                    benchmark=feasible.rename('volume').rename_axis('ticker').reset_index().sort_values(
                        ['volume','ticker'],ascending=[False,True]).ticker.iloc[0]
            rho=np.nan
            if benchmark:
                v=h[[benchmark,pair[1-j]]].dropna()
                rho=v.iloc[:,0].corr(v.iloc[:,1]) if len(v)>=45 else np.nan
            rows.append(dict(market=name,k=k,stop=int(outday),start=day,end=m.days[outday],
                evaldate=m.days[outday+1] if outday+1<len(m.days) else pd.NaT,
                ticker=ticker,other=pair[1-j],leg=j,bench=benchmark,weight=w,
                debolezza=np.clip(rel,-3,3),decelerazione=np.clip(bend,-3,3),diffusione=breadth,
                peers=len(peers),rho=rho,reserve=m.plans.loc[:day].iloc[-1].trend_riserva))
    tab=pd.DataFrame(rows)
    for leg in (0,1):
        ids=tab.index[(tab.leg==leg)&tab.bench.ne('')&tab.rho.ge(.8)&tab.reserve.notna()]
        if len(ids):
            p=tab.loc[ids].set_index('start')[['bench','other']].set_axis(['a','b'],axis=1)
            valid=market.reserve_confirm(name,p)
            tab.loc[ids[~valid],'bench']=''
    return tab

def expand(m,tape,bars,tab):
    # Preserve the old ticker indices except the two cash columns, which stay last.
    old=m.q['tickers'];n=len(old)-2
    new=sorted(set(tab.bench.dropna())-set(old)-{''})
    q=m.q.copy()
    p=bars['open'][new];lo=bars['low'][new];cl=bars['close'][new];pc=cl.ffill().shift()
    fields={'O':p.fillna(pc).fillna(1.),'PC':pc.fillna(1.),'L':lo.fillna(pc).fillna(1.),
            'C':cl.ffill().fillna(1.),'observed':p.notna(),'low_observed':lo.notna(),
            'gap':(p/pc-1).fillna(0.),'UH':p.notna()&False,'SA':p.notna()&False}
    for key,value in fields.items():
        base=q[key]
        q[key]=np.column_stack([base[:,:n],value.loc[m.days].to_numpy(dtype=base.dtype),base[:,n:]])
    q['tickers']=np.array([*old[:n],*new,*old[n:]])
    for k in ('d1','d2'):q[k]=np.where(q[k]>=n,q[k]+len(new),q[k])
    tape=np.column_stack([tape[:,:n],np.zeros((len(tape),len(new))),tape[:,n:]])
    import dataclasses
    return dataclasses.replace(m,q=q),tape
