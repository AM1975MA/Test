"""Statistiche appaiate e controlli dei segnali sui calendari dei tre panieri."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
NEW=('SCENARI','ASIMMETRIA','CONSENSO','TRAIETTORIE')
MARKETS=('USA','EU','TR')
METHOD69={'USA':'BASE','EU':'GRUPPI_GEN','TR':'ANALOGHI_GEN'}


def intervals(x):
    n=len(x)
    rng=np.random.default_rng(71001)
    starts=rng.integers(0,n,(10000,(n+5)//6))
    idx=((starts[:,:,None]+np.arange(6))%n).reshape(len(starts),-1)[:,:n]
    return np.mean(x[idx],axis=1)


def run(out):
    original=pd.read_csv(PROJECT/'u69/results/MESI.csv')
    data=pd.concat([pd.read_csv(out/f'MESI_{m}.csv.gz') for m in MARKETS],ignore_index=True)
    data['ym']=data.date.str[:7]
    sections={'TUTTO':data.date.notna(),'2020_21':data.ym<'2022','2022_23':data.ym.between('2022','2023-12'),
              '2024_26':data.ym>='2024','LUG_OTT_26':data.ym>='2026-07','U69_ATTIVO':data.periods_active,
              'AVVIO':~data.periods_active}
    for year in range(2020,2027):
        sections[str(year)]=data.ym.str.startswith(str(year))
    summary=[];blocks=[];rows_for_ci=[]
    for period,condition in sections.items():
        for (m,lag,model),frame in data[condition].groupby(['market','lag','model']):
            g=frame.sort_values('date')
            ref=data[(data.market==m)&(data.lag==lag)&(data.model=='RIF_U69')].set_index('date').loc[g.date]
            n=len(g);h=int(g.hit.sum());slots=2*n
            delta=(g.hit.to_numpy()-ref.hit.to_numpy())/2
            q=dict(period=period,market=m,model=model,lag=lag,months=n,slots=slots,needed80=int(np.ceil(.8*slots)),hit=h,
                accuracy_calendar=h/slots,optimistic_calendar=(h+g.missing.sum())/slots,
                observed=g.observed.sum(),accuracy_observed=h/g.observed.sum() if g.observed.sum() else np.nan,
                missing=g.missing.sum(),cash=(~g.active).sum(),at_least_one=int((g.hit>=1).sum()),two=int((g.hit==2).sum()),
                mean_ic=g.ic.mean(),delta_ref=delta.mean(),delta_ic=(g.ic.to_numpy()-ref.ic.to_numpy()).mean(),
                native_fallback=int(g.fallback.sum()))
            if period=='TUTTO':
                raw=intervals(g.hit.to_numpy()/2)
                q['lo'],q['hi']=np.quantile(raw,[.025,.975])
                draws=intervals(delta)
                q['delta_lo'],q['delta_hi']=np.quantile(draws,[.025,.975])
                if lag==0 and model in NEW:
                    se=draws.std(ddof=1)
                    blocks.append(np.abs(draws-delta.mean())/se if se>1e-14 else np.zeros(len(draws)))
                    rows_for_ci.append((q,se))
            summary.append(q)
    crit=np.quantile(np.max(blocks,axis=0),.95)
    assert len(rows_for_ci)==12
    for q,se in rows_for_ci:
        q['sim_delta_lo']=q['delta_ref']-crit*se;q['sim_delta_hi']=q['delta_ref']+crit*se
    pd.DataFrame(summary).to_csv(out/'SINTESI.csv',index=False,float_format='%.10g')
    upper=pd.concat([pd.read_csv(out/f'ORACOLO_{m}.csv.gz') for m in MARKETS])
    upper.groupby(['market','top','optimistic']).agg(months=('date','size'),maxhit=('maxhit','sum')).reset_index().to_csv(out/'LIMITI_ROSA.csv',index=False)
    assert (data.signal<data.date).all() and (data.last_label<data.cutoff).all() and (data.tree_last_label<data.cutoff).all()
    active=data[data.active]
    assert (active.cluster_a!=active.cluster_b).all() and (active.cluster_b>=0).all() and (active.cluster_a>=0).all()
    assert (active.family_a!=active.family_b).all() and (active.a!=active.b).all()
    np.testing.assert_array_equal(data.hit,data[['pct_a','pct_b']].ge(.75).sum(axis=1))
    checked=0;dates_checked=0;distinct_sources={}
    for m in MARKETS:
        prior=original[original.market==m]
        with np.load(out/f'RANK_{m}.npz') as scores:
            assert len(scores['dates'])==82
            for key,method in [('RIF_BASE','BASE'),('RIF_U69',METHOD69[m]),('PERIODI_U69','ANALOGHI_GEN')]:
                ours=data[(data.market==m)&(data.model==key)&(data.ym>='2024')].set_index(['date','lag']).sort_index()
                old=prior[prior.model==method].set_index(['date','lag']).sort_index()
                assert ours.index.equals(old.index) and (ours.a==old.A).all() and (ours.b==old.B).all()
                np.testing.assert_array_equal(ours.hit,old.hit)
                np.testing.assert_allclose(ours.ic,old.ic,atol=1.e-9)
                checked+=len(ours)
                with np.load(PROJECT/f'u69/results/RANGHI_{m}.npz') as z:
                    aligned=pd.Index(scores['dates']).get_indexer(z['dates'])
                    assert min(aligned)>=0
                    np.testing.assert_array_equal(scores[key][aligned],z[method])
        preds=pd.read_csv(out/f'PRECEDENTI_{m}.csv.gz')
        caps=data[(data.market==m)&(data.lag==0)&(data.model=='SCENARI')].set_index('date').cutoff
        for row in preds.itertuples():
            starts=row.starts.split('|') if row.n else []
            ends=row.ends.split('|') if row.n else []
            assert len(ends)==len(starts)==row.n and len(set(starts))==row.n
            assert all(s<e<caps.loc[row.date] for s,e in zip(starts,ends,strict=True))
            if row.model=='TRAIETTORIE':
                ordered=sorted(zip(starts,ends,strict=True))
                assert all(a[1]<=b[0] for a,b in zip(ordered,ordered[1:]))
            dates_checked+=len(ends)
        distinct_sources[m]={'mesi_maturati_periodi_u69':int(data[(data.market==m)&(data.model=='PERIODI_U69')&(data.lag==0)].periods_active.sum()),
                             'prima_decisione_con_periodi_u69':str(data[(data.market==m)&data.periods_active].date.min())}
    qa=dict(rows=len(data),decisions_without_lag=len(data)//2,hits_verified=checked,
        checked_analogue_endpoints=dates_checked,coverage=distinct_sources,repeat_clusters=0)
    (out/'QA.json').write_text(json.dumps(qa,indent=2)+'\n')
    print(qa)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',default=HERE/'results',type=Path)
    run(cli.parse_args().out)
