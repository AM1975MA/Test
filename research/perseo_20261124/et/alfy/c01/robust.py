"""Stress of reliance on repaired quotes using only the two delivered Parquets.
Exclude entire windows that touch specified sources. No re-trading, no imputation.
"""
import numpy as np
import pandas as pd
from pathlib import Path
from src.universe import winners

def run():
    p=Path('private')
    out=Path('results')
    z=pd.read_parquet(p/'XETRA.parquet',columns=['date','isin','tr','adv21','ready','ret_research','source_code'])
    q=pd.read_parquet(p/'alerts.parquet')
    cal=pd.read_csv(out/'TR_days.csv',parse_dates=['date']).set_index('date')
    # Align to exchange sessions, retaining pre-2020 observations.
    import exchange_calendars as ec
    dates=ec.get_calendar('XETR').sessions_in_range('2019-01-01','2026-11-02')
    assert dates[dates>=cal.index.min()].equals(cal.index)
    z=z[z.tr]
    keys=pd.Index(sorted(z['isin'].unique()))
    i=dates.get_indexer(z.date)
    j=keys.get_indexer(z['isin'])
    assert (i>=0).all() and (j>=0).all()
    def mat(field,default,dtype):
        a=np.full((len(dates),len(keys)),default,dtype=dtype)
        a[i,j]=z[field]
        return a
    ready=mat('ready',False,bool)
    ret=mat('ret_research',np.nan,float)
    adv=mat('adv21',np.nan,float)
    source=mat('source_code',0,np.int8)
    x=dates.get_indexer(q.signal)
    y=keys.get_indexer(q['isin'])
    valid=(x>=0)&(y>=0)
    assert np.array_equal(valid&ready[x,y],q.valid_history)
    rows=[]
    masks={}
    for label,excluded in [('complete',[]),('no_6_7',[6,7]),('dual_only',[1,3,6,7]),('no_repair',[1,2,3,5,6,7])]:
        a=np.isin(source,excluded)
        c=np.cumsum(a,axis=0,dtype=np.int32)
        def untouched(n):
            s=c.copy()
            s[n:]-=c[:-n]
            return s==0
        # The test accepts an ADV or a 252-return window only if no component depends on an excluded quote.
        liquid=valid&q.adv_volume_pass.to_numpy()&untouched(21)[x,y]
        use=ready&untouched(253)
        masks[label]=use[i,j]
        count=np.zeros(len(dates),int)
        for t in np.flatnonzero(use.any(1)&(dates>=cal.index.min())):
            count[t]=len(winners(ret[t-62:t+1],adv[t],use[t],keys.to_numpy())[0])
        daily=pd.Series(count,index=dates).loc[cal.index]
        gap=daily.loc['2023-12-04':'2024-10-01']
        assert len(gap)==211
        if not excluded: np.testing.assert_array_equal(daily,cal.after_clones)
        rows.append(dict(scenario=label,n_liquid_948=liquid.sum(),n_ready_948=(valid&use[x,y]).sum(),
            median_post_clone=daily.median(),empty=(daily==0).sum(),empty_within_211=(gap==0).sum(),
            min_211=gap.min(),median_211=gap.median()))
    flags=z.loc[z.ready,['date','isin']].copy()
    for key,m in masks.items():flags[key]=m[z.ready.to_numpy()]
    flags.to_parquet(p/'TR_ready_windows.parquet',index=False,compression='zstd')
    print(pd.DataFrame(rows))
    pd.DataFrame(rows).to_csv(out/'TR_stress.csv',index=False)
if __name__=='__main__':run()
