"""Time-blocked, paired diagnostics for nested rankings and individual columns."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata

from bars import MARKETS
from features import BASE,BLOCKS,ALL
from retrain import OUT,CUT,design,native_features


def intervals(frame,keys,period='month',draws=4000):
    """Simultaneous centred max-t over the supplied family; preserve dates across markets."""
    z=frame.pivot(index=period,columns=keys,values='delta').sort_index()
    mu=z.mean().to_numpy()
    a=z.to_numpy()
    rng=np.random.default_rng(9217)
    starts=rng.integers(len(z),size=(draws,(len(z)+5)//6))
    ix=((starts[:,:,None]+np.arange(6))%len(z)).reshape(draws,-1)[:,:len(z)]
    boot=np.array([np.nanmean(a[i],axis=0) for i in ix])
    sd=boot.std(axis=0)
    active=sd>1e-12
    factor=np.quantile(np.nanmax(np.abs((boot[:,active]-mu[active])/sd[active]),axis=1),.95) if active.any() else 0
    lo,hi=np.nanpercentile(boot,[2.5,97.5],axis=0)
    return pd.DataFrame({'mean':mu,'n':z.count(),'lo':lo,'hi':hi,'sim_lo':mu-factor*sd,'sim_hi':mu+factor*sd},index=z.columns).reset_index()


def individual(cache):
    pieces=[]
    candidates=sum(BLOCKS.values(),[])
    for market in MARKETS:
        frame=pd.read_pickle(cache/(market+'.pkl'))
        frame=frame[frame.monthly & frame.date.dt.year.ge(2020)].copy()
        frame['month']=frame.date.dt.to_period('M')
        native=native_features(market)
        frame=frame.merge(native,on=['month','ticker'],how='left',validate='one_to_one')
        frame.loc[~frame['asof'].lt(frame.date),'oldrank']=np.nan
        frame['native']=(-frame.oldrank).groupby(frame.date).rank(pct=True)
        for conditioning in ['base','base_perseo']:
            df=frame[frame.native.notna()].copy() if conditioning=='base_perseo' else frame.copy()
            controls=BASE+(['native'] if conditioning=='base_perseo' else [])
            for year in range(2024,2027):
                start=pd.Timestamp(year,1,1)
                tr=df[df.end.lt(start)&df.y_rank.notna()]
                te=df[df.date.dt.year.eq(year)&df.end.notna()].copy()
                w=(1/tr.groupby('date').ticker.transform('size')).to_numpy()
                w/=w.sum()
                train=design(tr,controls)
                test=design(te,controls)
                penalty=np.full(train.shape[1],.003)
                penalty[0]=0
                regressors=train.T*w
                responses=['y_rank',*candidates]
                betas=np.linalg.solve(regressors@train+np.diag(penalty),regressors@tr[responses].fillna(.5).to_numpy())
                resid=te[responses].to_numpy()-test@betas
                for day,idx in te.reset_index(drop=True).groupby('date').indices.items():
                    a=resid[idx,0]
                    vals=[]
                    for j,k in enumerate(candidates,1):
                        b=resid[idx,j]
                        mask=np.isfinite(a)&np.isfinite(b)
                        if mask.sum()<12 or np.ptp(b[mask])<1e-12:
                            continue
                        value=np.corrcoef(rankdata(a[mask]),rankdata(b[mask]))[0,1]
                        vals.append(dict(month=day.to_period('M'),market=market,controls=conditioning,feature=k,
                                         delta=value,pairs=mask.sum()))
                    pieces.extend(vals)
    raw=pd.DataFrame(pieces)
    raw.to_csv(OUT/'partial_monthly.csv.gz',index=False,float_format='%.7g',compression={'method':'gzip','mtime':0})
    for cond,g in raw.groupby('controls'):
        result=intervals(g,['market','feature'])
        result['median_pairs']=result.set_index(['market','feature']).index.map(g.groupby(['market','feature']).pairs.median())
        result.to_csv(OUT/('partial_'+cond+'.csv'),index=False)


def decisions():
    return pd.concat([pd.read_csv(OUT/name,parse_dates=['date','end']) for name in ['scelte.csv.gz','scelte_compatte.csv.gz','scelte_distinte.csv.gz']],ignore_index=True)


def ablations():
    d=decisions()
    d=d[d.end.notna()].copy()
    d['month']=d.date.dt.to_period('M')
    allout=[]
    for phase,g in [('screen',d[d.end.lt(CUT)]),('confirmation',d[d.date.ge(CUT)])]:
        for parent in ['base','U91','ET_base']:
            target=['selezionato','ET_selezionato','compatto','ET_compatto','distinto','ET_distinto'] if parent!='base' else [*BLOCKS,'tutte','selezionato','compatto','ET_compatto','distinto','ET_distinto','faber']
            h=g[g.model.isin(target)].merge(g[g.model.eq(parent)],on=['market','date','month'],suffixes=('','_parent'))
            if h.empty:
                continue
            rr=[]
            for metric in ['ic','hit','recall','decile']:
                value=h[metric]-h[metric+'_parent']
                temp=h[['market','month','model']].assign(metric=metric,delta=value).dropna(subset=['delta'])
                rr.append(temp)
            rr=pd.concat(rr,ignore_index=True)
            out=intervals(rr,['market','model','metric'])
            allout.append(out.assign(phase=phase,parent=parent))
    pd.concat(allout).to_csv(OUT/'ablazioni.csv',index=False)
    groups=[]
    for phase,g in [('screen',d[d.end.lt(CUT)]),('confirmation',d[d.date.ge(CUT)]),('full',d)]:
        summary=g.groupby(['market','model']).agg(cycles=('date','size'),measure=('hit','count'),cash=('cash','sum'),hit=('hit','mean'),
               winners=('hit','sum'),recall=('recall','mean'),decile=('decile','mean'),ic=('ic','mean'),median_families=('n','median'),
               observed_share=('observed',lambda s: np.mean(s/g.loc[s.index,'n'])))
        groups.append(summary.reset_index().assign(phase=phase))
    pd.concat(groups).to_csv(OUT/'ranking.csv',index=False)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    args=parser.parse_args()
    ablations()
    individual(args.cache)
