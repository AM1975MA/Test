"""Confronti appaiati per calendario. I rendimenti futuri sono letti solo in questa fase."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent
OUT=HERE/'risultati'

def block_means(series):
    a=series.to_numpy(dtype=float)
    if np.isfinite(a).sum()<12:return np.empty(0)
    rng=np.random.default_rng(8801)
    n=len(a)
    ix=(rng.integers(0,n,(5000,(n+5)//6))[:,:,None]+np.arange(6))%n
    draws=a[ix.reshape(5000,-1)[:,:n]]
    valid=np.isfinite(draws).any(axis=1)
    return np.nanmean(draws[valid],axis=1)

def ci(series):
    draws=block_means(series)
    return np.quantile(draws,[.025,.975]) if len(draws) else (np.nan,np.nan)

def evaluate(cache):
    sig=pd.read_csv(OUT/'SEGNALI.csv',parse_dates=['date'])
    score=pd.read_csv(OUT/'PUNTEGGI.csv.gz',parse_dates=['date'])
    measures=[]
    for m,g in score.groupby('market'):
        with np.load(cache/(m+'.npz')) as raw:
            op=pd.DataFrame(raw['op'],index=pd.DatetimeIndex(raw['dates']),columns=raw['names'])
        dates=sig[sig.market==m].date.drop_duplicates().sort_values().tolist()
        targets={d:(op.loc[nxt]/op.loc[d]-1) for d,nxt in zip(dates,dates[1:])}
        for (day,method),rows in g.groupby(['date','method']):
            if day not in targets:continue
            all_rows=rows.sort_values(['rank','ticker']).drop_duplicates('family')
            r=all_rows.assign(ret=all_rows.ticker.map(targets[day])).dropna(subset=['ret'])
            h=r[r.high];other=r[~r.high]
            # Require observable returns for every scored family to avoid survivor selection.
            valid=len(r)==len(all_rows) and len(h)>0 and len(other)>0
            rho=r.pressure.corr(r.ret,method='spearman') if valid and r.pressure.nunique()>1 else np.nan
            spread=h.ret.mean()-other.ret.mean() if valid else np.nan
            measures.append(dict(market=m,date=day,method=method,scored=len(all_rows),returns=len(r),high=len(h),rho=rho,spread=spread))
    diag=pd.DataFrame(measures)
    diag.to_csv(OUT/'DIAGNOSI_MENSILE.csv',index=False)
    summary=[]
    for (m,method),g in sig.groupby(['market','method']):
        d=diag[(diag.market==m)&(diag.method==method)].set_index('date').reindex(g.date.sort_values().iloc[:-1])
        lo,hi=ci(d.spread)
        summary.append(dict(market=m,method=method,cycles=len(g)-1,coverage_b=int(g.covered.sum()),n_b=int(g.b.notna().sum()),high=int(g.high.sum()),median_families=g.n.median(),
                            months_tested=d.spread.notna().sum(),rho=d.rho.mean(),high_minus_others=d.spread.mean(),lower=lo,upper=hi))
    pd.DataFrame(summary).to_csv(OUT/'DIAGNOSI.csv',index=False)
    nav=pd.read_csv(OUT/'NAV.csv.gz',parse_dates=['date'])
    decisions=pd.read_csv(OUT/'DECISIONI.csv',parse_dates=['date'])
    output=[];eps=[]
    for m,g in nav.groupby('market'):
        w=g.pivot(index='date',columns='method',values='nav').sort_index()
        assert w.notna().all().all() and w.index.is_unique
        rotation=sig[sig.market==m].date.drop_duplicates().sort_values()
        next_day=dict(zip(rotation,rotation.iloc[1:].tolist()+[w.index[-1]]))
        rr=w.loc[rotation].pct_change().iloc[1:]
        yrs=(w.index[-1]-w.index[0]).days/365.2425
        cg=(w.iloc[-1]/w.iloc[0])**(1/yrs)-1
        dd=(w/w.cummax()-1).min()
        for method in w.columns:
            events=decisions[(decisions.market==m)&(decisions.method==method)&(decisions.status=='veto')]
            lo,hi=ci(rr[method]-rr.U75)
            for ev in events.itertuples():
                start=ev.date;end=next_day[start];r=w.loc[end]/w.loc[start]-1
                eps.append(dict(market=m,method=method,date=start,end=end,proposed=ev.b,retained=ev.selected,net_strategy=r[method],net_base=r.U75,difference=r[method]-r.U75))
            output.append(dict(market=m,method=method,start=w.index[0],end=w.index[-1],vetos=len(events),cagr=cg[method],maxdd=dd[method],delta_cagr=cg[method]-cg.U75,dd_recovered=dd[method]-dd.U75,
                               mean_monthly_delta=(rr[method]-rr.U75).mean(),lo_monthly=lo,hi_monthly=hi))
    pd.DataFrame(output).to_csv(OUT/'SINTESI.csv',index=False)
    pd.DataFrame(eps,columns=['market','method','date','end','proposed','retained','net_strategy','net_base','difference']).to_csv(OUT/'EPISODI.csv',index=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('quote_cache',type=Path);a=p.parse_args();evaluate(a.quote_cache)
