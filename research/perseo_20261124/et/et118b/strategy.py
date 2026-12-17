"""Small research orchestrator. Each answer has one purpose, no outcome inputs."""
from dataclasses import dataclass
from math import isfinite
from statistics import quantiles
from pathlib import Path
import pandas as pd
models=['ET105','ET108','ET111']
out=Path('et118b/out')
base=Path('et118/out')
def read(p):return pd.read_csv(p,float_precision='round_trip')

@dataclass(frozen=True)
class Plan:
    market:str
    date:str
    old:str
    challenger:str
    horizon:str='next_monthly_open'
@dataclass(frozen=True)
class Answer:
    plan:Plan
    question:str
    source:str
    asof:str
    value:float

def ask_threshold(plan,source,past):
    # past contains only planned scores, never results.
    assert all(v.plan.market==plan.market and v.plan.date<plan.date and
               v.source==source and v.question=='net_expected' for v in past)
    cutoff=0. if len(past)<12 else quantiles([v.value for v in past],n=4,method='inclusive')[2]
    return Answer(plan,'cutoff',source,past[-1].plan.date if past else '',cutoff)

def validate(plan,*items):
    if any(x.plan!=plan or x.asof>=plan.date for x in items):
        raise ValueError('incompatible identity, date or horizon')
    if not all(isfinite(x.value) for x in items):raise ValueError('missing answer')

def expected(edge,weight,fee):
    validate(edge.plan,edge,weight,fee)
    if (edge.question,weight.question,fee.question)!=('gross_spread','capital_share','incremental_cost'):
        raise ValueError('wrong question')
    if not 0<weight.value<=1:raise ValueError('invalid share')
    return Answer(edge.plan,'net_expected',edge.source,max(i.asof for i in [edge,weight,fee]),
                  edge.value*weight.value-fee.value)

def decide(margin,gate):
    validate(margin.plan,margin,gate)
    if (margin.question,gate.question)!=('net_expected','cutoff'):raise ValueError('wrong question')
    return int(margin.value>gate.value+1e-12)

def run(df):
    rows=[]
    for market,g in df.groupby('market'):
        hist={i:[] for i in models}
        for t in g.sort_values('date').itertuples():
            plan=Plan(market,t.date,t.old,t.challenger)
            weight=Answer(plan,'capital_share','ET118',t.latest,t.weight)
            fee=Answer(plan,'incremental_cost','ET111',t.latest,t.cost4)
            gates=[ask_threshold(plan,k,hist[k]) for k in models]+[ask_threshold(plan,'zero',[])]
            for m in models:
                edge=Answer(plan,'gross_spread',m,t.latest,getattr(t,m))
                margin=expected(edge,weight,fee)
                for gate in gates:
                    rows.append((market,t.date,m,gate.source,edge.value,weight.value,fee.value,margin.value,
                                 gate.value,decide(margin,gate)))
                hist[m].append(margin)
    return pd.DataFrame(rows,columns='market date model gate forecast weight fee margin threshold action'.split())
if __name__=='__main__':
    out.mkdir(exist_ok=True)
    s=read(base/'scores.csv')
    keys=['market','date']
    inputs=s[keys+['old','challenger','latest','weight','cost4']+models].copy()
    assert not inputs.duplicated(keys).any() and len(inputs)==154
    a=run(inputs)
    assert len(a)==1848
    for m in models:
        for gate,tag in [(m,'q75'),('zero','zero')]:
            t=a[(a.model==m)&(a.gate==gate)].merge(s,on=keys,validate='1:1')
            assert t.action.eq(t[m+'_'+tag+'_full']).all()
            assert (t.threshold-t[m+'_'+tag]).abs().max()<1e-14
    for d in inputs.date.unique():
        pd.testing.assert_frame_equal(run(inputs[inputs.date<=d]),a[a.date<=d].reset_index(drop=True))
    a.to_csv(out/'decisions.csv',index=False,float_format='%.17g')
