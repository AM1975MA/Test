"""Verifica indipendente delle chiavi di stima annue e delle scadenze delle etichette."""
import pandas as pd,numpy as np,hashlib,json,sys
from pathlib import Path
src=Path('u19/data')
dst=Path('tmp19')
features=json.loads((src/'FEATURES.json').read_text())
rows=[]
keys=['signal_date','ticker']
for model in ['EU','USA','NDCG']:
    compact=model=='NDCG'
    use=features['RETURN' if compact else 'HYBRID']
    assert len(set(use))==(125 if compact else 42)
    assert not any(token in x for x in use for token in ['fwd','target','exit','entry','next','future','lead'])
    name='USA_COMPACT' if compact else model+'_HYBRID'
    x=pd.read_pickle(src/(name+'.pkl')).sort_values(keys)
    assert set(use)<=set(x.columns)
    if compact:x=x.loc[x.eligible]
    assert not x.duplicated(keys).any() and (x.source_date<=x.signal_date).all()
    horizons=[21] if compact else [21,42,63]
    cols=['exit_date_'+str(h) for h in horizons]
    ret=['fwd_ret_'+str(h) for h in horizons]
    if not compact:ret.extend(['target_rank_'+str(h) for h in horizons])
    x=x.assign(mature=x[cols].max(axis=1),valid=x[cols].notna().all(axis=1)&np.isfinite(x[ret]).all(axis=1))
    g=x.loc[x.valid]
    assert (g.signal_date<g.entry_date).all() and (g[cols].gt(g.entry_date,axis=0)).all(axis=None)
    if not compact:
        good=x.groupby('signal_date').valid.min()
        g=g[g.signal_date.isin(good[good].index)].copy()
        g['mature']=g.groupby('signal_date').mature.transform('max')
    for year in range(2019,2026 if model=='EU' else 2027):
        path=dst/f'rank{model}{year}.json'
        if not path.exists() and 'partial' in sys.argv:continue
        source=json.loads(path.read_text())
        fit=g.loc[g.mature.dt.year<year]
        if compact:
            keep=fit.signal_date.value_counts()
            fit=fit[fit.signal_date.isin(keep[keep>=2].index)]
        pred=pd.read_pickle(path.with_suffix(''))
        cut=pd.Timestamp(year,1,1)
        assert not pred.duplicated(keys).any()
        assert fit.mature.max()<cut<=pred.signal_date.min()
        assert (pred.signal_date.dt.year==year).all()
        sha=hashlib.sha256(fit[keys].to_csv(index=False).encode()).hexdigest()
        assert sha==source['campione'] and len(fit)==source['righe']
        assert pd.Timestamp(source['ultima_uscita'])==fit.mature.max()
        if model!='EU' and year==2026:
            ext=pd.read_pickle(dst/('rank_extc' if compact else 'rank_exth'))
            assert (ext.source_date<=ext.signal_date).all()
            assert len(ext)==447 and ext.signal_date.nunique()==3
        rows.append([model,year,len(fit),fit.signal_date.max(),fit.mature.max(),cut,pred.signal_date.min(),pred.signal_date.max(),len(pred),sha])
print('Ristime verificate',len(rows))
if 'partial' not in sys.argv:
    assert len(rows)==23
    pd.DataFrame(rows,columns='modello anno righe ultima_osservazione ultima_maturazione limite primo_segnale ultimo_segnale previsioni impronta_chiavi'.split()).to_csv('eq19/audit_fit.csv',index=False)
