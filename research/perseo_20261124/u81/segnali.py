"""Generate parent and gated leader paths with information available at signal time."""
import argparse
from pathlib import Path
import sys
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'u80'))
from filtri import START, END, MARKETS, latest, save, scores
from conto import with_overlay
from selection import top_pair

ARMS=('AVVERSO','PUNTUALE','CONFERMA')
PARENTS=('U76','U78')
HORIZON=21
RHO=2**(-1/HORIZON)
Z=0.8416212335729143
Z_CENTRAL=1.2815515655446004
HURDLE=np.log((1+.0015)/(1-.0015))
POWER_SUM=sum(RHO**j for j in range(1,HORIZON+1))
SHOCK_SUM=sum(((1-RHO**j)/(1-RHO))**2 for j in range(1,HORIZON+1))


def parent_scores(market,parent,until):
    if parent=='U76':
        frame=scores(market)
    else:
        folder=Path('work78')/('full' if until==END else until.date().isoformat())
        frame=with_overlay(market,'COMPACT125',folder)
    return frame.loc[:until].copy()


def kalman(values):
    log_ratio=np.log(values.iloc[:,0].where(values.iloc[:,0]>0))-np.log(values.iloc[:,1].where(values.iloc[:,1]>0))
    observed=log_ratio.diff()
    noise=observed.rolling(126,min_periods=63).var(ddof=1).shift(1)
    mean=0.; variance=np.nan; recent_noise=np.nan; last_update=None; usable=[]
    for date,obs,r in zip(values.index,observed.to_numpy(),noise.to_numpy()):
        if np.isfinite(r) and r>0:
            recent_noise=r
        if not np.isfinite(recent_noise):
            usable.append(False)
            continue
        q=(1-RHO**2)*recent_noise/HORIZON
        if not np.isfinite(variance):
            variance=recent_noise/HORIZON
        mean*=RHO
        variance=RHO*RHO*variance+q
        update=bool(np.isfinite(obs) and np.isfinite(r) and r>0)
        if update:
            gain=variance/(variance+r)
            mean+=gain*(obs-mean)
            variance*=(1-gain)
            last_update=date
        usable.append(update)
    count=sum(usable[-HORIZON:])
    valid=bool(usable and usable[-1] and count>=15)
    mu=POWER_SUM*mean if valid else np.nan
    se=POWER_SUM*np.sqrt(variance) if valid else np.nan
    sd=np.sqrt(se**2 + q*SHOCK_SUM + HORIZON*recent_noise) if valid else np.nan
    return dict(valid=valid,n21=count,last_update=last_update,expected=mu,se_mean=se,sd_return=sd,
                upper=mu+Z*se,lower=mu-Z*se,pred_low=mu-Z_CENTRAL*sd,pred_high=mu+Z_CENTRAL*sd)


def build(market,parent,until,arms=ARMS,estimator=kalman,decider=None,lookback=379):
    frame=parent_scores(market,parent,until)
    with np.load(Path('work76')/f'{market}_quotes.npz') as data:
        dates=pd.DatetimeIndex(data['dates']);take=dates<=until
        close=pd.DataFrame(data['C'][take],columns=data['names'],index=dates[take])
    dates=close.index[close.index>=START]
    starts=dates[~dates.to_period('M').duplicated()]
    prior={mode:[] for mode in ('GENITORE',*arms)}
    pred=[]; plans=[]; meetings=[]
    for day in starts:
        stamp,row=latest(frame,day)
        hist=close.loc[:stamp]
        assert hist.index[-1]==stamp<day
        all_scores=row.reindex(hist.columns).where(hist.iloc[-1].gt(0)).dropna()
        best=all_scores.nlargest(10,keep='all')
        head=best.iloc[:10]
        valid=len(best)==10 and head.is_unique
        native=[t for t in top_pair(all_scores) if t is not None]
        cache={}
        for mode,old in prior.items():
            proposal=head.copy()
            entrants=[t for t in reversed(native) if t not in old]
            retained_candidates=[t for t in head.index if t in old and t not in native]
            vetoes=0
            pairs=list(zip(entrants,retained_candidates)) if valid else []
            for incoming,prior_leader in pairs:
                key=(incoming,prior_leader)
                if key not in cache:
                    cache[key]=estimator(hist.loc[:,[incoming,prior_leader]].tail(lookback))
                estimate=cache[key]
                rejected=dict(AVVERSO=estimate['upper']<HURDLE,
                              PUNTUALE=estimate['expected']<HURDLE,
                              CONFERMA=estimate['lower']<HURDLE)
                if 'GREZZO' in arms:
                    prices=hist.loc[:,[incoming,prior_leader]]
                    if len(prices)>HORIZON:
                        change=np.log(prices.iloc[-1]/prices.iloc[-1-HORIZON])
                        raw_trend=change.iloc[0]-change.iloc[1]
                    else:
                        raw_trend=np.nan
                    rejected['GREZZO']=raw_trend<HURDLE
                if decider is not None:
                    rejected=decider(estimate)
                veto=estimate['valid'] and rejected.get(mode,False)
                if veto:
                    proposal.at[incoming],proposal.at[prior_leader]=head.at[prior_leader],head.at[incoming]
                    vetoes+=1
                meetings.append(dict(market=market,parent=parent,mode=mode,day=day,signal=stamp,
                                     entrant=incoming,previous=prior_leader,blocked=veto,**estimate,
                                     **{'would_'+k:bool(estimate['valid'] and v) for k,v in rejected.items()}))
            selected=proposal.nlargest(2).index.tolist() if valid else list(native)
            assert np.array_equal(np.sort(proposal),np.sort(head))
            assert mode!='GENITORE' or selected==native
            assert len(set(native)-set(selected))==vetoes
            plans.append(dict(market=market,parent=parent,mode=mode,day=day,signal=stamp,
                              old='|'.join(old),native='|'.join(native),chosen='|'.join(selected),
                              proposed_switches=len(entrants) if old else 0,
                              paired=len(pairs),blocked=vetoes,valid_shortlist=valid))
            for t in head.index:
                pred.append(dict(day=day,signal=stamp,mode=mode,ticker=t,native=head.at[t],applied=proposal.at[t]))
            prior[mode]=selected
    return {'PUNTEGGI.csv.gz':pd.DataFrame(pred),'PIANI.csv':pd.DataFrame(plans),'CONFRONTI.csv.gz':pd.DataFrame(meetings)}


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=MARKETS)
    p.add_argument('parent',choices=PARENTS)
    p.add_argument('--until',type=pd.Timestamp,default=END)
    p.add_argument('--out',type=Path,default=Path('work81/full'))
    p.add_argument('--grezzo',action='store_true')
    a=p.parse_args()
    out=a.out/a.parent/a.market;out.mkdir(exist_ok=True,parents=True)
    for name,data in build(a.market,a.parent,a.until,('GREZZO',) if a.grezzo else ARMS).items():
        save(data,out/name)
