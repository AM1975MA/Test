"""Common compact subset, learned only on pre-2024 paired residual diagnostics."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from bars import MARKETS
from features import BASE,BLOCKS
from retrain import OUT,CUT,design,native_features,make_predictions,evaluate
from evidence import intervals


def select(cache):
    metrics=[]; pairwise=[]
    candidates=sum(BLOCKS.values(),[])
    for market in MARKETS:
        frame=pd.read_pickle(cache/(market+'.pkl'))
        frame=frame[frame.monthly & frame.date.dt.year.ge(2020) & frame.end.lt(CUT)].copy()
        frame['month']=frame.date.dt.to_period('M')
        df=frame.merge(native_features(market),on=['month','ticker'],validate='one_to_one')
        df=df[df['asof'].lt(df.date)]
        df['native']=(-df.oldrank).groupby(df.date).rank(pct=True)
        for day,g in df.groupby('date'):
            pairwise.append(g[BASE+candidates].corr('spearman'))
        for year in (2021,2022,2023):
            cutoff=pd.Timestamp(year,1,1)
            tr=df[df.end.lt(cutoff)&df.y_rank.notna()]
            te=df[df.date.dt.year.eq(year)].copy()
            if tr.date.nunique()<10:
                continue
            assert tr.end.max()<te.known.min()+pd.Timedelta(days=1)
            w=(1/tr.groupby('date').ticker.transform('size')).to_numpy()
            w/=w.sum()
            a=design(tr,[*BASE,'native'])
            b=design(te,[*BASE,'native'])
            penalty=np.full(a.shape[1],.003)
            penalty[0]=0
            resp=['y_rank',*candidates]
            atw=a.T*w
            coeff=np.linalg.solve(atw@a+np.diag(penalty),atw@tr[resp].fillna(.5).to_numpy())
            res=te[resp].to_numpy()-b@coeff
            for day,idx in te.reset_index(drop=True).groupby('date').indices.items():
                target=res[idx,0]
                for j,k in enumerate(candidates,1):
                    v=res[idx,j]
                    valid=np.isfinite(target)&np.isfinite(v)
                    if valid.sum()>=12 and np.ptp(v[valid])>1e-12:
                        ic=np.corrcoef(rankdata(target[valid]),rankdata(v[valid]))[0,1]
                        metrics.append(dict(market=market,month=day.to_period('M'),era=1 if year==2021 else 2,feature=k,delta=ic))
    d=pd.DataFrame(metrics)
    rho=pd.concat(pairwise).groupby(level=0).median()
    means=d.groupby(['feature','market','era']).delta.mean().unstack()
    ranking=[]
    for k,g in means.groupby(level=0):
        a,b=g[1],g[2]
        sign=np.sign(a.mean()+b.mean())
        worst=min((a*sign).mean(),(b*sign).mean())
        ok=(len(g)==3 and worst>0 and (sign*a>0).sum()>=2 and (sign*b>0).sum()>=2
            and (sign*(a.mean()+b.mean())/2)>=.015)
        ranking.append(dict(feature=k,sign=sign,first=a.mean(),second=b.mean(),min_effect=worst,stable=ok))
    order=pd.DataFrame(ranking).sort_values(['min_effect','feature'],ascending=[False,True])
    keep=[]
    for row in order[order.stable].itertuples():
        if len(keep)<3 and all(abs(rho.at[row.feature,s])<=.75 for s in keep):
            keep.append(row.feature)
    # Deterministic functions of raw baseline summaries cannot supply new observations.
    derived={'energy_21','energy_63','directional_energy_63','mom_21_5','mom_63_5','acc_5_21','acc_21_63'}
    order['max_base_rho']=order.feature.map(rho[BASE].abs().max(axis=1))
    order['derived']=order.feature.isin(derived)
    distinct=[]
    for row in order[order.stable & ~order.derived & order.max_base_rho.le(.95)].itertuples():
        if len(distinct)<3 and all(abs(rho.at[row.feature,s])<=.75 for s in distinct):
            distinct.append(row.feature)
    order['selected_distinct']=order.feature.isin(distinct)
    (OUT/'freeze_distinte.json').write_text(json.dumps({'cutoff':str(CUT.date()),'selected':distinct,'fields':BASE+distinct},indent=2)+'\n')
    order['selected']=order.feature.isin(keep)
    order.to_csv(OUT/'screen_singole.csv',index=False)
    means.to_csv(OUT/'stabilita_singole.csv')
    intervals(d,['market','feature']).to_csv(OUT/'intervalli_singole_sviluppo.csv',index=False)
    (OUT/'freeze_singole.json').write_text(json.dumps({'cutoff':str(CUT.date()),'selected':keep,'fields':BASE+keep},indent=2)+'\n')


def confirm(cache, distinct=False):
    suffix='distinte' if distinct else 'compatte'
    name='distinto' if distinct else 'compatto'
    spec='freeze_distinte.json' if distinct else 'freeze_singole.json'
    fields=json.loads((OUT/spec).read_text())['fields']
    metrics=[]; forecasts=[]; checks=[]
    for market in MARKETS:
        f=pd.read_pickle(cache/(market+'.pkl'))
        p,a=make_predictions(market,f,{'selezionato':fields},range(2024,2027),True)
        p=p.rename(columns={'selezionato':name,'ET_selezionato':'ET_'+name})
        forecasts.append(p[['date','ticker',name,'ET_'+name]].assign(market=market))
        metrics.append(evaluate(p,market,[name,'ET_'+name],False))
        checks.extend(a)
    out=pd.concat(metrics)
    out.to_csv(OUT/f'scelte_{suffix}.csv.gz',index=False,float_format='%.9g',compression={'method':'gzip','mtime':0})
    pd.concat(forecasts).to_csv(OUT/f'previsioni_{suffix}.csv.gz',index=False,float_format='%.8g',compression={'method':'gzip','mtime':0})


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['select','confirm','distinct'])
    parser.add_argument('cache',type=Path)
    args=parser.parse_args()
    {'select':select,'confirm':confirm,'distinct':lambda c:confirm(c,True)}[args.stage](args.cache)
