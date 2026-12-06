"""Trasforma la graduatoria multiscala in un solo ordine ammissibile."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from episodi import WORK, market, save
from conferma import run as replay
from rosa import test


def proposals(name,span,base,out):
    pre,_,_=test(name,span)
    if span=='full':
        save(pre,out/f'rose_{name}.csv')
    pre=pre.loc[pre.rule.eq('MULTISCALA')].copy()
    with np.load(WORK/'corrette'/f'{name}.npz') as raw:
        end=pd.DatetimeIndex(raw['dates']).searchsorted(base.days[-1],side='right')
        calendar=pd.DatetimeIndex(raw['dates'][:end])
        names=pd.Index(raw['names'])
        cl=raw['close'][:end];op=raw['open'][:end]
    pre['eligible']=False
    pre['reason']='nessun segnale'
    for rank in [1,2,3]:
        ix=pre.index[(pre['rank']==rank)&(pre.old_score<0)&(pre.score>0)]
        if len(ix)==0:continue
        proposed=base.plans.loc[pre.loc[ix,'date']].copy()
        for i in ix:
            r=pre.loc[i]
            slot='a' if proposed.at[r.date,'a']==r.old else 'b'
            assert proposed.at[r.date,slot]==r.old
            proposed.at[r.date,slot]=r.ticker
        confirm=market.reserve_confirm(name,proposed)
        for i,confirmed in zip(ix,confirm):
            d=pre.at[i,'date'];row=proposed.loc[d]
            ok=True
            if not confirmed and pd.notna(row.trend_riserva):
                k=calendar.get_loc(d)
                ab=names.get_indexer([row.a,row.b])
                h=np.diff(np.log(cl[max(0,k-64):k,ab]),axis=0)
                h=h[np.isfinite(h).all(axis=1)]
                if len(h)>=45 and np.corrcoef(h.T)[0,1]>=.8:ok=False
            pre.at[i,'eligible']=ok
            pre.at[i,'reason']='ammesso' if ok else 'veto riserva'
    plan=base.plans.copy()
    signals=[];diag=[]
    for d,g in pre.groupby('date'):
        accepted=g[g.eligible].sort_values('rank')
        old=g.iloc[0].old
        chosen=old if accepted.empty else accepted.iloc[0].ticker
        rank=0 if accepted.empty else int(accepted.iloc[0]['rank'])
        slot='a' if plan.at[d,'a']==old else 'b'
        assert plan.at[d,slot]==old
        plan.at[d,slot]=chosen
        signals.append(dict(origin=d,date=d,known=g.known.iloc[0],slot=slot,old=old,new=chosen,rank=rank,
                            old_score=g.old_score.iloc[0],eligible=g.eligible.sum()))
        j=base.plans.index.searchsorted(d,side='right')
        if j<len(base.plans):
            end=base.plans.index[j]
            ab=names.get_indexer([old,chosen])
            r=op[calendar.get_loc(end),ab]/op[calendar.get_loc(d),ab]
            diag.append(dict(origin=d,end=end,subsequent_spread=r[1]-r[0] if np.isfinite(r).all() else np.nan))
    return {'ROSA':plan},pd.DataFrame(signals),pd.DataFrame(diag)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=market.MARKETS)
    p.add_argument('inputs',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    replay(a.market,a.inputs,a.out,proposals,'rosa')
