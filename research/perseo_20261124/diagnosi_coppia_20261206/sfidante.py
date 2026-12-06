"""Verifica predittiva della sostituzione di una sola gamba, prima del replay del portafoglio."""
import os
import pickle
import sys
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
u110=Path(os.environ.get('PERSEO_U110',Path(__file__).resolve().parents[1]/'u110'))
sys.path.insert(0,str(u110))
from rientri import family_table,work
from prova import frame,rotations
from panel import fit
out=Path(os.environ.get('PERSEO_DIAGNOSI',Path(__file__).parent/'risultati'))
out.mkdir(parents=True,exist_ok=True)
name=sys.argv[1]
family=family_table(name)
with open(work/f'{name}_full.pkl','rb') as f:m,_=pickle.load(f)
with warnings.catch_warnings():
    warnings.simplefilter('ignore',RuntimeWarning)
    panel,audit=fit(frame(name,work/'corrette',m.days[-1]))
assert (audit.last_training_end<audit.date).all()
with np.load(work/'corrette'/f'{name}.npz') as raw:
    px=pd.DataFrame(raw['open'],index=pd.DatetimeIndex(raw['dates']),columns=raw['names'])
hist=[]
for month in pd.read_csv(out/f'opportunita_{name}.csv',parse_dates=['date','start','end']).itertuples():
    row=m.plans.loc[month.start]
    # Keep the ordinary higher-weight leg; ties have no designated lower-weight leg.
    if not np.isfinite(row.quota_a_se_coppia) or np.isclose(row.quota_a_se_coppia,.5):continue
    heavy,light=(row.a,row.b) if row.quota_a_se_coppia>.5 else (row.b,row.a)
    g=panel.loc[panel.date==month.date].dropna(subset=['forecast']).set_index('family')
    keep,replace=(family.get(t,t) for t in (heavy,light))
    if keep not in g.index or replace not in g.index:continue
    domain=g.loc[~g.cluster.isin(g.loc[[keep,replace],'cluster'])]
    if domain.empty:continue
    challenger=domain.sort_values(['forecast','ticker'],ascending=[False,True]).iloc[0]
    active=challenger.forecast>g.at[replace,'forecast']
    if not active:continue
    syms=[heavy,light,challenger.ticker]
    assert (g.known<month.start).all()
    # Read outcomes only after ticker and switch decision have been frozen.
    move=px.loc[month.end,syms].div(px.loc[month.start,syms])-1
    hist.append(dict(start=month.start,old=light,new=challenger.ticker,forward_challenger=move.iloc[2],forward_incumbent=move.iloc[1],
        terminal_advantage=move.iloc[2]-move.iloc[1],hit_before=month.hit,hit_after=(max(move.iloc[0],move.iloc[2])>=month.decile) if np.isfinite(move.iloc[2]) else np.nan))
pd.DataFrame(hist).to_csv(out/f'sfidante_{name}.csv',index=False)
