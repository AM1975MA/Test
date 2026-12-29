from ingest import *
from diagnose import asof_eu
def with_delta(d,ids,weekly,updates):
    ref=asof_eu(d,ids,weekly)
    cal=weekly.snapshot.unique()
    cal=pd.DatetimeIndex(cal).sort_values()
    prior=cal.searchsorted(d,side='left')-1
    dated=cal[prior.clip(0)]
    evidence=pd.read_csv(R/'delta_dates.csv',parse_dates=['publication'])
    catalog=json.loads((W/'dltidx').read_bytes())['response']
    if catalog['numFound']!=len(catalog['docs']):raise ValueError('incomplete')
    pub=pd.to_datetime([s['publication_date'][:10] for s in catalog['docs']])
    for start in dated[(prior>=0)&((d-dated).days>7)].unique():
        # Require a full starting state, all published delta files up to the cutoff
        # and a recent update. An ISIN touched in a delta is conservatively excluded.
        base=weekly[weekly.snapshot.eq(start)&weekly.observed_active]
        for j in np.flatnonzero((dated==start)&((d-dated).days>7)):
            cutoff=d[j]
            prev=pub[(pub>start)&(pub<cutoff)]
            counts=evidence[(evidence.publication>start)&(evidence.publication<cutoff)]
            if not len(prev) or len(prev)!=counts.files.sum() or (cutoff-prev.max()).days>7:continue
            if (cutoff-start).days>14:continue
            changed=updates[(updates.publication>start)&(updates.publication<cutoff)]['isin']
            live=base.loc[base.termination.isna()|(base.termination>cutoff),'isin']
            ref[j]=ids.isin(live)&~ids.isin(changed)
    return ref
