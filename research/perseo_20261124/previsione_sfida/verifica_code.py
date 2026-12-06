"""Perdita, copertura e distinzione fra le due code sulle stesse origini."""
import argparse
from math import comb
from pathlib import Path
import numpy as np
import pandas as pd
from dati import MARKETS,save
from analisi_sfida import block_intervals

TAIL={'UNIFORME':('uniform','uniform'),'VOL_DECILE':('vol_upper','vol_lower'),
      'DISPERSIONE':('dispersion','dispersion'),'DIREZIONE':('dir_upper','dir_lower')}


def cover(labels,selected):
    v=labels.loc[selected].to_numpy()
    if np.any(v==1):return 1.
    tied=(labels>0)&(labels<1)
    if not tied.any() or not (v>0).any():return 0.
    n=int(tied.sum());slots=int(np.rint(labels[tied].sum()));take=int((v>0).sum())
    return 1-comb(n-slots,take)/comb(n,take)


def run(out):
    data=pd.read_csv(out/'previsioni_decili_full.csv.gz',parse_dates=['date','end'])
    records=[];leaders=[];conditional=[];coverage=[]
    for (m,date),raw in data.groupby(['market','date']):
        raw=raw.sort_values('ticker').set_index('ticker')
        observed=raw.upper.notna()
        coverage.append(dict(market=m,date=date,n=len(raw),completed=observed.sum(),end=raw.end.iloc[0]))
        if not observed.any():continue
        obs=raw[observed]
        extreme=obs.upper+obs.lower
        directional=(obs.upper*(1-obs.conditional)**2+obs.lower*obs.conditional**2).sum()/extreme.sum()
        conditional.append(dict(market=m,date=date,direction_brier=directional,delta=directional-.25))
        for set_name in ['UNIVERSO','ROSA3']:
            pool=raw if set_name=='UNIVERSO' else raw[raw['rank']>0]
            if set_name=='ROSA3' and (len(pool)!=3 or pool.upper.isna().any()):continue
            g=pool[pool.upper.notna()]
            for method,(hi,lo) in TAIL.items():
                p=g[hi];q=g[lo];u=g.upper;b=g.lower
                loss=u*(1-p)**2+(1-u)*p**2
                log=-u*np.log(p)-(1-u)*np.log1p(-p)
                low_loss=b*(1-q)**2+(1-b)*q**2
                records.append(dict(market=m,date=date,group=set_name,method=method,n=len(g),brier=loss.mean(),
                                    logloss=log.mean(),low_brier=low_loss.mean(),forecast=p.mean(),observed=u.mean()))
                # Rank all names available at formation. Never replace a missing future outcome.
                sel=pool[hi].sort_values(ascending=False,kind='stable').index[:3]
                if method=='UNIFORME' or pool.loc[sel,'upper'].isna().any():continue
                one=sel[0]
                leaders.append(dict(market=m,date=date,group=set_name,method=method,first=one,first_upper=raw.at[one,'upper'],
                                    first_lower=raw.at[one,'lower'],coverage=cover(obs.upper,sel)))
    d=pd.DataFrame(records);l=pd.DataFrame(leaders);cond=pd.DataFrame(conditional);cov=pd.DataFrame(coverage)
    save(d,out/'decili_per_piano.csv.gz');save(l,out/'decili_prime_scelte.csv.gz');save(cov,out/'decili_copertura.csv')
    summaries=[]
    for period,g in [('valutabile',d),('pre2024',d[d.date.dt.year<2024]),('dal2024',d[d.date.dt.year>=2024]),('senza2025',d[d.date.dt.year!=2025])]:
        v=g.groupby(['market','group','method']).agg(n=('date','size'),brier=('brier','mean'),logloss=('logloss','mean'),
                bottom_brier=('low_brier','mean'),forecast=('forecast','mean'),observed=('observed','mean')).reset_index()
        for ref in ('UNIFORME','VOL_DECILE'):
            comp=v[v.method==ref].set_index(['market','group']).brier
            v['skill_'+ref]=1-v.brier.to_numpy()/comp.reindex(pd.MultiIndex.from_frame(v[['market','group']])).to_numpy()
        summaries.append(v.assign(period=period))
    save(pd.concat(summaries),out/'metriche_decili.csv')
    save(l.groupby(['market','group','method']).agg(plans=('date','size'),n_top=('first_upper','sum'),
        n_bottom=('first_lower','sum'),shortlist_hits=('coverage','sum')).reset_index(),out/'esiti_prime_scelte.csv')
    for section,g in d.groupby('group'):
        wide=g.pivot(index=['market','date'],columns='method',values='brier')
        groups={(m,method,ref):(wide.loc[m,method]-wide.loc[m,ref]).rename('delta').reset_index()
                for m in MARKETS for method in ('DISPERSIONE','DIREZIONE') for ref in ('UNIFORME','VOL_DECILE')}
        save(block_intervals(groups,['market','method','benchmark']),out/f'intervalli_decili_{section}.csv')
    save(block_intervals({(m,):g[['date','delta']] for m,g in cond.groupby('market')},['market']),out/'intervalli_segno_estremo.csv')


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('out',type=Path);run(a.parse_args().out)
