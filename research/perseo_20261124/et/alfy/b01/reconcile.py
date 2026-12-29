"""Compare unadjusted quote fields, never apply legacy corrections to the new data."""
from raw import *

def main():
    require()
    m=pd.read_parquet(P/'chart_meta.parquet')
    y=pd.read_parquet(P/'chart_prices.parquet')
    z=archive('Perseo_EQ17')
    corrections=pd.read_csv(z.open('controlli/rettifiche.csv'),parse_dates=['data','dopo'])
    corrections=corrections[corrections.data.between(DAY,END)&(corrections.dopo>corrections.data)]
    w=pd.read_csv(archive('Perseo_W17').open('W17/privato/universo.csv'))
    eu=m[m.src.eq('OLC')&m.snapshot_status.isin(['ADMITTED','INSUFFICIENT_OBSERVED_HISTORY'])]
    eu=y.merge(eu[['rid','key','snapshot_listing']],on='rid',validate='m:1')
    eu=eu[eu.date>=pd.to_datetime(eu.snapshot_listing)]
    rawus=pd.read_parquet(P/'us_sources.parquet')
    rawus=rawus.loc[~rawus.dup].rename(columns={'symbol':'key'})
    us=pd.concat([rawus,y.merge(m[m.src=='W18_USA'][['rid','key','src']],on='rid',validate='m:1')])
    res=[]
    for market in ['TR','USA','EU']:
        daily=pd.read_csv('results/'+market+'_daily.csv',parse_dates=['date'])
        summary=pd.read_parquet(P/(market+'_series.parquet'))
        src=us[us.src==us.key.map(summary.source)] if market=='USA' else eu[eu.key.isin(summary.index)]
        cal=sessions('XNYS' if market=='USA' else 'XETR')
        ids=summary.index
        u=src[src.date.isin(cal)&src.date.ge(DAY)].copy()
        geom=(u.low>0)&(u.low<=u.open)&(u.low<=u.close)&(u.high>=u.open)&(u.high>=u.close)
        prices=u[FIELDS[:4]].gt(0).all(axis=1)
        close=u.pivot(index='date',columns='key',values='close').reindex(index=daily.date,columns=ids).to_numpy()
        valid=np.isfinite(close)&(close>0)
        gap=(~valid&np.maximum.accumulate(valid,0)&np.maximum.accumulate(valid[::-1],0)[::-1])
        with np.errstate(divide='ignore',invalid='ignore'):
            jumps=(valid[1:]&valid[:-1]&(abs(close[1:]/close[:-1]-1)>.25))
        old=w.loc[w.market==market,'ticker' if market=='USA' else 'isin']
        fixes=corrections[corrections.area==market].copy()
        fixes['key']=fixes.codice if market=='USA' else fixes['isin']
        lookup=fixes[['data','key','c','v','symbol']].merge(u[['date','key','close','volume']],how='left',
               left_on=['data','key'],right_on=['date','key'],validate='m:1')
        comparable=lookup.close.gt(0)&lookup.volume.gt(0)&lookup.c.gt(0)
        # Compare pre-scaling c as filed in the legacy correction table, never the TR total-return close.
        diff=comparable&(abs(lookup.close/lookup.c-1)>.0001)
        res.append(dict(universe=market,legacy_keys=old.nunique(),overlap=len(set(old)&set(ids)),
           new_keys=len(set(ids)-set(old)),corrections_with_later_anchor=len(fixes),
           comparable_positive_volume=int(comparable.sum()),different_close_1bp=int(diff.sum()),
           positive_ohlc_bad_range=int((prices&~geom).sum()),volume_zero=int((u.volume==0).sum()),
           no_open_positive_close=int((~u.open.gt(0)&u.close.gt(0)).sum()),
           missing_inside=int(gap.sum()),raw_jump25=int(jumps.sum()),calendar_days=len(daily),
           min_check=int(daily.check.min()),min_after_clones=int(daily.after_clones.min()),
           zero_check_days=int(daily.check.eq(0).sum()),median_with_spread=float(daily.cost_usable.median())))
        assert int(valid.sum())>=int(summary.observed.sum())
    r=pd.DataFrame(res)
    r.to_csv('results/reconciliation.csv',index=False)
    print(r.to_string(index=False))
if __name__=='__main__':main()
