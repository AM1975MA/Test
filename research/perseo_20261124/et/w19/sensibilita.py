"""Diagnosi posteriore. Sensibilità a combinazioni duplicate e blocchi di tempo comuni."""
import numpy as np,pandas as pd
from pathlib import Path
w=Path('W19');p=w/'privato'
v=pd.read_csv(p/'universi.csv').query("retro==0 and gruppo!='FULL'")
a=pd.read_csv(p/'conti.csv');b=pd.read_csv(p/'isolati.csv')
f=pd.read_csv(p/'effetti.csv')
def ckey(m):return ['gruppo','scenario']+(['area'] if m else [])
for m in ['TR','USA','EU']:
 assert (v.area==m).sum()==390
cols=['G','C','H_E0013','H_S11','R10_UNICA','S','G9','L']
risk=[];effects=[];multi=[];sm=[]
rng=np.random.default_rng(19027)
i=(rng.integers(0,34,(10000,6,1))+np.arange(6))%34;i=i.reshape(-1,36)[:,:34]
counts=np.stack([np.bincount(j,minlength=34) for j in i])
joint=v.groupby(['gruppo','scenario']).nomi.agg('|'.join).reset_index().drop_duplicates(['gruppo','nomi'])
for m in ['TR','USA','EU']:
 z=np.load('W16/'+m+'_ris.npz');d=pd.DatetimeIndex(z['dates']);years=(d[-1]-d[z['mo'][48]]).days/365.2425
 vv=v[v.area==m].copy();ix=vv[['gruppo','scenario']]
 mat=[]
 for g,s in ix.values:
  with np.load(p/'ris'/g/(m+'_'+s+'.npz')) as z:
   mo=z['mo'];ret=np.diff(np.log([z[k][mo] for k in cols]),axis=1)
   mat.append(ret)
 mat=np.array(mat)
 x=100*np.expm1(mat.sum(-1)/years)
 a0=a[a.area==m].set_index(['gruppo','scenario','metodo']).CAGR.unstack().loc[pd.MultiIndex.from_frame(ix),cols].values
 np.testing.assert_allclose(x,a0,atol=1.e-9,rtol=0.)
 obs=np.median(x[:,1:]-x[:,:1],axis=0)
 sim=[]
 for batch in np.array_split(counts,50):
  y=100*np.expm1((batch@mat.reshape(-1,34).T/years).reshape(-1,len(mat),len(cols)))
  sim.extend(np.median(y[:,:,1:]-y[:,:,:1],axis=1))
 sim=np.array(sim);sig=sim.std(0,ddof=1);radius=np.quantile(np.max(abs((sim-obs)/sig),axis=1),.95)*sig
 for j,k in enumerate(cols[1:]):multi.append([m,k,obs[j],obs[j]-radius[j],obs[j]+radius[j],(x[:,j+1]>x[:,0]+1e-10).sum()])
 for lab,tbl,distinct in [('insieme',a,joint),('isolata',b,vv.drop_duplicates(['gruppo','nomi']))]:
  q=tbl[(tbl.area==m)&(tbl.gruppo!='FULL')&tbl.scenario.str.startswith(('E','F','S'))]
  e=f[(f.area==m)&(f.gruppo!='FULL')&(f.metodo=='G')&(f.prova==lab)&f.scenario.str.startswith(('E','F','S'))]
  for dedup in [False,True]:
   t=q if not dedup else q.merge(distinct[['gruppo','scenario']],on=ckey(False))
   g=e if not dedup else e.merge(distinct[['gruppo','scenario']],on=ckey(False))
   effects.append([lab,m,int(dedup),len(g),g.delta_selettore.median(),g.delta_selettore.min(),g.delta_selettore.max(),(g.delta_selettore<-1.e-10).sum(),(g.delta_selettore>1.e-10).sum(),g.sotto_minimo.sum(),(g.nuova_scelta<0).sum(),((g.nuova_scelta<0)&(g.positivi13==13)).sum(),g.loc[g.sotto_minimo==1,'gruppo'].nunique()])
   for k,h in t.groupby('metodo'):
    if k.endswith('0'):continue
    risk.append([lab,m,int(dedup),k,len(h),h.CAGR.median(),h.CAGR.quantile(.1),h.CAGR.min(),(h.CAGR<0).sum(),h.maxDD.median(),h.Sharpe.median(),h.ordini.median(),h.costi.median(),h.loc[h.CAGR<0,'gruppo'].nunique()])
  for typ in 'EFS':
   u=e[e.scenario.str.startswith(typ)]
   sm.append([m,lab,typ,len(u),u.nuova_scelta.median(),u.delta_selettore.median(),(u.nuova_scelta<0).sum(),u.sotto_minimo.sum()])
for nm,q,head in [('deduplica',risk,'prova area deduplica metodo n mediana p10 minimo negativi medDD medSharpe medOrdini medCosti gruppi_negativi'),('conteggi',effects,'prova area deduplica n mediana_effetto minimo_effetto massimo_effetto peggiora migliora sotto_minimo negativi negativi13 gruppi_sotto_minimo'),('stress_intervalli',multi,'area metodo delta_G inf95 sup95 vittorie'),('categorie',sm,'area prova tipo n mediana_G mediana_selettore negativi sotto_minimo')]:
 tab=pd.DataFrame(q,columns=head.split());tab.to_csv(w/(nm+'.csv'),index=False,float_format='%.10g')
 if nm in ('conteggi','stress_intervalli'):print(tab.round(2).to_string(index=False))

