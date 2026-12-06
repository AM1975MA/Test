import os
import pickle
import sys
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
u110=Path(os.environ.get('PERSEO_U110',Path(__file__).resolve().parents[1]/'u110'))
sys.path.insert(0,str(u110))
from rientri import source_positions,family_table,market,native,work,semiconductors
from prova import frame,rotations
out=Path(os.environ.get('PERSEO_DIAGNOSI',Path(__file__).parent/'risultati'))
out.mkdir(parents=True,exist_ok=True)
inputs=Path(sys.argv[2])
name=sys.argv[1]
cases={'ordinaria':(15,0,False),'costi_doppi':(30,0,False),'ritardo':(15,1,False),'senza_chip':(15,0,True)}
mod,engine=market.load_reentry(inputs)
family=family_table(name)
navs={}; stats=[]

def diagnosis(m,cache):
    # The candidate set uses the last available monthly family and cluster map.
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        roster=frame(name,cache,m.days[-1])
    cal=rotations('selezione_regionale.csv',name).index
    with np.load(cache/(name+'.npz')) as bars:
        px=pd.DataFrame(bars['open'],index=pd.DatetimeIndex(bars['dates']),columns=bars['names'])
    months=[]
    for date,end in zip(cal[:-1],cal[1:]):
        sub=m.plans.loc[(m.plans.index>=date)&(m.plans.index<end)]
        if sub.empty:continue
        # The scheduled pair is formed at the first open in EU or the second local open in USA/TR.
        day=date if name=='EU' else m.days[m.days.get_loc(date)+1]
        if day not in sub.index:continue
        row=sub.loc[day]
        if pd.isna(row.a) or pd.isna(row.b):continue
        pool=roster.loc[roster.date==date,['ticker','family','cluster','known']]
        assert (pool.known<day).all()
        returns=px.loc[end].div(px.loc[day])-1
        g=pool.assign(ret=pool.ticker.map(returns)).dropna(subset=['ret'])
        if len(g)<10:continue
        a,b=returns.reindex([row.a,row.b])
        if not np.isfinite([a,b]).all():continue
        # A selected clone can represent a family even when another line supplies its universe rank.
        fa,fb=family.get(row.a,row.a),family.get(row.b,row.b)
        if not {fa,fb}.issubset(set(g.family)):continue
        best=max(a,b)
        decile=g.ret.quantile(.9)
        weight=row.quota_a_se_coppia if np.isfinite(row.quota_a_se_coppia) else .5
        in_clusters=g.cluster.isin(g.loc[g.family.isin([fa,fb]),'cluster'])
        block=g[in_clusters]
        threshold=g.ret>=decile
        top_in_same=bool((in_clusters & threshold).any())
        months.append(dict(cluster_hit=top_in_same,cluster_families=len(block),families_top_same=int((in_clusters&threshold).sum()),date=date,start=day,end=end,a=row.a,b=row.b,wa=weight,families=len(g),
              missing=len(pool)-len(g),decile=decile,best=best,hit=best>=decile,
              correct_heavy=((weight-.5)*(a-b)>0) if abs(weight-.5)>1e-8 and abs(a-b)>1e-12 else np.nan,
              gap_when_missed=max(decile-best,0),absolute_pair_spread=abs(a-b)))
    pd.DataFrame(months).to_csv(out/f'opportunita_{name}.csv',index=False)

for phase in ('full','prefix'):
    with open(work/f'{name}_{phase}.pkl','rb') as f:m,tape=pickle.load(f)
    if phase=='full':diagnosis(m,work/'corrette')
    sole=source_positions(m,family)
    ids=np.array([family.get(t,t) for t in m.q['tickers']],dtype=object)
    candidate=tape.copy()
    changes=[]
    for k in range(1,len(tape)):
        a,b=m.q['d1'][0,k],m.q['d2'][0,k]
        if a==b or min(tape[k,a],tape[k,b])<=1e-12 or sole[k-1] is None:continue
        if ids[a]==sole[k-1]:focus,other=a,b
        elif ids[b]==sole[k-1]:focus,other=b,a
        else:continue
        mass=tape[k,a]+tape[k,b]
        w=(2/3)*mass
        if candidate[k,focus]+1e-10>=w:continue
        candidate[k,focus]=w;candidate[k,other]=mass-w
        changes.append((m.days[k],m.q['tickers'][focus],round(tape[k,focus],8),round(w,8)))
    assert np.allclose(tape.sum(axis=1),candidate.sum(axis=1)) and np.allclose(candidate[:,-2:],tape[:,-2:])
    if phase=='full':
        pd.DataFrame(changes,columns=['date','ticker','old','new']).to_csv(out/f'peso_{name}.csv',index=False)
    for scenario,(fee,lag,stress) in cases.items():
      for rule,original in [('U109',tape),('peso',candidate)]:
        target=original.copy()
        if stress:
            is_chip=semiconductors(m);target[:,-2]+=target[:,is_chip].sum(axis=1);target[:,is_chip]=0.
        nav,orders,_=native.simulate(m,target,'CONTROLLO',fee,lag,0,mod,engine)
        key=(scenario,rule)
        if phase=='full':
            if rule=='U109':
                old=pd.read_csv(u110/'risultati'/f'nav_{name}.csv.gz',parse_dates=['date']).query("regola=='U109' and pb==@fee and ritardo==@lag and senza_chip==@stress").set_index('date').nav
                np.testing.assert_allclose(nav,old,atol=2e-6,rtol=0)
            navs[key]=(nav,orders)
            cut=rotations('selezione_regionale.csv',name).index
            cut=cut[cut.year==2024][0]
            for label,s in [('full',nav),('pre24',nav.loc[:cut]),('dal24',nav.loc[cut:])]:
                stats.append(dict(market=name,scenario=scenario,rule=rule,phase=label,**native.metrics(s,orders,m.plans.index)))
        else:
            nn,oo=navs[key];np.testing.assert_allclose(nav,nn.loc[nav.index],atol=2e-6,rtol=0)
            pd.testing.assert_frame_equal(oo[oo.date<=nav.index[-1]].reset_index(drop=True),orders.reset_index(drop=True),atol=2e-6,rtol=1e-10)
pd.DataFrame(stats).to_csv(out/f'metriche_{name}.csv',index=False)
nav,orders=navs['ordinaria','peso'];base,oo=navs['ordinaria','U109']
pd.concat([nav.rename('candidate'),base.rename('base')],axis=1).to_csv(out/f'nav_{name}.csv')
