"""Fresh expanding local fits. No saved ETF score enters a candidate model."""
import argparse
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.ensemble import ExtraTreesRegressor

from bars import HERE, PROJECT, MARKETS, metadata
from features import BASE, BLOCKS, ALL
sys.path.insert(0,str(PROJECT/'u67'))
from veto import scegli_coppia

OUT = HERE/'results'
CUT = pd.Timestamp('2024-01-01')


def design(frame,cols):
    v=frame[cols].fillna(.5).to_numpy(dtype=float)
    return np.column_stack([np.ones(len(v)),v-.5,np.maximum(.25-v,0),np.maximum(v-.75,0)])


def columns(cols):
    idx=[ALL.index(c) for c in cols]
    return np.r_[0, np.concatenate([np.array(idx)+1+k*len(ALL) for k in range(3)])]


def fit_ridge(gram,rhs,idx,reg=.003):
    pen=np.full(len(idx),reg)
    pen[0]=0
    return np.linalg.solve(gram[np.ix_(idx,idx)]+np.diag(pen),rhs[idx])


def native_features(market):
    frames=[]
    for p in (PROJECT/'u76/results'/market).glob('CANDIDATI_[0-9][0-9][0-9][0-9].csv.gz'):
        f=pd.read_csv(p,usecols=['date','ticker','eligible','rank','known','score_date'],
                      parse_dates=['date','known','score_date'])
        f=f.loc[f.eligible & f['rank'].notna()].copy()
        f['month']=f.date.dt.to_period('M')
        f['asof']=f[['known','score_date']].max(axis=1)
        frames.append(f)
    return pd.concat(frames)[['month','ticker','asof','rank']].rename(columns={'rank':'oldrank'})


def make_predictions(market,data,models,years,forest=False):
    audit=[]; out=[]
    for year in years:
        cutoff=pd.Timestamp(year,1,1)
        tr=data[data.end.lt(cutoff) & data.target.notna()].copy()
        te=data[data.monthly & data.date.dt.year.eq(year)].copy()
        if te.empty:
            continue
        nd=tr.date.nunique()
        if nd<12:
            raise ValueError(f'Only {nd} training origins for {market} {year}')
        assert tr.end.max()<te.known.min()+pd.Timedelta(days=1) and (tr.known<tr.date).all()
        w=(1/tr.groupby('date').ticker.transform('size')).to_numpy()
        w/=w.sum()
        x=design(tr,ALL)
        xt=design(te,ALL)
        gram=x.T@(w[:,None]*x)
        rhs=x.T@(w*tr.target.to_numpy())
        pred=te[['date','known','end','ticker','family','cluster_id','y','y_rank','faber']].copy()
        for model,fields in models.items():
            idx=columns(fields)
            pred[model]=xt[:,idx]@fit_ridge(gram,rhs,idx)
            if forest and model in ('base','selezionato'):
                tree=ExtraTreesRegressor(n_estimators=64,max_depth=7,min_samples_leaf=40,max_features=.65,
                                         random_state=9204,n_jobs=2)
                tree.fit(tr[fields].fillna(.5),tr.target,sample_weight=w*len(w))
                pred['ET_'+model]=tree.predict(te[fields].fillna(.5))
        audit.append(dict(market=market,year=year,origins=nd,rows=len(tr),first=tr.date.min(),last_exit=tr.end.max(),
                          first_signal=te.known.min(),scored=len(te),months=te.date.nunique()))
        out.append(pred)
    return pd.concat(out,ignore_index=True),audit


def metrics_row(g,tickers,score,method,ref_families=None):
    universe=g[g.y.notna()].copy()
    family_map=universe.set_index('family').y
    # Archived selections may use a different share class of the same family.
    if ref_families is None:
        families=g.set_index('ticker').family.reindex(tickers).tolist()
    else:
        families=ref_families
    ranks=family_map.rank(ascending=False,method='min').reindex(families).to_numpy()
    full=len(ranks)==2 and np.isfinite(ranks).all()
    is_cash=len(tickers)==0
    n=len(universe)
    ic=np.nan
    if score and score in g:
        pairs=universe[[score,'y']].dropna()
        if len(pairs)>=8 and pairs[score].nunique()>1:
            ic=np.corrcoef(rankdata(pairs[score]),rankdata(pairs.y))[0,1]
    return dict(date=g.date.iat[0],known=g.known.iat[0],end=g.end.iat[0],model=method,
                a=tickers[0] if tickers else None,b=tickers[1] if tickers else None,
                n=len(g),observed=n,measurable=full,cash=is_cash,ic=ic,
                hit=float(min(ranks)==1) if full else (0. if is_cash else np.nan),
                recall=np.mean(ranks<=2) if full else (0. if is_cash else np.nan),
                decile=np.mean(ranks<=np.ceil(n*.1)) if full else (0. if is_cash else np.nan))


def evaluate(pred,market,models,reference=True):
    records=[]
    cat=metadata(market)
    plans=pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date']).query('market == @market').set_index('date')
    for day,g in pred.groupby('date'):
        for method in models:
            # Positive percentile for U67's positive-score requirement, common to every new model.
            ordered=g[g[method].notna()].sort_values([method,'ticker'],ascending=[False,True])
            ps=ordered[method].rank(pct=True).to_numpy()
            pair,_=scegli_coppia(range(len(ordered)),ps,ordered.cluster_id.to_numpy())
            ids=ordered.iloc[list(pair)].ticker.tolist()
            records.append(metrics_row(g,ids,method,method))
        if reference:
            ids=plans.loc[day,['a','b']].dropna().tolist()
            records.append(metrics_row(g,ids,None,'U91',cat.family.reindex(ids).to_list()))
    return pd.DataFrame(records).assign(market=market)


def screen(cache):
    allmetrics=[]; audits=[]; forecasts=[]
    models={'base':BASE,**{k:BASE+v for k,v in BLOCKS.items()},'tutte':ALL}
    for market in MARKETS:
        f=pd.read_pickle(cache/(market+'.pkl'))
        p,a=make_predictions(market,f,models,range(2020,2024))
        allmetrics.append(evaluate(p,market,[*models,'faber']))
        audits.extend(a)
        forecasts.append(p.assign(market=market))
    decisions=pd.concat(allmetrics)
    dev=decisions[decisions.end.lt(CUT)]
    rows=[]
    for market,s in dev.groupby('market'):
        for name in BLOCKS:
            pair=s.query('model == @name').merge(s.query("model=='base'"),on='date',suffixes=('','_base'))
            rows.append(dict(market=market,block=name,ic=(pair.ic-pair.ic_base).mean(),
                             decile=(pair.decile-pair.decile_base).mean(),n=pair.end.count()))
    test=pd.DataFrame(rows)
    allow=[]
    for k,g in test.groupby('block'):
        if (g.ic>0).sum()>=2 and (g.decile>0).sum()>=2 and g.ic.mean()>0 and g.decile.mean()>0:
            allow.append(k)
    OUT.mkdir(exist_ok=True)
    test.to_csv(OUT/'screen.csv',index=False)
    (OUT/'freeze.json').write_text(json.dumps({'cutoff':str(CUT.date()),'selected':allow,'fields':BASE+sum([BLOCKS[k] for k in allow],[])},indent=2)+'\n')
    decisions.to_pickle(cache/'dev.pkl')
    pd.DataFrame(audits).to_csv(OUT/'fits_dev.csv',index=False)
    pd.concat(forecasts).to_pickle(cache/'dev_forecasts.pkl')


def confirm(cache):
    frozen=json.loads((OUT/'freeze.json').read_text())
    models={'base':BASE,**{k:BASE+v for k,v in BLOCKS.items()},'tutte':ALL,'selezionato':frozen['fields']}
    audits=[]; records=[]; forecasts=[]
    for market in MARKETS:
        f=pd.read_pickle(cache/(market+'.pkl'))
        p,a=make_predictions(market,f,models,range(2024,2027),True)
        forecasts.append(p.assign(market=market))
        audits.extend(a)
        records.append(evaluate(p,market,[*models,'ET_base','ET_selezionato','faber']))
    pd.DataFrame(audits).to_csv(OUT/'fits_confirm.csv',index=False)
    allpred=pd.concat([pd.read_pickle(cache/'dev_forecasts.pkl'),*forecasts],ignore_index=True)
    allpred.to_pickle(cache/'forecasts.pkl')
    decisions=pd.concat([pd.read_pickle(cache/'dev.pkl'),*records],ignore_index=True)
    decisions.to_csv(OUT/'scelte.csv.gz',index=False,float_format='%.9g',compression={'method':'gzip','mtime':0})
    # Audit-friendly compact archive of full monthly scores for the main comparisons, including unobserved outcomes.
    cols=['market','date','ticker','cluster_id','end','y','base','tutte','selezionato','ET_base','ET_selezionato']
    allpred[cols].to_csv(OUT/'previsioni.csv.gz',index=False,float_format='%.7g',compression={'method':'gzip','mtime':0})


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['screen','confirm'])
    parser.add_argument('cache',type=Path)
    args=parser.parse_args()
    {'screen':screen,'confirm':confirm}[args.stage](args.cache)
