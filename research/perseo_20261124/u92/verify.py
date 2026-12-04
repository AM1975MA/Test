"""Prefix replay, held-out contribution of each frozen column, coverage and arithmetic checks."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from bars import MARKETS,metadata
from features import BASE,ALL,BLOCKS,features
from retrain import OUT,make_predictions,evaluate
from evidence import intervals,decisions


def verify(cache):
    saved=pd.read_csv(OUT/'previsioni_distinte.csv.gz',parse_dates=['date'])
    short=json.loads((OUT/'freeze_distinte.json').read_text())['selected']
    models={'full':BASE+short,**{'solo_'+k:BASE+[k] for k in short},
            **{'senza_'+k:BASE+[x for x in short if x!=k] for k in short},'base':BASE}
    summaries=[]; attr=[];coverage=[]; missing=[]; changes=[]
    for market in MARKETS:
        cat=metadata(market)
        allrows=pd.read_pickle(cache/(market+'.pkl'))
        pre=pd.read_pickle(cache/(market+'_prefix.pkl'))
        ix=['date','ticker']
        left=allrows[allrows.date.le('2024-06-14')].set_index(ix).sort_index()
        right=pre.set_index(ix).sort_index()
        pd.testing.assert_frame_equal(left[['known','monthly','family','cluster_id',*ALL]],right[['known','monthly','family','cluster_id',*ALL]],check_exact=True)
        mature=right.end.notna()
        pd.testing.assert_frame_equal(left.loc[mature,['end','target','y']],right.loc[mature,['end','target','y']],check_exact=True)
        pp,_=make_predictions(market,pre,{'selezionato':BASE+short},[2024],True)
        s=saved[saved.market.eq(market)&saved.date.le('2024-06-14')].merge(pp,on=ix,validate='one_to_one')
        assert len(s)==len(pp)
        assert np.allclose(s.distinto,s.selezionato,atol=6e-8,rtol=0)
        assert np.allclose(s.ET_distinto,s.ET_selezionato,atol=6e-8,rtol=0)
        with np.load(cache/(market+'.npz')) as bars:
            names=bars['names']
            for t,ok in zip(names,np.isfinite(bars['open']).any(axis=0)):
                if not ok:
                    missing.append({'market':market,'ticker':t,'symbol':cat.at[t,'symbol']})
            fields=[bars[k] for k in ('close','open','high','low','volume')]
            errors=[]
            with np.errstate(all='ignore'):
                for i in [len(fields[0])//2,len(fields[0])-20]:
                    fs=features(*(a[i-127:i] for a in fields))
                    for h in [21,63]:
                        expected=(h-1)*fs['vol_'+str(h)]**2/252+np.log1p(fs['ret_'+str(h)])**2/h
                        errors.append((expected-fs['energy_'+str(h)]).abs().max())
            assert np.nanmax(errors)<1e-10
        summaries.append(dict(market=market,prefix_feature_rows=len(right),prefix_mature_labels=mature.sum(),prefix_scores=len(s),
                              max_abs_score_error=np.abs(s.distinto-s.selezionato).max(),energy_identity_max_error=np.max(errors)))
        p,_=make_predictions(market,allrows,models,range(2024,2027))
        diag=evaluate(p,market,list(models),False)
        diag=diag[diag.end.notna()]
        for k in short:
            for contrast,(a,b) in {'aggiunta':('solo_'+k,'base'),'rimozione':('full','senza_'+k)}.items():
                j=diag[diag.model.eq(a)].merge(diag[diag.model.eq(b)],on='date',suffixes=('','_ref'))
                changes.append(dict(market=market,feature=k,contrast=contrast,changed=(j.apply(lambda r:{r.a,r.b}!={r.a_ref,r.b_ref},axis=1)).sum(),cycles=len(j)))
                for met in ['ic','hit','recall','decile']:
                    attr.extend(dict(month=r.date.to_period('M'),market=market,feature=k,metric=met,contrast=contrast,delta=getattr(r,met)-getattr(r,met+'_ref')) for r in j.itertuples())
        monthly=allrows[allrows.monthly & allrows.date.dt.year.ge(2020)]
        dd=monthly.groupby('date').agg(families=('ticker','size'),outcomes=('y','count'),end=('end','first'))
        for phase,g in [('2020-2026',dd[dd.end.notna()]),('2024-2026',dd[dd.end.notna()&dd.index.to_series().dt.year.ge(2024)])]:
            coverage.append(dict(market=market,phase=phase,catalog=len(cat),months=len(g),min_families=g.families.min(),
                                 median_families=g.families.median(),max_families=g.families.max(),
                                 available_outcomes=g.outcomes.sum(),eligible=g.families.sum()))
        dec=decisions().query("market==@market and model in ['base','distinto','ET_distinto']")
        for label,g in dec.groupby('model'):
            scored=p[['date','ticker','family','cluster_id']]
            j=g[g.date.dt.year.ge(2024)&g.a.notna()].merge(scored.rename(columns={'ticker':'a'}),on=['date','a'],validate='one_to_one')
            j=j.merge(scored.rename(columns={'ticker':'b'}),on=['date','b'],suffixes=('_a','_b'),validate='one_to_one')
            assert len(j)==len(g[g.date.dt.year.ge(2024)&g.a.notna()])
            assert (j.family_a!=j.family_b).all() and (j.cluster_id_a!=j.cluster_id_b).all()
            assert set(j.a)|set(j.b)<=set(cat.index)
    att=pd.DataFrame(attr)
    intervals(att,['market','feature','contrast','metric']).to_csv(OUT/'contributo_singole.csv',index=False)
    pd.DataFrame(changes).to_csv(OUT/'cambi_singole.csv',index=False)
    pd.DataFrame(summaries).to_csv(OUT/'verifica.csv',index=False)
    pd.DataFrame(coverage).to_csv(OUT/'copertura.csv',index=False)
    pd.DataFrame(missing).to_csv(OUT/'senza_aperture.csv',index=False)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    verify(parser.parse_args().cache)
