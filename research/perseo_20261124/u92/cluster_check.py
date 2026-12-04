"""Exploratory follow-up on the sole simultaneous partial IC passing in confirmation."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from bars import MARKETS
from features import BASE
from retrain import OUT,CUT,make_predictions,evaluate,native_features,design
from evidence import intervals
from account import replay

SIGNAL='eff_63_vs_cluster'


def run(cache):
    parts=[];perf=[];diag=[];all_choices=[]
    for market in MARKETS:
        frame=pd.read_pickle(cache/(market+'.pkl'))
        p,_=make_predictions(market,frame,{'base':BASE,'base_piu_eff':BASE+[SIGNAL]},range(2020,2027))
        picks=evaluate(p,market,['base','base_piu_eff'],False)
        all_choices.append(picks)
        with np.load(cache/(market+'.npz')) as file:
            bars=pd.DatetimeIndex(file['dates']),file['names'],file['open'],file['close']
        for model,g in picks.groupby('model'):
            g=g[g.end.notna()]
            for period,q in [('full',g),('confirm',g[g.date>=CUT])]:
                for bps,lag in [(15,0),(30,0),(15,1)]:
                    result,_,_=replay(market,bars,q,bps,lag)
                    perf.append(dict(market=market,model=model,phase=period,bps=bps,lag=lag,
                                     hit=q.hit.mean(),recall=q.recall.mean(),decile=q.decile.mean(),ic=q.ic.mean(),**result))
        f=frame[frame.monthly & frame.date.ge(CUT)&frame.y.notna()].copy()
        # Pre-observation cluster size is recomputed using all members, including missing future returns.
        counts=frame[frame.monthly].groupby(['date','cluster_id']).ticker.size().rename('size').reset_index()
        f=f.merge(counts,on=['date','cluster_id'])
        f['month']=f.date.dt.to_period('M')
        f=f.merge(native_features(market),on=['month','ticker'],validate='one_to_one')
        f=f[f['asof'].lt(f.date)]
        for day,g in f.groupby('date'):
            for mode,q in [('all',g),('non_singleton',g[g['size']>=2])]:
                q=q.dropna(subset=[SIGNAL]).copy()
                if len(q)<18 or q[SIGNAL].nunique()<3:
                    continue
                q['native']=(-q.oldrank).rank(pct=True)
                q['size_rank']=q['size'].rank(pct=True)
                # Same-month nuisance fit is an explanatory statistic only. No output drives a trade.
                x=design(q,[*BASE,'native','size_rank'])
                resp=q[[SIGNAL,'y_rank']].rank(pct=True).to_numpy()
                pen=np.full(x.shape[1],1e-4*len(q));pen[0]=0
                res=resp-x@np.linalg.solve(x.T@x+np.diag(pen),x.T@resp)
                r=np.corrcoef(res.T)[0,1]
                diag.append(dict(month=day.to_period('M'),market=market,mode=mode,delta=r,n=len(q)))
    pd.concat(all_choices).to_csv(OUT/'scelte_efficienza.csv.gz',index=False,float_format='%.8g',compression={'method':'gzip','mtime':0})
    pd.DataFrame(perf).to_csv(OUT/'conto_efficienza.csv',index=False)
    raw=pd.DataFrame(diag)
    intervals(raw,['market','mode']).to_csv(OUT/'sensibilita_cluster.csv',index=False)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    run(parser.parse_args().cache)
