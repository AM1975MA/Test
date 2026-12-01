"""Paired local-only attribution against the exact USA/TR parent used in each replay."""
from pathlib import Path
import numpy as np
import pandas as pd
from filtri import HERE,save
from valuta import WORK,OUT,indices,read,make_zip


def summarize():
    rows=[]; forecasts=[]; checks=[]
    for parent,market in [('U76','EU'),('U76','TR'),('COMPACT125','TR')]:
        local=WORK/'attribution'/parent/market
        base=HERE.parent/'u76/results'/market if parent=='U76' else Path('work78/accounts')/parent/market
        audit=read(local/'VERIFICA.csv').set_index('bps')
        pred=read(local/'PUNTEGGI_LOCALI.csv.gz')
        base_nav=read(base/'NAV.csv.gz')
        new_nav=read(local/'NAV.csv.gz')
        with np.load(Path('work76')/f'{market}_quotes.npz') as data:
            op=pd.DataFrame(data['O'],index=pd.DatetimeIndex(data['dates']),columns=data['names'])
        days=sorted(pred.day.unique())
        for day,mature in zip(days,days[1:]):
            g=pred[pred.day==day].set_index('ticker')
            y=(op.loc[mature,g.index]/op.loc[day,g.index]-1).dropna()
            if len(y)!=10:
                continue
            best=set(y.nlargest(2).index)
            old=set(g.native.nlargest(2).index);new=set(g.applied.nlargest(2).index)
            forecasts.append(dict(parent=parent,market=market,day=day,
                                  top2_parent=len(best&old)/2,top2_filter=len(best&new)/2))
        for fee in (15,30):
            plan=read(local/f'PIANI_{fee}.csv')
            ref=read(base/f'PIANI_{fee}.csv')
            pd.testing.assert_frame_equal(plan[['date','us_a','us_b']],ref[['date','us_a','us_b']])
            checks.append(dict(parent=parent,market=market,bps=fee,matched_us_plans=len(plan),
                               buys=audit.at[fee,'buys'],max_nav_error=audit.at[fee,'max_nav_error']))
            a,b=[n.query("method=='U76' and bps==@fee").set_index('date').nav for n in (new_nav,base_nav)]
            assert a.index.equals(b.index)
            a.index=pd.to_datetime(a.index);b.index=pd.to_datetime(b.index)
            for tag,start in [('INTERO','2020-01-02'),('RECENTE','2026-07-01')]:
                s=a.loc[start:];r=b.loc[start:]
                dates=list(s.groupby(s.index.to_period('M')).head(1).index)+[s.index[-1]]
                x=np.diff(np.log(s.loc[dates]));y=np.diff(np.log(r.loc[dates]))
                factor=365.25/(dates[-1]-dates[0]).days
                ann=lambda v:np.expm1(v*factor)
                delta=x-y
                if tag=='INTERO':
                    ix=indices(len(x))
                    lo,hi=np.quantile(ann(x[ix].sum(1))-ann(y[ix].sum(1)),[.025,.975])
                else:
                    lo=hi=np.nan
                rows.append(dict(parent=parent,market=market,bps=fee,period=tag,cagr_parent=ann(y.sum()),
                                 cagr=ann(x.sum()),delta=ann(x.sum())-ann(y.sum()),low=lo,high=hi,
                                 without_best=ann(x.sum()-delta.max())-ann(y.sum()),
                                 best_period=dates[delta.argmax()],positive_10bps=(delta>.001).sum(),
                                 negative_10bps=(delta<-.001).sum(),total_parent=r.iloc[-1]/r.iloc[0]-1,
                                 total=s.iloc[-1]/s.iloc[0]-1,maxdd_parent=(r/r.cummax()-1).min(),
                                 maxdd=(s/s.cummax()-1).min()))
        files={f:local/f for f in ('PUNTEGGI_LOCALI.csv.gz','ORDINI.csv.gz','NAV.csv.gz','PIANI_15.csv','PIANI_30.csv','VERIFICA.csv')}
        make_zip(OUT/f'LOCALE_{parent}_{market}.zip',files)
    save(pd.DataFrame(rows),OUT/'ATTRIBUZIONE_LOCALE.csv')
    save(pd.DataFrame(forecasts),OUT/'FORECAST_LOCALE.csv')
    save(pd.DataFrame(checks),OUT/'CONTROLLI_LOCALI.csv')


if __name__=='__main__':
    summarize()
