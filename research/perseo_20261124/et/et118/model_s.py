"""S: compose single-purpose responses. No future observations in the interface.
Research adapter. It enumerates frozen variants, it does not select on the test period.
"""
from pathlib import Path
from dataclasses import dataclass
import pandas as pd,numpy as np
H=Path(__file__).resolve().parent
P=H.parent;OUT=H/'out';OUT.mkdir(exist_ok=True)
K=['market','date'];M=['USA','EU','TR'];MODELS=['ET105','ET108','ET111']
GATES=['zero','q75'];SIZES=['full','half'];STOPS=['on','off']
PLANS=[f'{m}_{g}_{v}' for m in MODELS for g in GATES for v in SIZES]
ALL=PLANS+['hold','dynamic']
def read(p):return pd.read_csv(p,float_precision='round_trip')
def write(data,n):pd.DataFrame(data).to_csv(OUT/(n+'.csv'),index=False,float_format='%.17g')
def prior(n):return read(P/'et111'/'out'/(n+'.csv'))
def out(n):return read(OUT/(n+'.csv'))

@dataclass(frozen=True)
class Response:
    relative_return:float
    planned_weight:float
    full_incremental_cost:float
    cutoff:float
    fraction_if_chosen:float
    eligible:bool

def threshold(past,version):
    """What score is required? Decisions earlier than this one, never their outcomes."""
    if version=='zero' or len(past)<12:return 0.
    if version!='q75':raise ValueError(version)
    return float(np.quantile(past,.75,method='linear'))

def size(version):
    """What fraction is proposed conditional on acceptance?"""
    return {'full':1.,'half':.5}[version]

def margin(pred,w,cost):
    """What net gain does a full switch imply on common capital?"""
    return pred*w-cost

def compose(r):
    """S chooses an admissible target. Risk overlays and fills are applied separately."""
    if not r.eligible:return 0.
    if not (0<r.planned_weight<=1 and 0<=r.fraction_if_chosen<=1):raise ValueError('invalid allocation')
    if not np.isfinite([r.relative_return,r.full_incremental_cost,r.cutoff]).all():return 0.
    value=margin(r.relative_return,r.planned_weight,r.full_incremental_cost)
    return r.fraction_if_chosen if value>r.cutoff+1.e-12 else 0.

def freeze():
    a=read(P/'et108/out/decisions.csv')
    b=prior('decisions')
    d=b.merge(a[K+['estimate','old','challenger','weight','action']],on=K+['old','challenger','weight','action'],validate='1:1')
    assert len(d)==154 and d.available.all() and (d['last']<d.cut).all() and (d.cut<=d.date).all()
    assert (d.input_utc<d.decision_utc).all() and (d.latest<d.date).all()
    for col in ['sym_est','weight','pair_go','action','old','challenger','latest']:
        v=d.set_index(K)[col].sort_index();w=a.set_index(K)[col].sort_index()
        pd.testing.assert_series_equal(v,w)
    assert np.allclose(d.set_index(K).estimate.sort_index(),read(P/'et105/out/decisions.csv').set_index(K).estimate.sort_index(),rtol=0.,atol=1.e-14)
    d=d.sort_values(K).reset_index(drop=True)
    t=d[K+['month','old','challenger','weight','cost4','latest','dynamic']].copy()
    t['hold']=0.;t['n_prior']=d.groupby('market').cumcount()
    for m,col in zip(MODELS,['estimate','sym_est','spread_hat']):
        t[m]=d[col];t[m+'_net']=margin(t[m],t.weight,t.cost4)
        for g in GATES:
            values=[]
            for market,h in t.groupby('market',sort=False):
                x=h[m+'_net'].values
                values.extend(threshold(x[:i],g) for i in range(len(x)))
            t[m+'_'+g]=values
            for v in SIZES:
                t[f'{m}_{g}_{v}']=[compose(Response(*row,size(v),True)) for row in
                       zip(t[m],t.weight,t.cost4,t[m+'_'+g])]
    ca=prior('calendar')[K+['month','eligible']]
    grid=ca.merge(t[K+ALL],on=K,how='left',validate='1:1')
    assert len(grid)==174 and (grid.eligible==grid.hold.notna()).all()
    grid[ALL]=grid[ALL].fillna(0.)
    write(t,'scores');write(grid,'plans')
if __name__=='__main__':freeze()
