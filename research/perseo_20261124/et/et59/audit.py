"""Arithmetic of observed F thresholds, after ET62B. No additional policy or refit."""
from common59 import *
def verify():
    rows=[];impact=[]
    switches=pd.read_csv(OUT/'shapley_proposals.csv',parse_dates=['date'])
    p=pd.read_pickle(TMP/'adjusted.pkl')
    for r in switches[switches.experiment.eq('F')].itertuples():
        start=r.date.to_period('M').start_time
        for key,decision in [('F159','PAIR'),('F191','F191')]:
            t=p[(p.rule==key)&p.end.lt(start)&p.net.notna()].copy()
            current=p[(p.market==r.market)&p.date.eq(r.date)&(p.rule==decision)].iloc[0]
            local=t.market.eq(r.market)
            t['err']=t.net-t.pred
            t['margin_part']=t.err*(.5/len(t)+.5*local.astype(float)/local.sum())
            t['prob_part']=((t.net>0).astype(float)-.5)*(.5/(len(t)+2)+.5*local.astype(float)/(local.sum()+2))
            assert abs(.5+t.prob_part.sum()-current.prob)<1.e-10
            assert abs(current.pred+t.margin_part.sum()-current['mean'])<1.e-10
            rows.append(dict(market=r.market,date=r.date,history=key,forecast=current.pred,local_n=int(local.sum()),local_wins=int((t[local].net>0).sum()),pool_n=len(t),pool_wins=int((t.net>0).sum()),local_bias=t[local].err.mean(),pool_bias=t.err.mean(),adjusted=current['mean'],prob=current.prob,accepted=current.accepted))
            impact.append(t[KEY+AB+['end','net','pred','margin_part','prob_part']].assign(history=key,target=r.market,decision=r.date))
    save59(rows,'thresholds');save59(pd.concat(impact),'threshold_terms')
    for m in M:
        base=pd.read_csv(OUT/f'plans_{m}.csv')
        extra=pd.read_csv(OUT/f'source_plans_{m}.csv')
        assert base.rule.nunique()==35 and extra.rule.nunique()==16
        for a in (base,extra):
            assert not a.duplicated(['rule','date']).any()
            assert (a.known<a.date).all()
        for f in ('','source_'):
            p=pd.read_csv(OUT/f'{f}accounts_{m}.csv')
            assert p.error.max()<2.e-6
            assert (p.groupby(['rule','year']).size()==3).all()
    bands=pd.read_csv(OUT/'intervals.csv')
    assert len(bands)==99
    print('Calendar, maturity, counts, reconciliations and contribution sums verified.')
if __name__=='__main__':verify()
