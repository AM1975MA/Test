"""Calcoli appaiati per conto e per modello. Un blocco di 91 per variante."""
from pathlib import Path
import numpy as np,pandas as pd
T=Path('tmp200');O=Path('et200/out')
mod=['UNICA','UO','X'];sc=['base','costo','ritardo','congiunto'];variants='ABCDE'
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
 return a.reshape(5,91,3,4,-1),ln.reshape(5,91,3,4,34),years,d[months[:-1]]
def pressure(n,vol,loc):
 z=np.load(T/(n+'.npz'));fills=z['fills'];sizes=z['sizes'];edges=np.r_[0,np.cumsum(sizes.ravel())]
 diag=np.empty((len(sizes),3,5))
 for j,b in np.ndindex(len(sizes),3):
  i=np.ravel_multi_index((j,b,0),sizes.shape);f=fills[edges[i]:edges[i+1]]
  k=f['day'].astype(int);id0=f['id'].astype(int);l=loc[id0];assert (l>=0).all()
  keys=k*vol.shape[1]+l;uniq,inverse=np.unique(keys,return_inverse=True)
  days,id1=divmod(uniq,vol.shape[1]);ratio=np.bincount(inverse,weights=abs(f['qty']))/vol[days,id1]
  assert np.isfinite(ratio).all()
  diag[j,b]=[len(uniq),(ratio>.10+1e-10).sum(),(ratio>1+1e-10).sum(),ratio.max(),(np.bincount(inverse,weights=np.maximum(f['qty'],0))/vol[days,id1]>1+1e-10).sum()]
 info=z['info'][:,:,0];v=z['nav'][:,:,0,-1]
 return np.concatenate([diag,info[...,[5,6,7,8,9,11]],v[...,None]],axis=-1).reshape(5,91,3,-1)
def bands(ln,yr):
 def calc(mat):
  x=np.expm1((mat@ln[:,:,:,0].reshape(-1,34).T).reshape(len(mat),5,91,3)/yr)
  dx=x[:,1:]-x[:,0:1]
  return np.stack((dx[:,:,90],np.median(dx[:,:,:90],2)),2)
 delta=calc(np.ones((1,34)))[0];rows=[]
 for L in [6,3,12]:
  rng=np.random.default_rng(20261226+L);ix=((rng.integers(34,size=(4000,(33+L)//L,1))+np.arange(L))%34).reshape(4000,-1)[:,:34]
  mat=np.vstack([np.bincount(h,minlength=34) for h in ix]);res=calc(mat);sd=res.std(0,ddof=1)
  crit=np.quantile((abs(res-delta)/np.where(sd>1.e-13,sd,np.inf)).max((1,2,3)),.95)
  for j,h,b in np.ndindex(delta.shape):
   a=delta[j,h,b];w=crit*sd[j,h,b];rows.append([L,variants[j+1],['catalogo','panieri'][h],mod[b],a,a-w,a+w,crit,int(sd[j,h,b]<1.e-13)])
 export('bande',rows,'mesi variante gruppo modello delta basso alto critico invariante')
def run():
 z=np.load(T/'olc.npz');vol=z['raw'][:,:,4];loc=np.full(1850,-1);loc[z['ids']]=np.arange(len(z['ids']))
 rows=[];li=[];pairs=[];priv=[];details=[];mo=[];impact=[]
 for n in ['L','A','D2_TR','D2_EU','D2_USA']:
  m,ln,yr,d=load(n)
  if n=='L':bands(ln,yr)
  if n in ('L','A'):press=pressure(n,vol,loc)
  for a,k in enumerate(variants):
   for j,b in np.ndindex(91,3):priv.append([n,k,j,mod[b],*m[a,j,b,0]])
   for group,h in [('catalogo',slice(90,91)),('panieri',slice(90))]:
    med=np.median(m[a,h],0)
    for b,f in enumerate(mod):
     if n in ('L','A'):li.append([n,k,group,f,*np.median(press[a,h,b],0)])
     for r,s in enumerate(sc):rows.append([n,k,group,f,s,*med[b,r]])
   if not a:continue
   dg=m[a,...,0]-m[0,...,0];dd=m[a,...,1]-m[0,...,1];y=ln[a,:,:,0]-ln[0,:,:,0];ordered=np.sort(y,axis=-1)
   net3=np.expm1(y.sum(-1)-np.maximum(ordered[:,:,-3:],0.).sum(-1));rev=np.expm1(ordered[:,:,3:].sum(-1))
   vals=np.concatenate((dg,dd,dg[:,:,1:].min(-1)[...,None],dd.max(-1)[...,None],net3[...,None],rev[...,None]),-1)
   ok=lambda v: (v[...,0]>=.01-1e-12)&(v[...,8]>=-1e-12)&(v[...,9]<=.01+1e-12)&(v[...,10]>1e-12)
   for b,f in enumerate(mod):
    for j in range(91):details.append([n,k,f,j,*vals[j,b],int(ok(vals[j,b]))])
    for group,h in [('catalogo',slice(90,91)),('panieri',slice(90))]:
     x=vals[h,b];q=np.median(x,0);up=(x[:,0]>1e-12).sum();dn=(x[:,0]<-1e-12).sum()
     pairs.append([n,k,f,group,len(x),*q,int(ok(q)),up,dn,len(x)-up-dn,ok(x).sum(),int(ok(vals[90,b]) and sum(vals[:90,b,0]>1e-12)>45)])
    if n=='L':
     t=y[90,b];worst=int(t.argmin());best=int(t.argmax())
     impact.append([k,f,str(d[worst])[:7],np.expm1(t[worst]),str(d[best])[:7],np.expm1(t[best]),np.expm1(t.sum()),np.expm1(t.sum()-t[worst]),sum(t>1.e-12),sum(t< -1.e-12)])
  if n=='L':
   for b,f in enumerate(mod):
    for t,date in enumerate(d):mo.append([str(date)[:7],f,*np.expm1(ln[:,90,b,0,t])])
 c='cagr calo sharpe sortino ordini stop costi avvisi'
 cc='slot oltre10 oltre100 massimo acquistiOltre100 giorni cassa ridotti tagli rinvii controvaloreTagli finale'
 dx='base costo ritardo congiunto ddBase ddCosto ddRitardo ddCongiunto minStress maxDD senza3 senza3Peggiori passa'
 export('metriche',rows,'conto variante gruppo modello scenario '+c)
 export('volume',li,'conto variante gruppo modello '+cc)
 export('confronti',pairs,'conto variante modello gruppo n '+dx+' superiori inferiori pari promossi superaCatalogoEMaggioranza')
 export('repliche',priv,'conto variante j modello '+c,T)
 export('appaiati',details,'conto variante modello indice '+dx,T)
 export('mesi',mo,'mese modello A B C D E')
 export('dipendenza',impact,'variante modello peggiore relativoPeggiore migliore relativoMigliore totale senzaPeggiore mesiPositivi mesiNegativi')
if __name__=='__main__':run()
