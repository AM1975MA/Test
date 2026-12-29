"""Quantify sensitivity to suspect zero-volume closes. Never authorize a signal."""
from raw import *
from diagnose import asof_eu, columns, indicators, roll
def run():
    require()
    panel=pd.read_parquet(P/'chart_prices.parquet')
    meta=pd.read_parquet(P/'chart_meta.parquet')
    panel=panel.merge(meta.loc[meta.src=='OLC',['rid','key','snapshot_listing']],on='rid',validate='m:1')
    panel=panel[panel.date>=pd.to_datetime(panel.snapshot_listing)]
    cal=sessions('XETR')
    x=pd.read_parquet(P/'xeta.parquet')
    for market in ['TR','EU']:
        syms=pd.read_parquet(P/(market+'_series.parquet')).index
        parts=[]
        for j in range(0,len(syms),240):
            s=syms[j:j+240]
            a=list(columns(panel[panel.key.isin(s)],cal,s))
            z=indicators(a)
            o,h,l,c,v,adj,sp,dist=a
            ref=asof_eu(cal,s,x)
            # Alternative diagnostic only: trust a zero-volume OHLC for return calculation.
            # Today's volume must still be positive. ADV is identical in both methods.
            obs=z['observed']
            allow=obs|((v==0)&(l>0)&(l<=np.minimum(o,c))&(h>=np.maximum(o,c))&np.isfinite(h))
            with np.errstate(divide='ignore',invalid='ignore'):
                ret=(c[1:]+dist[1:])/c[:-1]-1
                dif=np.abs(ret-(adj[1:]/adj[:-1]-1))
            good=allow[1:]&allow[:-1]&(dist[1:]>=0)&(sp[1:]==1)&(dif<=.0075)
            r=np.full_like(c,np.nan)
            r[1:]=np.where(good,ret,np.nan)
            relaxed=ref&z['liquid']&np.isfinite(roll(r,252))&(roll(r,21,'std')>0)
            baseline=ref&z['complete']
            assert not (baseline&~relaxed).any()
            parts.append(pd.DataFrame(dict(positive_close=(c>0).sum(1),
                      zero_with_price=((v==0)&(c>0)).sum(1),positive_valid=obs.sum(1),
                      screened=baseline.sum(1),zero_close_sensitivity=relaxed.sum(1)),index=cal))
        t=sum(parts).loc[DAY:].copy()
        t.index.name='date'
        d=pd.read_csv('results/'+market+'_daily.csv',parse_dates=['date']).set_index('date')
        pd.testing.assert_series_equal(t.screened,d.check,check_names=False,check_freq=False)
        t.to_csv('results/'+market+'_coverage.csv')
        print(market,t.loc['2023-12-01':'2023-12-07'].to_string())
        print('sensitivity medians',t.screened.median(),t.zero_close_sensitivity.median(),
              'empty',t.screened.eq(0).sum(),t.zero_close_sensitivity.eq(0).sum())
        print('from launch',t.loc['2021-12-16':].screened.eq(0).sum())
    for name in ['TR','EU','USA']:
        y=pd.read_csv('results/'+name+'_daily.csv')
        out=[]
        for col in ['liquid','complete','ref_liquid','check','cost_usable','after_clones']:
            n=y[col].eq(0)
            for _,seq in y[n].groupby((~n).cumsum()):
                out.append([col,seq.date.iloc[0],seq.date.iloc[-1],len(seq)])
        pd.DataFrame(out,columns=['metric','first','last','sessions']).to_csv('results/'+name+'_empty.csv',index=False)
if __name__=='__main__':run()
