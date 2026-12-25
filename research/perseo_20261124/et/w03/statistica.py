import numpy as np,pandas as pd
from pathlib import Path
w=Path('W03')
areas=['TR','USA','EU']
def get(tag):
 return pd.concat([pd.read_csv(w/f'{tag}_{m}.csv',float_precision='round_trip') for m in areas],ignore_index=True)
a=get('mesi').query('scenario=="base"')
e=get('log_extra')
s=get('selezioni');z=get('rango')
x=a.pivot(index='mese',columns=['area','metodo'],values='log')
for m in areas:
 ext=e[e.area==m].pivot(index='mese',columns='metodo',values='log')
 for t in ('RC','EL','E','R'):
  if (m,t) in x:np.testing.assert_allclose(x[m,t],ext[t],rtol=0,atol=1.e-10)
  x[m,t]=ext[t]
assert len(x)==55 and not x.isna().any().any()
y=1676/365.2425
def cg(v):return 100*np.expm1(v/y)
rows=[];years=[];diag=[]
for b in (6,3,12):
 size=50000;g=np.random.default_rng(20261225+b)
 idx=((g.integers(55,size=(size,54//b+1,1))+np.arange(b))%55).reshape(size,-1)[:,:55]
 counts=np.zeros((size,55));np.add.at(counts,(np.arange(size)[:,None],idx),1)
 for family,keys in [('primaria',['T','P','E']),('ulteriore',['RC'])]:
  cols=[(m,k) for m in areas for k in keys]
  u=np.array([x[m,k] for m,k in cols]).T
  v=np.array([x[m,'R'] for m,k in cols]).T
  d=cg(u.sum(0))-cg(v.sum(0));samples=cg(counts@u)-cg(counts@v)
  sd=samples.std(0,ddof=1);crit=np.quantile(np.max(abs((samples-d)/sd),axis=1),.95)
  c=counts@(u-v);std=c.std(0,ddof=1);ref=(u-v).sum(0)
  ma=((c-ref)/std).max(1)
  for j,(m,k) in enumerate(cols):
   pc=(1+sum(ma>=ref[j]/std[j]))/(1+size)
   rows.append([family,m,k,b,d[j],d[j]-crit*sd[j],d[j]+crit*sd[j],pc,*np.percentile(samples[:,j],[2.5,97.5])])
for m in areas:
 for k in ('R','T','P','E','N','D','RC','EL'):
  a1=x[m,k];v=x[m,'R'];d=a1-v
  for yy,g in a1.groupby(a1.index.str[:4]):years.append([m,k,yy,len(g),100*np.expm1(g.sum()),100*np.expm1(v.loc[g.index].sum())])
  if k not in ('RC','EL'):
   f=z.query('area==@m and metodo==@k')
   t=s.query('area==@m and metodo==@k')
   base=s.query('area==@m and metodo=="R"')
   j=np.stack([f.rango1,f.rango2],1);p=f[['pct1','pct2']].values
   equal=[len(set(u)&set(r)) for u,r in zip(t[['a','b']].values,base[['a','b']].values)]
   assert len(equal)==55 and (t.data.values==base.data.values).all()
   diag.append([m,k,len(f),np.isfinite(j).sum(),p.mean()*100,(p>=.9).sum(),(j<=2).sum(),(j<=2).all(1).sum(),equal.count(2),equal.count(1),equal.count(0),sum(d>1.e-10),sum(d< -1.e-10),cg(a1.sum()-a1.nlargest(3).sum()),cg(v.sum()+d.sum()-d.nlargest(3).sum())-cg(v.sum()),' '.join(d.nlargest(3).index)])
pd.DataFrame(rows,columns='famiglia area metodo blocchi delta min95 max95 p_unilaterale_corretto pct025 pct975'.split()).to_csv(w/'bande.csv',index=False)
pd.DataFrame(years,columns='area metodo anno mesi rendimento riferimento'.split()).to_csv(w/'anni.csv',index=False)
pd.DataFrame(diag,columns='area metodo gruppi osservati percentile decile top2 entrambi uguali uno zero vinti persi senza3 delta_senza3 mesi_relativi'.split()).to_csv(w/'qualita.csv',index=False)
for tag in ('risultati','robustezza'):
 get(tag).to_csv(w/(tag+'.csv'),index=False)
for tag in ('interni','conti_interni','audit','fit'):
 t=get(tag)
 if tag=='interni':assert len(t)==6479 and min(t.gap1.min(),t.gap2.min())>=5
 if tag=='conti_interni':assert len(t)==1980 and t.gap.min()>=5 and t.finestre.min()>=12
 if tag=='audit':assert len(t)==195 and t.scarti.sum()==0
 print(tag,t.groupby('area').size().values,t.select_dtypes('number').min().to_dict())
