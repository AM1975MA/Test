"""Previsione della frazione di sfidanti vincenti per le quattro serie effettive."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from dati import WORK,MARKETS,state,save

ADDED=('CENTRATO','STORIA','ANALOGHI')


def phase(r,i):
    if i<126 or not np.isfinite(r[i-1]):return None
    components=[]
    for a,b in [(i-5,i),(i-21,i-5),(i-63,i-21)]:
        obs=r[a:b];v=obs[np.isfinite(obs)]
        if len(v)<.8*len(obs):return None
        den=np.linalg.norm(v-v.mean())
        if den<=1e-12:return None
        components.append(np.tanh(v.sum()/den))
    vol=[]
    for h in (21,126):
        obs=r[i-h:i];v=obs[np.isfinite(obs)]
        if len(v)<.8*h:return None
        vol.append(np.std(v,ddof=1))
    if min(vol)<=1e-12:return None
    return np.array([*components,np.tanh(np.log(vol[0]/vol[1]))])


def common_level(t,h,px,op):
    ret=np.diff(np.log(px),axis=0,prepend=np.full((1,4),np.nan))
    r=ret[:,:3].mean(axis=1)-ret[:,3]
    now=phase(r,t)
    if now is None:return .5,.5,0,0.
    weights=[];wins=[]
    for e in range(t-1,max(0,t-1-h*120),-h):
        j=e-h
        if j<126:break
        past=phase(r,j)
        growth=op[e]/op[j]
        if past is None or not np.isfinite(growth).all():continue
        wins.append(np.mean(growth[:3]>growth[3]))
        weights.append(np.exp(-.5*np.sum((now-past)**2)))
    z=np.array(wins);w=np.array(weights)
    return (6+z.sum())/(12+len(z)),(6+w@z)/(12+w.sum()),len(z),w.sum()


def run_one(name,span,out):
    base=state(name,span)
    pred=pd.read_csv(out/f'previsioni_{span}.csv.gz',parse_dates=['date','end','known','last_training_end'])
    pred=pred[(pred.market==name)&(pred.method=='ROSA')]
    with np.load(WORK/'corrette'/(name+'.npz')) as bars:
        n=pd.DatetimeIndex(bars['dates']).searchsorted(base.days[-1],side='right')
        calendar=pd.DatetimeIndex(bars['dates'][:n])
        ids=pd.Index(bars['names']);px=bars['close'][:n];op=bars['open'][:n]
    output=[];traces=[]
    for date,df in pred.groupby('date'):
        g=df.sort_values('rank').copy()
        t=calendar.get_loc(date)
        previous=base.plans.index[base.plans.index<date]
        lengths=np.diff(calendar.get_indexer(previous))
        h=int(np.clip(np.rint(np.median(lengths)),5,25)) if len(lengths) else 21
        ab=ids.get_indexer([*g.ticker,g.old.iloc[0]])
        assert min(ab)>=0
        # The four columns are ordered by the shortlist at this origin only.
        uniform,similar,count,total=common_level(t,h,px[:t,ab],op[:t,ab])
        common={'CENTRATO':.5,'STORIA':uniform,'ANALOGHI':similar}
        traces.append(dict(date=date,market=name,h=h,past_windows=count,kernel_mass=total,
                           history=uniform,analogues=similar,formed=g.formed.iloc[0]))
        for rule,value in common.items():
            copy=g.copy()
            copy['p']=(value+g.p-g.p.mean()).clip(.01,.99)
            output.append(copy.assign(method=rule))
    return pd.concat(output,ignore_index=True),pd.DataFrame(traces)


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('out',type=Path);out=a.parse_args().out
    for span in ('full','prefix'):
        allframes=[run_one(m,span,out) for m in MARKETS]
        fc=pd.concat([x[0] for x in allframes],ignore_index=True);diag=pd.concat([x[1] for x in allframes],ignore_index=True)
        if span=='full':saved=fc;original=diag
        else:
            pd.testing.assert_frame_equal(diag,original[original.date<='2024-06-14'].reset_index(drop=True))
            cols=fc.columns.difference(['end','spread'])
            pd.testing.assert_frame_equal(fc[cols],saved.loc[saved.date<='2024-06-14',cols].reset_index(drop=True),atol=1e-9,rtol=1e-9)
        save(fc,out/f'componenti_{span}.csv.gz');save(diag,out/f'finestre_{span}.csv')
