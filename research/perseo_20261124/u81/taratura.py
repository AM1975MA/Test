"""Estimate a mixture of relative-trend state models with past, disjoint 21-session forecasts."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import logsumexp, stdtr, ndtr
from scipy.optimize import brentq
from segnali import build, kalman, END, MARKETS, PARENTS, HORIZON, HURDLE, save

MODES=('FISSO_PARI','TARATO','TARATO_ATTIVO')
HALF=np.array([21]+[h for h in (5,21,63) for _ in range(3)])
G=np.array([0.]+[g for _ in (5,21,63) for g in (.01,1/21,.25)])
FIX=5
assert HALF[FIX]==21 and G[FIX]==1/21
RHO=2**(-1/HALF)
POWERS=RHO[:,None]**np.arange(1,HORIZON+1)
W=POWERS.sum(axis=1)
SHOCK=(((1-POWERS)/(1-RHO[:,None]))**2).sum(axis=1)
Q_RATE=(1-RHO**2)*G
LOG_PRIOR=np.log([.5]+[.5/9]*9)


def distribution_quantile(prob,weights,df,means,scales):
    def objective(x):
        return weights@stdtr(df,(x-means)/scales)-prob
    radius=8*(np.max(np.abs(means))+np.max(scales))
    return brentq(objective,-radius,radius,xtol=1e-10)


def fitted(values):
    original=kalman(values.tail(379))
    log_price=np.log(values.iloc[:,0].where(values.iloc[:,0]>0))-np.log(values.iloc[:,1].where(values.iloc[:,1]>0))
    dx=log_price.diff()
    noise=dx.rolling(126,min_periods=63).var(ddof=1).shift(1).to_numpy()
    obs=dx.to_numpy()
    true=np.isfinite(obs)&np.isfinite(noise)&(noise>0)
    count=pd.Series(true).rolling(HORIZON,min_periods=1).sum().to_numpy()
    end=len(values)-1
    anchors=np.arange(end-HORIZON-1,-1,-HORIZON)
    lp=log_price.to_numpy()
    anchors=anchors[true[anchors] & (count[anchors]>=15) & np.isfinite(lp[anchors+HORIZON])]
    base=dict(valid=False,blocks=len(anchors),last_train_end=pd.NaT,n21=int(count[-1]),last_update=original['last_update'],
              expected=np.nan,upper=np.nan,lower=np.nan,prob_disadvantage=np.nan,prob_trend=np.nan,
              fixed_veto=False,fixed_mu=original['expected'],fixed_sd=original['sd_return'])
    if len(anchors)<12 or not original['valid'] or not true[-1]:
        return base
    state=np.zeros(len(G));cov=None;last_r=None
    use=set(anchors.tolist()+[end]); forecasts={}
    for i,r in enumerate(noise):
        if np.isfinite(r) and r>0:
            last_r=r
        if last_r is None:
            continue
        if cov is None:
            cov=last_r*G
        state*=RHO
        cov=RHO**2*cov+last_r*Q_RATE
        if true[i]:
            gain=cov/(cov+r)
            state+=gain*(obs[i]-state)
            cov*=1-gain
        if i in use:
            v_mean=W**2*cov
            v_pred=v_mean+last_r*(SHOCK*Q_RATE+HORIZON)
            forecasts[i]=(W*state,v_mean,v_pred)
    hist_mu=np.stack([forecasts[i][0] for i in anchors])
    hist_var=np.stack([forecasts[i][2] for i in anchors])
    targets=(lp[anchors+HORIZON]-lp[anchors])[:,None]
    n=len(anchors);shape=3+n/2
    rate=2+.5*(((targets-hist_mu)**2/hist_var).sum(axis=0))
    scores=LOG_PRIOR-.5*np.log(hist_var).sum(axis=0)-shape*np.log(rate)
    weights=np.exp(scores-logsumexp(scores))
    mu,v_mean,v_pred=forecasts[end]
    scale=np.sqrt(v_pred*rate/shape)
    scale_mean=np.sqrt(v_mean*rate/shape)
    df=2*shape
    below=np.ones(len(G)) # the null component has exact mean zero and the cost hurdle is positive
    below[1:]=stdtr(df,(HURDLE-mu[1:])/scale_mean[1:])
    prob=weights@below
    trend=weights[1:].sum()
    assert values.index[int(anchors.max())+HORIZON]<values.index[-1]
    result=dict(base,valid=True,last_train_end=values.index[int(anchors.max())+HORIZON],
                first_train_origin=values.index[int(anchors.min())],df=df,expected=weights@mu,
                prob_disadvantage=prob,prob_trend=trend,fixed_veto=original['upper']<HURDLE,
                half_if_trend=(weights[1:]@HALF[1:])/trend if trend>0 else np.nan,
                scale_variance=weights@(rate/(shape-1)),
                pred_low=distribution_quantile(.1,weights,df,mu,scale),
                pred_high=distribution_quantile(.9,weights,df,mu,scale))
    for j in range(len(G)):
        result.update({f'w{j}':weights[j],f'mu{j}':mu[j],f's{j}':scale[j]})
    return result


def decide(e):
    return {'FISSO_PARI':e['fixed_veto'],'TARATO':e['prob_disadvantage']>=.8,
            'TARATO_ATTIVO':e['prob_disadvantage']>=.8 and e['prob_trend']>.5}


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=MARKETS);p.add_argument('parent',choices=PARENTS)
    p.add_argument('--until',type=pd.Timestamp,default=END)
    p.add_argument('--out',type=Path,default=Path('work81/calibrati/full'))
    p.add_argument('--inerzia',action='store_true')
    a=p.parse_args()
    out=a.out/a.parent/a.market;out.mkdir(parents=True,exist_ok=True)
    arms=('INERZIA',) if a.inerzia else MODES
    gate=(lambda e:{'INERZIA':True}) if a.inerzia else decide
    for name,d in build(a.market,a.parent,a.until,arms,fitted,gate,757).items():
        save(d,out/name)
