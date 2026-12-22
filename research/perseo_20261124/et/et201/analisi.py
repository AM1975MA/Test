"""Calcoli appaiati per conto e per modello. Un blocco di 91 per variante."""
from pathlib import Path
import numpy as np,pandas as pd
T=Path('tmp201');O=Path('et201/out')
mod=['UNICA','UO','X'];sc=['base','costo','ritardo','congiunto'];variants='AHM'
def export(n,r,c,folder=O):
 pd.DataFrame(r,columns=c.split()).to_csv(folder/(n+'.csv'),index=False,float_format='%.12g')
def load(n):
 z=np.load(T/(n+'.npz'));d=pd.DatetimeIndex(z['dates']);months=z['mesi'][24:];start=months[0]
 years=(d[-1]-d[start]).days/365.2425
 if n.startswith('D2'):
  nav=z['nav'][z['pointers']];y=z['y'];info=y[...,[11,14,13,75]]
 else:
  nav=z['nav'];info=z['info'][...,[0,1,3,4]]
 ln=np.diff(np.log(nav[...,months]),axis=-1);r=np.expm1(ln)
 v=nav[...,start:];g=(v[...,-1]/v[...,0])**(1/years)-1;dd=1-(v/np.maximum.accumulate(v,-1)).min(-1)
 avg=np.sqrt(12)*r.mean(-1);sh=avg/r.std(-1,ddof=1);so=avg/np.sqrt((np.minimum(0,r)**2).mean(-1))
 if n.startswith('D2'):
  np.testing.assert_allclose(g,y[...,9],rtol=0,atol=1.e-12)
  np.testing.assert_allclose(dd,y[...,10],rtol=0,atol=1.e-12)
  np.testing.assert_allclose(ln,y[...,41:75],rtol=0,atol=1.e-12)
  print(n,len(z['pointers'].ravel())*4,len(z['sizes'].ravel()),len(z['fills']),z['check'][:,1].max())
 a=np.concatenate((np.stack((g,dd,sh,so),-1),info),axis=-1)
 return a.reshape(3,91,3,4,-1),ln.reshape(3,91,3,4,34),years,d[months[:-1]]
# Otto confronti su ciascun conto.
pair=[(0,b,0) for b in (1,2)]+[(a,b,b) for a in (1,2) for b in range(3)]
def bande(paths,yr):
 def calc(mat):
  cols=[]
  for ln in paths:
   x=np.expm1((mat@ln[:,:,:,0].reshape(-1,34).T).reshape(len(mat),3,91,3)/yr)
   for a,b,c in pair:
    dif=x[:,a,:,b]-x[:,0,:,c]
    cols.extend([dif[:,90],np.median(dif[:,:90],axis=1)])
  return np.stack(cols,1)
 base=calc(np.ones((1,34)))[0];out=[]
 for L in [6,3,12]:
  rng=np.random.default_rng(20261227+L);ix=((rng.integers(34,size=(12000,(33+L)//L,1))+np.arange(L))%34).reshape(12000,-1)[:,:34]
  mat=np.vstack([np.bincount(h,minlength=34) for h in ix])
  boot=np.vstack([calc(x) for x in np.array_split(mat,24)]);sd=boot.std(0,ddof=1)
  crit=np.quantile((abs(boot-base)/np.where(sd>1.e-13,sd,np.inf)).max(1),.95)
  j=0
  for n in ('L','P'):
   for a,b,c in pair:
    for group in ('catalogo','panieri'):
     w=sd[j]*crit;out.append([L,n,variants[a],mod[b],mod[c],group,base[j],base[j]-w,base[j]+w,crit]);j+=1
 export('bande',out,'blocco conto variante modello riferimento gruppo delta basso alto critico')
def run():
 rows=[];pairs=[];priv=[];omit=[];months=[];paths=[]
 for n in ['L','P','D2_TR','D2_EU','D2_USA']:
  m,ln,yr,d=load(n)
  dates=d.strftime('%Y-%m')
  if n in ('L','P'):
   paths.append(ln);years=yr
   for a,b,t in np.ndindex(3,3,34):months.append([n,variants[a],mod[b],dates[t],np.expm1(ln[a,90,b,0,t])])
  for a,b,s in np.ndindex(3,3,4):
   for j,h in [('catalogo',slice(90,None)),('panieri',slice(None,90))]:
    rows.append([n,variants[a],mod[b],j,sc[s],*np.median(m[a,h,b,s],axis=0)])
  for a,b,c in pair:
   dg=m[a,:,b,:,0]-m[0,:,c,:,0];dd=m[a,:,b,:,1]-m[0,:,c,:,1]
   y=ln[a,:,b,0]-ln[0,:,c,0];ordered=np.sort(y,axis=-1);net=y.sum(-1)
   net3=np.expm1(net-np.maximum(ordered[:,-3:],0.).sum(-1))
   v=np.column_stack((dg,dd,dg[:,1:].min(-1),dd.max(-1),net3,np.expm1(net-y[:,dates.get_loc('2026-02')]),np.expm1(net-ordered[:,-1]),np.expm1(net-ordered[:,0]),np.expm1(net)))
   passes=(dg[:,0]>=.01-1e-12)&(v[:,8]>=-1e-12)&(v[:,9]<=.01+1e-12)&(net3>1.e-12)
   for j in range(91):priv.append([n,variants[a],mod[b],mod[c],j,*v[j],int(passes[j])])
   for group,h in [('catalogo',slice(90,None)),('panieri',slice(None,90))]:
    pairs.append([n,variants[a],mod[b],mod[c],group,*np.median(v[h],axis=0),sum(dg[h,0]>1.e-12),sum(passes[h]),int(passes[90] and sum(dg[:90,0]>1.e-12)>45)])
   for t,dt in enumerate(dates):
    omit.append([n,variants[a],mod[b],mod[c],dt,np.expm1(y[90,t]),np.expm1(net[90]-y[90,t]),np.median(np.expm1(net[:90]-y[:90,t]))])
 export('metriche',rows,'conto variante modello gruppo scenario cagr calo sharpe sortino ordini stop costi avvisi')
 cols='conto variante modello riferimento ';vcols='delta costo ritardo congiunto ddBase ddCosto ddRitardo ddCongiunto stressPeggiore rischioAggiunto senza3 senzaFeb26 senzaMigliore senzaPeggiore totale '
 export('appaiati',priv,cols+'j '+vcols+'passa',T)
 export('confronti',pairs,cols+'gruppo '+vcols+'superiori passaSingoli passaEconomico')
 export('omissioni',omit,cols+'mese relativo senzaMese senzaMeseMediana')
 export('mesi',months,'conto variante modello mese rendimento')
 bande(paths,years)
 df=pd.read_csv(O/'partenze.csv');df=df[(pd.to_datetime(df.fine)-pd.to_datetime(df.inizio)).dt.days<380]
 tab=[]
 for (n,s),g in df.groupby(['conto','scenario']):
  t=g.pivot(index=['inizio','fine'],columns='modello',values='rendimento')
  assert len(t)==23
  feb=(t.index.get_level_values(0)<'2026-02-02')&(t.index.get_level_values(1)>='2026-03-02')
  for b in ['UO','X']:
   x=t[b]-t.UNICA
   for lab,y in [('totale',x),('conFeb26',x[feb]),('senzaFeb26',x[~feb])]:
    tab.append([n,s,b,lab,len(y),sum(y>1.e-12),sum(abs(y)<=1.e-12),y.median(),y.min(),y.max()])
 export('finestre',tab,'conto scenario modello periodo n superiori pari differenzaMediana minimo massimo')
if __name__=='__main__':run()
