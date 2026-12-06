"""Confronta pesi 50/50 e abilitazione del momentum basata sullo spread delle coppie già maturate."""
import os
import pickle
import sys
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
u110=Path(os.environ.get('PERSEO_U110',Path(__file__).resolve().parents[1]/'u110'))
sys.path.insert(0,str(u110))
from rientri import market,native,work,semiconductors,family_table
from prova import frame,rotations
out=Path(os.environ.get('PERSEO_DIAGNOSI',Path(__file__).parent/'risultati'))
out.mkdir(parents=True,exist_ok=True)
name=sys.argv[1]
inputs=Path(sys.argv[2])
mod,engine=market.load_reentry(inputs)
family=family_table(name)
cases={'ordinaria':(15,0,False),'costi_doppi':(30,0,False),'ritardo':(15,1,False),'senza_chip':(15,0,True)}
def sample(m,phase):
    cal=rotations('selezione_regionale.csv',name).index
    cal=cal[cal<=m.days[-1]]
    with np.load(work/'corrette'/f'{name}.npz') as raw:
        ds=pd.DatetimeIndex(raw['dates'])
        lim=ds.searchsorted(m.days[-1],side='right')
        px=pd.DataFrame(raw['open'][:lim],index=ds[:lim],columns=raw['names'])
    history=[]
    for date,end in zip(cal[:-1],cal[1:]):
        day=date if name=='EU' else m.days[m.days.get_loc(date)+1]
        if day not in m.plans.index:continue
        row=m.plans.loc[day]
        if pd.isna(row.a) or pd.isna(row.b):continue
        w=row.quota_a_se_coppia
        if not np.isfinite(w) or abs(w-.5)<1e-10:continue
        hi,lo=(row.a,row.b) if w>.5 else (row.b,row.a)
        pair=[hi,lo]
        ret=px.loc[end,pair].div(px.loc[day,pair])-1
        if ret.notna().all():
            history.append((end,ret[hi]-ret[lo]))
    history=pd.DataFrame(history,columns=['end','spread'])
    if phase=='full':history.to_csv(out/f'storia_peso_{name}.csv',index=False)
    return history

stats=[];full={}
for phase in ('full','prefix'):
    with open(work/f'{name}_{phase}.pkl','rb') as f:m,tape=pickle.load(f)
    h=sample(m,phase)
    # The earliest usable score excludes all outcomes that mature today or later.
    score=h.set_index('end').spread.cumsum().reindex(m.days,method='ffill').shift(1)
    candidates={'U109':tape,'pari':tape.copy(),'affidabilita':tape.copy()}
    for k in range(len(tape)):
        a,b=m.q['d1'][0,k],m.q['d2'][0,k]
        if a==b or min(tape[k,a],tape[k,b])<=1e-12:continue
        mid=(tape[k,a]+tape[k,b])/2
        candidates['pari'][k,[a,b]]=mid
        if pd.isna(score.iloc[k]) or score.iloc[k]<=0:
            candidates['affidabilita'][k,[a,b]]=mid
    for scenario,(fee,lag,stress) in cases.items():
      for rule,initial in candidates.items():
        target=initial.copy()
        if stress:
            is_chip=semiconductors(m);target[:,-2]+=target[:,is_chip].sum(axis=1);target[:,is_chip]=0.
        nav,orders,_=native.simulate(m,target,'CONTROLLO',fee,lag,0,mod,engine)
        key=(scenario,rule)
        if phase=='full':
            if rule=='U109':
                old=pd.read_csv(u110/'risultati'/f'nav_{name}.csv.gz',parse_dates=['date']).query("regola=='U109' and pb==@fee and ritardo==@lag and senza_chip==@stress").set_index('date').nav
                np.testing.assert_allclose(nav,old,atol=2e-6,rtol=0)
            full[key]=(nav,orders)
            cut=rotations('selezione_regionale.csv',name).index;cut=cut[cut.year==2024][0]
            for label,s in [('full',nav),('pre24',nav.loc[:cut]),('dal24',nav.loc[cut:])]:
                stats.append(dict(market=name,scenario=scenario,rule=rule,phase=label,**native.metrics(s,orders,m.plans.index)))
        else:
            nn,oo=full[key]
            np.testing.assert_allclose(nav,nn.loc[nav.index],atol=2e-6,rtol=0)
            pd.testing.assert_frame_equal(oo[oo.date<=nav.index[-1]].reset_index(drop=True),orders.reset_index(drop=True),atol=2e-6,rtol=1e-10)
pd.DataFrame(stats).to_csv(out/f'verifica_pesi_{name}.csv',index=False)
pd.DataFrame({r:full['ordinaria',r][0] for r in candidates}).to_csv(out/f'nav_pesi_{name}.csv')
