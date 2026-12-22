import numpy as np,pandas as pd
from pathlib import Path
T=Path('tmp197');O=Path('et197/out')
z=np.load(T/'universi.npz');lab=z['labels'];M=z['mask'];v=z['med'];names=['UNICA','UO','X'];sc=['base','costo','ritardo','congiunto']
def export(n,cols,rows,folder=O):
 pd.DataFrame(rows,columns=cols.split()).to_csv(folder/(n+'.csv'),index=False,float_format='%.12g')
g=list('ABCDE');sl=[slice(i,i+1) for i in range(4)]+[slice(4,None)]
def group(x):
 return [np.median(x[s],axis=0) for s in sl]
sect=pd.read_csv('tmp195/mappa_TR.csv').settore
sec=pd.factorize(sect)[0];one=np.eye(sec.max()+1)[sec]
fam=pd.read_csv('tmp/families_TR.csv').family.to_numpy()
def baskets():
 n=M.sum(2);hhi=((M@one/n[:,:,None])**2).sum(2)
 nf=np.array([[len(np.unique(fam[x])) for x in r] for r in M])
 up=(M[:,1:]&~M[:,:-1]).sum(2);dn=(~M[:,1:]&M[:,:-1]).sum(2)
 a=np.load(T/'coppie_TR_0.npz')
 p=a['D'][:,-43:,:2].astype(int)
 equal=(np.sort(p,2)==np.sort(p[0],1)).all(2)
 same=(np.sort(fam[p],2)==np.sort(fam[p[0]],1)).all(2)
 x=np.stack([n.min(1),np.median(n,1),n.max(1),np.median(nf,1),np.median(up,1),np.median(dn,1),hhi.mean(1),equal.sum(1),same.sum(1)],-1)
 export('universi','filtro min mediana max famiglie ingressi uscite HHI stesseCoppie stesseFamiglie',[[j,*t] for j,t in zip(g,group(x))])
def bands(y,years):
 rows=[]
 def comp(x):
  return np.stack([x[...,1,:]-x[...,0,:],x[...,2,:]-x[...,0,:],x[...,3,:]-x[...,0,:],x[...,3,:]-np.median(x[...,4:,:],axis=-2)],axis=-2)
 base=comp(np.expm1(y.sum(-1)/years))
 for L in [6,3,12]:
  rng=np.random.default_rng(20261224+L)
  ix=((rng.integers(0,34,(4000,(33+L)//L,1))+np.arange(L))%34).reshape(4000,-1)[:,:34]
  mat=np.vstack([np.bincount(h,minlength=34) for h in ix])
  r=comp(np.expm1((mat@y.reshape(-1,34).T).reshape(4000,94,3)/years))
  sd=r.std(0,ddof=1);q=np.quantile((abs(r-base)/sd).max((1,2)),.95)
  for i,b in np.ndindex(4,3):
   a=base[i,b];e=q*sd[i,b]
   rows.append([L,['B-A','C-A','D-A','D-E'][i],names[b],a,a-e,a+e,q])
 export('bande','blocco confronto modello delta basso alto quantile',rows)
def run():
 rows=[];pairs=[];priv=[];op=[];month=[];excl=[]
 for n in ['grezzo','capienza','base','chiusa']:
  a=np.load(T/(n+'.npz'));d=pd.DatetimeIndex(a['dates']);start=int(a['start']);months=a['mesi'][24:]
  nav=a['nav'][:,:3];info=a['info'][:,:3]
  if n!='chiusa':
   ref=np.load('tmp196/'+n+'.npz')
   np.testing.assert_array_equal(nav[0],ref['nav'][-1,:3])
  y=nav[...,start:];ln=np.diff(np.log(nav[...,months]),axis=-1);r=np.expm1(ln)
  years=(d[-1]-d[start]).days/365.2425
  cagr=(y[...,-1]/10000)**(1/years)-1;dd=1-(y/np.maximum.accumulate(y,axis=-1)).min(-1)
  avg=np.sqrt(12)*r.mean(-1);sh=avg/r.std(-1,ddof=1);so=avg/np.sqrt((np.minimum(0,r)**2).mean(-1))
  metrics=np.concatenate([np.stack([cagr,dd,sh,so,y[...,-1],r.min(-1)],-1),info],-1)
  for j,m in zip(g,group(metrics)):
   for b,s in np.ndindex(3,4):rows.append([n,j,names[b],sc[s],*m[b,s]])
  for i,h in [(1,slice(1)),(2,slice(1)),(3,slice(1)),(3,slice(4,None))]:
   dg=cagr[i]-cagr[h];dr=dd[i]-dd[h];x=ln[i,:,0]-ln[h,:,0]
   net3=np.expm1(x.sum(-1)-np.maximum(np.sort(x,axis=-1)[:,:,-3:],0.).sum(-1))
   z1=np.concatenate((dg,dr,dr.max(-1)[...,None],net3[...,None]),-1)
   ok=lambda a: (a[...,0]>=.01-1e-12)&(a[...,1:4].min(-1)>=-1e-12)&(a[...,8]<=.01+1e-12)&(a[...,9]>1e-12)
   for b,m in enumerate(names):
    p=np.median(z1[:,b],0)
    pairs.append([n,g[i]+'-'+('E' if h.start==4 else 'A'),m,*p,len(z1),sum(dg[:,b,0]>1e-12),sum(ok(z1[:,b])),int(ok(p))])
  if n!='grezzo':continue
  bands(ln[:,:,0],years)
  for j,b in np.ndindex(94,3):priv.append([lab[j],names[b],*metrics[j,b,0]])
  for t,k in enumerate(months[:-1]):
   for b in range(3):month.append([str(d[k])[:7],names[b],*r[:4,b,0,t],np.median(r[4:,b,0,t]),np.expm1(ln[3,b,0,t]-ln[0,b,0,t])])
  fills=a['fills'];sizes=a['sizes'];edges=np.r_[0,sizes.flatten().cumsum()]
  weeks=d.to_period('W').asi8;num=len(np.unique(weeks[start:-1]))
  diag=np.zeros((94,3,7))
  for j,b in np.ndindex(94,3):
   i=np.ravel_multi_index((j,b,0),sizes.shape);f=fills[edges[i]:edges[i+1]]
   k=f['day'].astype(int);ii=f['id'].astype(int);t=np.searchsorted(months,k,side='right')-1
   buy=f['qty']>0;amount=abs(f['qty']*f['price']);by=np.bincount(sec[ii[buy]],weights=amount[buy]);by=by/by.sum()
   diag[j,b]=[sum(amount/nav[j,b,0,k])/2/years,np.median(v[t[buy],ii[buy]]),sum(~M[j,t[buy],ii[buy]]),num-len(np.unique(weeks[k])),num,by@by,by.max()]
  for j,p in zip(g,group(diag)):
   for b in range(3):op.append([j,names[b],*p[b]])
 cols='cagr calo sharpe sortino finale mesePeggiore ordini stop rientri costi interventi giorniOrdini cassaMedia acquistiRidotti tagli rinvii erroreNAV'
 export('repliche','filtro modello '+cols,priv,T)
 export('metriche','caso filtro modello scenario '+cols,rows)
 export('confronti','caso confronto modello base costo ritardo congiunto ddBase ddCosto ddRitardo ddCongiunto maxDD senza3 n vince passaSingoli passa',pairs)
 export('operazioni','filtro modello rotazioneAnnua volumeMediano acquistiPrimaPiano settimaneFerme settimane HHIacquisti quotaMassima',op)
 export('mesi','mese modello A B C D medianaE relativoDsuA',month)
if __name__=='__main__':baskets();run()
