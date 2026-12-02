"""Correlazione per mese a 1 e 3 mesi, al netto di rango, momentum e volatilità disponibili."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from valuta import OUT, block_means

def run(quotes):
    signals=pd.read_csv(OUT/'SEGNALI.csv',parse_dates=['date'])
    scored=pd.read_csv(OUT/'PUNTEGGI.csv.gz',parse_dates=['date'])
    observations=[];summary=[]
    for market,universe in scored.groupby('market'):
        with np.load(quotes/(market+'.npz')) as bars:
            days=pd.DatetimeIndex(bars['dates'])
            op=pd.DataFrame(bars['op'],index=days,columns=bars['names'])
            cl=pd.DataFrame(bars['cl'],index=days,columns=bars['names'])
        forms=pd.Index(signals[signals.market==market].date.unique()).sort_values()
        returns=cl.pct_change(fill_method=None)
        for (day,method),rows in universe.groupby(['date','method']):
            rank=rows.sort_values(['rank','ticker']).drop_duplicates('family').set_index('ticker')
            ids=rank.index; i=days.get_loc(day)-1; j=forms.get_loc(day)
            if i<126:continue
            inputs=pd.DataFrame({'rank':rank['rank'],'flow':rank.pressure})
            for k in (21,63,126):
                inputs[str(k)]=cl.loc[days[i],ids]/cl.loc[days[i-k],ids]-1
            inputs['vol']=returns.iloc[i-62:i+1][ids].std().where(returns.iloc[i-62:i+1][ids].count()>=50)
            f=inputs.replace([np.inf,-np.inf],np.nan).dropna()
            if len(f)<10:continue
            x=f.drop(columns='flow').rank(pct=True)
            x=np.column_stack([np.ones(len(f)),x])
            if np.linalg.matrix_rank(x)<x.shape[1]:continue
            raw=f.flow.rank(pct=True).to_numpy()
            residual=raw-x@np.linalg.lstsq(x,raw,rcond=None)[0]
            for horizon in [1,3]:
                if j+horizon>=len(forms):continue
                y=op.loc[forms[j+horizon],f.index]/op.loc[day,f.index]-1
                if y.isna().any() or y.nunique()<2 or np.std(residual)<1.e-10:continue
                yrank=y.rank(pct=True).to_numpy()
                yres=yrank-x@np.linalg.lstsq(x,yrank,rcond=None)[0]
                if np.std(yres)<1.e-10:continue
                observations.append(dict(market=market,method=method,date=day,horizon=horizon,n=len(f),
                                   raw_ic=np.corrcoef(raw,yrank)[0,1],partial_ic=np.corrcoef(residual,yres)[0,1]))
    obs=pd.DataFrame(observations)
    for (m,method,h),g in obs.groupby(['market','method','horizon']):
        dates=signals[signals.market==m].date.drop_duplicates().sort_values().iloc[:-h]
        d=g.set_index('date').reindex(dates)
        draws=block_means(d.partial_ic)
        lo,hi=np.quantile(draws,[.025,.975]) if len(draws) else (np.nan,np.nan)
        est=d.partial_ic.mean()
        pv=(1+np.sum(abs(draws-est)>=abs(est)))/(1+len(draws)) if len(draws) else np.nan
        summary.append(dict(market=m,method=method,horizon=h,months=d.partial_ic.notna().sum(),
                            ic=d.raw_ic.mean(),partial_ic=d.partial_ic.mean(),lo=lo,hi=hi,p_bootstrap=pv))
    obs.to_csv(OUT/'IC_MENSILE.csv',index=False)
    table=pd.DataFrame(summary)
    for label,mask in [('p_holm_tutti',table.p_bootstrap.notna()),('p_holm_primari',table.method.eq('EMITTENTE_M2') & table.p_bootstrap.notna())]:
        ordered=table.loc[mask,'p_bootstrap'].sort_values()
        table.loc[ordered.index,label]=np.minimum(1,np.maximum.accumulate(ordered.to_numpy()*np.arange(len(ordered),0,-1)))
    table.to_csv(OUT/'IC_INCREMENTALE.csv',index=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('quote_cache',type=Path);a=p.parse_args();run(a.quote_cache)
