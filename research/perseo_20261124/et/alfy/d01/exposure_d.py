"""Diagnostic only. A 21-session threshold does not prove security identity or market membership."""
from pathlib import Path
import numpy as np,pandas as pd,exchange_calendars as ec,json
P=Path('private')
def exposure():
    a=pd.read_parquet(P/'USA_exit_history.parquet').sort_values(['SERIES_ID','date']).reset_index(drop=True)
    t=pd.read_csv(P/'USA_899.csv',keep_default_na=False,na_values=[''],parse_dates=['month','day'])
    d=ec.get_calendar('XNYS').sessions_in_range('2019-01-01','2026-11-02')
    a['sid']=d.get_indexer(a.date)
    assert a.sid.ge(0).all() and not a.duplicated(['SERIES_ID','sid']).any()
    a['value']=a.close*a.volume
    g=a.groupby('SERIES_ID',sort=False)
    ok=g.sid.diff(20).eq(20)
    a['adv']=g.value.rolling(21,min_periods=21).mean().droplevel(0).where(ok)
    a['history']=g.sid.diff(252).eq(252)
    b=a.merge(t[['SERIES_ID','month','day','month_conflict']],on='SERIES_ID',validate='m:1')
    # Exclude the entire cessation month and any later record from this diagnostic.
    b=b[b.date.ge('2020-01-02')&b.date.lt(b.month)&~b.month_conflict].copy()
    b['liquid']=b.adv.ge(1000000)
    b['long_history']=b.liquid&b.history
    z=b.groupby('SERIES_ID').agg(windows=('adv','count'),liquid_days=('liquid','sum'),long_days=('long_history','sum'))
    t=t.join(z,on='SERIES_ID')
    for k in ['windows','liquid_days','long_days']:t[k]=t[k].fillna(0).astype(int)
    t['outside']=~t.in_previous_catalogue&t.days.notna()
    t['unpriced']=t.evidenced_last_price.isna()
    t['priority']=t.unpriced&t.long_days.gt(0)&~t.review_identity
    t.sort_values(['priority','long_days','liquid_days','SERIES_ID'],ascending=[False,False,False,True]).to_csv(P/'USA_exit_priority.csv',index=False)
    out={}
    for m,sub in [('all',t),('outside',t[t.outside]),('unpriced',t[t.unpriced]),('outside_unpriced',t[t.outside&t.unpriced])]:
        out[m]={k:int(sub[k].gt(0).sum()) for k in ['windows','liquid_days','long_days']}
        out[m]['n']=len(sub)
    out['identity_review']={'later_reports':int(t.later_report.sum()),'priority_after_review':int(t.priority.sum()),'long_later':int((t.later_report&t.long_days.gt(0)).sum())}
    x=pd.read_parquet(P/'XETRA_events.parquet')
    for m,s in [('EU',x),('TR',x[x.tr])]:
        out[m]=dict(gap_and_liquid=int((s.unknown&s.liquid).sum()),gap_and_ready=int((s.unknown&s.ready).sum()),jump_and_liquid=int((s.jump&s.liquid).sum()),anomaly_and_liquid=int((s.anomaly&s.liquid).sum()))
    Path('results/exposure.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':exposure()
