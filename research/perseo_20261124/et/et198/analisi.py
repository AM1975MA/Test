from pathlib import Path
import numpy as np,pandas as pd
T=Path('tmp198');O=Path('et198/out')
mod=['UNICA','UO','X'];sc=['base','costo','ritardo','congiunto']
def export(n,r,c,folder=O):
 pd.DataFrame(r,columns=c.split()).to_csv(folder/(n+'.csv'),index=False,float_format='%.12g')
def load(n):
 z=np.load(T/(n+'.npz'));nav=z['nav'];start=int(z['start']);d=pd.DatetimeIndex(z['dates']);years=(d[-1]-d[start]).days/365.2425
 months=z['mesi'][24:];ln=np.diff(np.log(nav[...,months]),axis=-1);r=np.expm1(ln)
 v=nav[...,start:];g=(v[...,-1]/10000)**(1/years)-1;dd=1-(v/np.maximum.accumulate(v,-1)).min(-1)
 avg=np.sqrt(12)*r.mean(-1);sh=avg/r.std(-1,ddof=1);so=avg/np.sqrt((np.minimum(0,r)**2).mean(-1))
 a=np.concatenate((np.stack((g,dd,sh,so,v[...,-1]),-1),z['info']),axis=-1)
 return a,ln,years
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
 return diag
def bands(ln,yr,which):
 # Hanno in comune il calendario, anche per la mediana dei panieri.
 def comp(x):
  if which==198:
   return np.stack([r for j in ('Q','S') for r in (x[j][:,90]-x['L'][:,90],np.median(x[j][:,:90]-x['L'][:,:90],1))],1)
  a=x['L199'];b=x['L']
  return np.stack([a[:,90]-b[:,90],np.median(a[:,:90]-b[:,:90],1),a[:,90]-np.median(a[:,91:181],1)],1)
 names=['Q-L catalogo','Q-L panieri','S-L catalogo','S-L panieri'] if which==198 else ['H-L catalogo','H-L panieri','H-P catalogo']
 def calc(mat):
  return comp({k:np.expm1((mat@ln[k][:,:,0].reshape(-1,34).T).reshape(len(mat),-1,3)/yr) for k in (['L','Q','S'] if which==198 else ['L','L199'])})
 delta=calc(np.ones((1,34)))[0];rows=[]
 for L in [6,3,12]:
  rng=np.random.default_rng(20261225+L);ix=((rng.integers(34,size=(4000,(33+L)//L,1))+np.arange(L))%34).reshape(4000,-1)[:,:34]
  mat=np.vstack([np.bincount(h,minlength=34) for h in ix]);res=calc(mat);sd=res.std(0,ddof=1)
  crit=np.quantile((abs(res-delta)/np.where(sd>1.e-13,sd,np.inf)).max((1,2)),.95)
  for j,b in np.ndindex(delta.shape):
   a=delta[j,b];w=crit*sd[j,b];rows.append([L,*names[j].split(),mod[b],a,a-w,a+w,crit])
 export('bande'+str(which),rows,'mesi confronto gruppo modello delta basso alto critico')
def run():
 z=np.load(T/'olc.npz');vol=z['raw'][:,:,4];loc=np.full(1850,-1);loc[z['ids']]=np.arange(len(z['ids']))
 rows=[];li=[];pairs=[];ln={};m={};priv=[];details=[];mo=[]
 for n in ['A','L','Q','S','Qd','Sd','A199','L199']:
  a,y,yr=load(n);m[n]=a;ln[n]=y;press=pressure(n,vol,loc)
  for j,b in np.ndindex(len(a),3):priv.append([n,j,mod[b],*a[j,b,0],*press[j,b]])
  for group,h in [('catalogo',slice(90,91)),('panieri',slice(90))]+([('casuali',slice(91,181))] if '199' in n else []):
   med=np.median(a[h],0);u=np.median(press[h],0)
   for b,k in enumerate(mod):
    li.append([n,group,k,*u[b]])
    for r,s in enumerate(sc):rows.append([n,group,k,s,*med[b,r]])
 for left,right in [('L','A'),('Q','L'),('S','L'),('S','Q'),('Qd','L'),('Sd','L'),('L199','L'),('A199','A'),('L199','L199'),('A199','A199')]:
  for group,i,j in ([('casuali',slice(90,91),slice(91,181))] if left==right else [('catalogo',slice(90,91),slice(90,91)),('panieri',slice(90),slice(90))]):
   dg=m[left][i,:,:,0]-m[right][j,:,:,0];dd=m[left][i,:,:,1]-m[right][j,:,:,1]
   y=ln[left][i,:,0]-ln[right][j,:,0];sorted_y=np.sort(y,axis=-1)
   net3=np.expm1(y.sum(-1)-np.maximum(sorted_y[:,:,-3:],0.).sum(-1))
   rev=np.expm1(sorted_y[:,:,3:].sum(-1))
   vals=np.concatenate((dg,dd,dg[:,:,1:].min(-1)[...,None],dd.max(-1)[...,None],net3[...,None],rev[...,None]),-1)
   ok=lambda v: (v[...,0]>=.01-1e-12)&(v[...,8]>=-1e-12)&(v[...,9]<=.01+1e-12)&(v[...,10]>1e-12)
   for b,k in enumerate(mod):
    x=vals[:,b];q=np.median(x,0);r='P' if left==right else right
    pairs.append([left,r,group,k,len(x),*q,int(ok(q)),(x[:,0]>1e-12).sum(),(x[:,0]<-1e-12).sum(),ok(x).sum()])
    for u,v in enumerate(x):details.append([left,r,group,k,u,*v,int(ok(v))])
 d=pd.DatetimeIndex(np.load(T/'A.npz')['dates'][np.load(T/'A.npz')['mesi'][24:-1]])
 for b,k in enumerate(mod):
  for t,date in enumerate(d):mo.append([str(date)[:7],k,*[np.expm1(ln[x][90,b,0,t]) for x in ('A','L','Q','S','L199')],np.expm1(ln['L199'][90,b,0,t]-ln['L'][90,b,0,t])])
 c='cagr calo sharpe sortino finale ordini stop rientri costi avvisi giorni cassa ridotti tagli rinvii errore controvaloreTagli sostituzioni'
 cc='slot oltre10 oltre100 massimo acquistiOltre100'
 dx='base costo ritardo congiunto ddBase ddCosto ddRitardo ddCongiunto minStress maxDD senza3 senza3Peggiori passa'
 export('metriche',rows,'caso gruppo modello scenario '+c)
 export('volume',li,'caso gruppo modello '+cc)
 export('confronti',pairs,'caso controllo gruppo modello n '+dx+' superiori inferiori promossi')
 export('repliche',priv,'caso j modello '+c+' '+cc,T)
 export('appaiati',details,'caso controllo gruppo modello indice '+dx,T)
 export('mesi',mo,'mese modello A L Q S H deltaRelativoHL')
 for q in (198,199):bands(ln,yr,q)
if __name__=='__main__':run()
