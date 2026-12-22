"""Calcoli appaiati per conto e per modello. Un blocco di 91 per variante."""
from pathlib import Path
import numpy as np,pandas as pd
T=Path('tmp205');O=Path('et205/out')
mod=['X'];sc=['base','costo','ritardo','congiunto'];variants='ACVST'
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
 return a.reshape(5,91,1,4,-1),ln.reshape(5,91,1,4,34),years,d[months[:-1]]
# Quattro confronti su ciascun conto.
pair=[(a,b,b) for a in (1,2,3,4) for b in range(1)]
def bande(paths,yr,extra=False):
 tasks=[(3,0,0)] if extra else pair
 def calc(mat):
  cols=[]
  for ln in paths:
   x=np.expm1((mat@ln[:,:,:,0].reshape(-1,34).T).reshape(len(mat),5,91,1)/yr)
   for a,b,c in tasks:
    dif=x[:,a,:,b]-x[:,2 if extra else 0,:,c]
    cols.extend([dif[:,90],np.median(dif[:,:90],axis=1)])
  return np.stack(cols,1)
 base=calc(np.ones((1,34)))[0];out=[]
 for L in [6,3,12]:
  rng=np.random.default_rng(20270101+L);ix=((rng.integers(34,size=(12000,(33+L)//L,1))+np.arange(L))%34).reshape(12000,-1)[:,:34]
  mat=np.vstack([np.bincount(h,minlength=34) for h in ix])
  boot=np.vstack([calc(x) for x in np.array_split(mat,24)]);sd=boot.std(0,ddof=1)
  crit=np.quantile((abs(boot-base)/np.where(sd>1.e-13,sd,np.inf)).max(1),.95)
  j=0
  for n in ('L','P'):
   for a,b,c in tasks:
    for group in ('catalogo','panieri'):
     w=sd[j]*crit;out.append([L,n,variants[a],mod[b],'V' if extra else mod[c],group,base[j],base[j]-w,base[j]+w,crit]);j+=1
 export('bande_sv' if extra else 'bande',out,'blocco conto variante modello riferimento gruppo delta basso alto critico')
def run():
 tasks=pair
 rows=[];pairs=[];priv=[];omit=[];months=[];paths=[]
 for n in ['L','P','D2_TR','D2_EU','D2_USA']:
  m,ln,yr,d=load(n)
  dates=d.strftime('%Y-%m')
  if n in ('L','P'):
   paths.append(ln);years=yr
   for a,b,t in np.ndindex(5,1,34):months.append([n,variants[a],mod[b],dates[t],np.expm1(ln[a,90,b,0,t])])
  for a,b,s in np.ndindex(5,1,4):
   for j,h in [('catalogo',slice(90,None)),('panieri',slice(None,90))]:
    rows.append([n,variants[a],mod[b],j,sc[s],*np.median(m[a,h,b,s],axis=0)])
  for a,b,c in tasks:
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
 bande(paths,years,True)
if __name__=='__main__':run()
