"""Verifica di aggregati W26, proposte e parità al margine. Non utilizza funzioni W26."""
import numpy as np,pandas as pd
from pathlib import Path
from collections import Counter
P=Path('W26/privato'); R=Path('W26/riepiloghi'); out=Path(__file__).parent
a=pd.read_csv(P/'stime.csv.gz')
b=pd.read_csv(P/'stime_B.csv.gz')
stats=pd.read_csv(R/'intervalli.csv')
cat=pd.read_csv('W25/privato/universo.csv',keep_default_na=False).merge(pd.read_csv('W19/privato/settori.csv',keep_default_na=False),validate='1:1')
for src in ['storico','RETURN','HYBRID','FULL']:
 q=a if src=='storico' else b
 a[src]=(a.y-a.p_base)**2-(a.y-q['p_'+src])**2
keys=['area','g','mese']
a['settori']=a.y.where(a.H==1)
a['controllo']=a.y.where(a.H==0)
z=a.groupby(keys)[['storico','RETURN','HYBRID','FULL','settori','controllo']].mean()
z['settori']-=z.pop('controllo')
z=z.reset_index();z['insieme']=np.where(z.g=='FULL','intero','panieri')
means=z.groupby(['area','insieme','mese']).mean(numeric_only=True).groupby(level=[0,1]).mean()
rows=[];cases=[]
for m in ['TR','EU','USA']:
 tab=cat[cat.market==m].reset_index(drop=True)
 with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as c:
  d=pd.DatetimeIndex(c['dates']);op=c['open'];cl=c['close']
  np.testing.assert_array_equal(c['names'],tab.ticker)
 groups=a.g.unique();metric={};nom=0
 # Ricostruzione dalla griglia dei prezzi su due date esterne per ciascun mercato e gruppo
 for g in groups:
  f=a[(a.area==m)&(a.g==g)]
  with np.load(P/'KO'/f'{g}_{m}.npz') as w:
   days=pd.DatetimeIndex(w['dates']);start=days.searchsorted('2024-01-01')
   power=365.2425/(days[-1]-days[start]).days
   metric[g]=100*((w['DP_base'][-1]/10000)**power-(w['NP_base'][-1]/10000)**power)
   for j in (52,55):
    y=f[f.t==j].set_index('settore')
    tx=d.get_loc(pd.Timestamp(y.apertura.iloc[0]));end=d.get_loc(pd.Timestamp(y.fine.iloc[0]))
    assert d[tx-2]==pd.Timestamp(y.ultima.iloc[0])
    S=cl[tx-128:tx-1]
    ok=w['keep']&(S[-1]>0)&(((S[:-1]>0)&(S[1:]>0)).sum(axis=0)>=100)
    picks=np.unique(w['raw'][j,9:])
    rate=np.where((op[tx]>0)&(op[end]>0),100*(op[end]/op[tx]-1),np.nan)
    f0=pd.DataFrame({'settore':tab.settore,'fam':tab.family,'y':rate,'H':np.isin(np.arange(len(tab)),picks)})
    f0=f0.loc[ok & ~tab.settore.isin(['','metalli_preziosi'])]
    mean=f0.groupby(['settore','fam']).y.mean().groupby('settore').mean()
    assert set(mean.index)==set(y.index)
    np.testing.assert_allclose(mean,y.loc[mean.index].y,atol=1.e-10,rtol=0.)
    np.testing.assert_array_equal(f0.groupby('settore').H.any(),y.loc[mean.index].H)
    nom+=len(y)
  if m!='TR':continue
  with np.load(P/'base'/f'{g}_TR.npz') as w:
   for j,rx,lab in [(52,'^(?:msci|ftse) korea ','Corea'),(55,'gold miners|commodity producers gold','Auriferi')]:
    yes=tab.indice.str.contains(rx).values
    for i,name in enumerate(['UNICA','E0013','E0414','S11','nessuno'],9):
     rem=[x for x in range(13) if x!=i]
     pairs=[tuple(sorted(w['raw'][j,k])) for k in rem];cnt=Counter(pairs);v=np.zeros(len(tab)+2)
     ids=w['ids'];weights=w['w']
     for p,k in zip(pairs,rem):
      np.add.at(v,ids[k,j],weights[k,j]/(cnt[p]*len(cnt)))
     v=v[:-2];top=sorted(v,reverse=True)
     take=w['D_ids'][w['h'][j]] if i==13 else w['no_H_'+name][j]
     np.testing.assert_allclose(np.r_[v,0,0][take],top[:2],rtol=0.,atol=1.e-14)
     fxd=v>top[1]+1.e-14;tie=(np.abs(v-top[1])<=1.e-14)&(v>0)
     left=2-fxd.sum()
     lo=(fxd&yes).sum()+max(0,left-(tie&~yes).sum())
     hi=(fxd&yes).sum()+min((tie&yes).sum(),left)
     cases.append([lab,name,g!='FULL',lo,np.isin(take,np.where(yes)[0]).sum(),hi])
 print(m,nom)
 means.loc[(m,'panieri'),'CAGR_DP_NP']=np.median([val for k,val in metric.items() if k!='FULL'])
 means.loc[(m,'intero'),'CAGR_DP_NP']=metric['FULL']
for row in stats.itertuples():
 assert abs(means.loc[(row.area,row.insieme),row.metrica]-row.stima)<1.e-8
assert len(stats)==36
c=pd.DataFrame(cases,columns='tema rimosso panieri minimo storico massimo'.split()).groupby(['tema','rimosso','panieri']).sum()
c.to_csv(out/'spareggi.csv')
print(c)
