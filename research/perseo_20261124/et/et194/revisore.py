"""ET194 · Riscontro indipendente dalle sole matrici archiviate, senza eseguire il broker.
Lanciare nella radice del laboratorio con python -B et194/revisore.py .
Un solo argomento opzionale indica la radice del laboratorio.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import sys,hashlib
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
dest=src/'riscontro194';dest.mkdir(exist_ok=True)
markets=['TR']
labels=['U','UO','X','E']
scens=['base','cost','lag','joint']
groups=[('panieri',slice(90)),('catalogo',slice(90,None))]
pairs=[(1,0),(2,0),(3,0),(2,1),(3,1),(3,2)]
tol=1.e-12
def save(rows,columns,filename):
 df=pd.DataFrame(rows,columns=columns.split())
 df.to_csv(dest/(filename+'.csv'),index=False,float_format='%.15g')
 return df
def read_inputs():
 for line in (src/'et194/ORIGINE.txt').read_text().splitlines():
  digest,name=line.split()
  if '_TR.' in name or name.endswith('esiti.csv'):
   with (src/name).open('rb') as f:
    got=hashlib.file_digest(f,'sha256').hexdigest()
    assert got==digest,(got,digest,name)
 u=np.load(src/'tmp192/conti_TR.npz');x=np.load(src/'tmp193/X_TR.npz')
 assert u['labels'][[0,5,3]].tolist()==['UNICA','UNICA+O_7','E0013']
 assert u['SC'].tolist()==x['SC'].tolist()==scens
 ids=u['r'];assert np.array_equal(ids,x['r']) and np.array_equal(ids,np.r_[71:101,171:201,271:301,0])
 dates=u['giorni'].astype('datetime64[D]');months=u['mesi']
 first=np.unique(dates.astype('datetime64[M]'),return_index=True)[1]
 np.testing.assert_array_equal(months,first[dates[first]>=np.datetime64('2022-01-03')])
 np.testing.assert_array_equal(dates,x['giorni'].astype('datetime64[D]'))
 assert dates[months[24]]==np.datetime64('2024-01-02') and dates[-1]==np.datetime64('2026-11-02')
 main=u['nav'];v=np.stack([main[:,0],main[:,5],x['nav'],main[:,3]],axis=1)
 for z,sl in [(u,[0,5,3]),(x,None)]:
  if sl is not None:assert np.allclose(z['y'][:,sl,:,17:75],np.log(v[:,[0,1,3]][...,months[1:]]/v[:,[0,1,3]][...,months[:-1]]),atol=1.e-13,rtol=0.)
  else:assert np.allclose(z['y'][...,17:75],np.log(v[:,2][...,months[1:]]/v[:,2][...,months[:-1]]),atol=1.e-13,rtol=0.)
 return u,x,ids,dates,months,v
def mdd(z):
 return 1.-np.min(z/np.maximum.accumulate(z,axis=-1),axis=-1)
def summary(dates,months,nav):
 rows=[];wins=[]
 for h in [34,58]:
  ix=months[-h-1:];t=ix[0];yr=(dates[-1]-dates[t]).astype(int)/365.2425
  g=(nav[...,-1]/nav[...,t])**(1/yr)-1
  dd=mdd(nav[...,t:]);rr=nav[...,ix[1:]]/nav[...,ix[:-1]]-1.
  sh=np.sqrt(12)*rr.mean(-1)/rr.std(axis=-1,ddof=1)
  so=np.sqrt(12)*rr.mean(-1)/np.sqrt((np.minimum(rr,0)**2).mean(-1))
  bottom=rr.min(-1);tail2=np.partition(rr,1,axis=-1)[...,:2].mean(-1)
  for sc,key in enumerate(scens):
   for name,sl in groups:
    under=np.median(rr[sl,:,sc],axis=0)
    for i,model in enumerate(labels):
     rows.append([name,key,h,model,*[np.median(z[sl,i,sc]) for z in [g,dd,sh,so,bottom,tail2]],np.sum(g[sl,i,sc]>g[sl,0,sc]+tol),under[i].min(),np.sort(under[i])[:2].mean(),str(dates[ix[under[i].argmin()]])])
  for width in [6,12,24]:
   zs=np.log(nav[...,ix[width:]]/nav[...,ix[:-width]])
   worst=np.stack([mdd(nav[...,i:j+1]) for i,j in zip(ix[:-width],ix[width:])],axis=-1)
   for sc,key in enumerate(scens):
    for name,sl in groups:
     for i,j in pairs:
      ind=zs[sl,i,sc]-zs[sl,j,sc];rel=np.median(ind,axis=0)
      dif=np.median(zs[sl,i,sc],axis=0)-np.median(zs[sl,j,sc],axis=0)
      d=np.median(worst[sl,i,sc],axis=0)
      vote=(ind>tol).sum(-1)
      wins.append([name,key,h,width,labels[i],labels[j],len(rel),np.sum(rel>tol),np.sum(rel< -tol),np.sum(abs(rel)<=tol),np.expm1(rel.min()),np.expm1(np.median(rel)),d.max(),np.median(vote),np.median(np.expm1(ind.min(-1))),np.sum(dif>tol),np.sum(dif< -tol),np.sum(abs(dif)<=tol),str(dates[ix[rel.argmin()]])])
 a=save(rows,'group scenario months strategy CAGR DD Sharpe Sortino worst meanWorst2 winsU worstOfMedians worst2OfMedians monthWorstMedian','summary')
 b=save(wins,'group scenario months window strategy ref n win loss tie worst median maxDD medianWins medianWorst diffMedWin diffMedLoss diffMedTie startWorst','rolling')
 print(a.query("months==34 and scenario=='base'").round(6).to_string(index=False),flush=True)
 print(b.query("months==34 and scenario=='base' and window==12")[['group','strategy','ref','win','loss','tie','worst','maxDD','diffMedWin','diffMedLoss','diffMedTie']].round(6).to_string(index=False),flush=True)
def fill_arrays(z):
 counts=z['sizes'].astype(int)
 sums=np.r_[0,np.cumsum(counts)]
 data=z['fills']
 assert sums[-1]==len(data)
 def get(k):
  return data[sums[k]:sums[k+1]]
 return get
def attribution(u,x,ids,dates,months,nav):
 p=np.load(src/'tmp/prices_TR.npz');op=p['O'];ok=p['observed'];pc=p['PC'];dist=p['dist']
 mask=np.load(src/'tmp/mask_TR.npy');N=op.shape[1]-2;n=len(op)
 assert np.array_equal(dates,p['dates'].astype('datetime64[D]'))
 ix=months[24:];start=ix[0];v=nav[:,:,0]
 lr=np.log(v[...,ix[1:]]/v[...,ix[:-1]])
 orig=lr.sum(-1)
 linked=np.zeros((91,4,N))
 neutral=np.broadcast_to(orig[...,None],linked.shape).copy()
 audit=[]
 old=fill_arrays(u);new=fill_arrays(x)
 for r,replica in enumerate(ids):
  for i,key in enumerate(labels):
   q=old(36*r+[0,20,0,12][i]) if i!=2 else new(4*r)
   j=q['id'].astype(int);d=q['day'].astype(int)
   assert ok[d,j].all() and (replica==0 or mask[replica-1,j].all())
   qty=q['qty'];px=q['price'];fee=q['fee'];st=q['stop'].astype(bool)
   expected=op[d,j].copy();k=d[st];m=j[st]
   cut=.055 if i<2 else dist[k,m].astype(float)
   expected[st]=np.minimum(op[k,m],pc[k,m]*(1.-cut))
   erpx=np.max(abs(px-expected));erfee=np.max(abs(fee-1.-.0015*np.abs(qty*px)))
   names,loc=np.unique(j,return_inverse=True)
   h=np.zeros((len(names),n));np.add.at(h,(loc,d),qty);pos=h.cumsum(axis=1)
   flow=np.bincount(d,weights=-qty*px-fee,minlength=n)
   cash=10000+flow.cumsum()
   observed=v[r,i]
   independent=np.r_[10000.,cash[:-1]+(pos[:,:-1]*op[1:,names].T).sum(0)]
   ernav=np.max(abs(observed-independent))
   prof=pos[:,:-1]*np.diff(op[:,names].T,axis=1)
   np.add.at(prof,(loc,d),qty*(op[d,j]-px)-fee)
   erdaily=np.max(abs(prof.sum(0)-np.diff(observed)))
   returns=prof[:,start:]/observed[None,start:-1]
   total=np.diff(observed[start:])/observed[start:-1]
   glue=np.divide(np.log1p(total),total,out=np.ones_like(total),where=total!=0)
   linked[r,i,names]=returns@glue
   neutral[r,i,names]=np.log1p(total[None,:]-returns).sum(1)
   erlog=abs(linked[r,i].sum()-orig[r,i])
   assert erlog<1.e-11 and ernav<1.e-6 and erdaily<1.e-6 and erpx<1.e-9 and erfee<1.e-9
   audit.append([replica,key,len(q),ernav,erdaily,erlog,erpx,erfee])
 audit=save(audit,'r strategy orders errNav errDaily errLog errPx errFee','audit')
 print('audit',int(audit.orders.sum()),audit.iloc[:,3:].max().to_dict(),flush=True)
 rows=[];ms=[]
 for name,sl in groups:
  for i,j in pairs:
   for kind,data in [('ETF',linked),('month',lr)]:
    effect=data[sl,i]-data[sl,j];before=orig[sl,i]-orig[sl,j]
    mean=effect.mean(0);best=np.argsort(-mean,kind='stable')
    for count in [1,3]:
     selected=best[:count][mean[best[:count]]>tol]
     solo=before-np.maximum(np.sort(effect,axis=-1)[:,-count:],0.).sum(1)
     common=before-effect[:,selected].sum(1)
     nr=' '.join(('T'+str(k).zfill(4)) if kind=='ETF' else str(dates[ix[k]]) for k in selected)
     rows.append([name,labels[i],labels[j],kind,count,nr,mean.sum(),mean[selected].sum(),common.mean(),np.median(before),np.median(common),np.sum(common>tol),np.median(solo),np.sum(solo>tol)])
   de=neutral[sl,i]-neutral[sl,j]
   l=linked[sl,i]-linked[sl,j];k=np.argmax(l.mean(0))
   critical=np.argmin(np.median(de,axis=0))
   worst=de.min(1);idbest=np.argmax(l,axis=1);bestRel=de[np.arange(len(de)),idbest]
   medone=np.median(de[:,critical])
   ms.append([name,labels[i],labels[j],np.median(before),'T'+str(critical).zfill(4),medone,np.expm1(medone),(de[:,critical]>tol).sum(),'T'+str(k).zfill(4),np.median(de[:,k]),np.median(worst),np.expm1(np.median(worst)),np.sum(worst>tol),np.median(bestRel),np.sum(bestRel>tol),np.min(de.mean(0))])
 a=save(rows,'group strategy ref kind count top meanLog removeMean meanLeft medianLog commonMedianLeft commonWins individualMedianLeft individualWins','linked')
 b=save(ms,'group strategy ref observedMedian critical minMedianLog minMedianReturn commonWins topMeanLinked residAtTopMean medianIndividualMinLog medianIndividualMinReturn individualWins residAtTopIndividual topIndividualWins minimumMean','neutral')
 print(a.query("ref=='U' and count==1 and kind=='ETF'").round(6).to_string(index=False),flush=True)
 print(b.query("ref=='U'").round(6).to_string(index=False),flush=True)

def bootstrap(dates,months,nav):
 ix=months[24:];size=10_000
 arows=[];brows=[];prows=[]
 from statistics import NormalDist
 norm=NormalDist();crit=norm.inv_cdf(1-.05/3)
 for h in [6,3,12]:
  generators=np.random.default_rng(20261221+h)
  starts=generators.integers(0,34,size=(size,12//h))
  if h==6:
   np.testing.assert_array_equal(starts,np.random.default_rng(20261227).integers(0,34,(10000,2)))
  for sc in [0,3]:
   history=nav[:,:,sc]
   daily=np.log(history[...,1:]/history[...,:-1])
   chunks=[daily[...,u:v] for u,v in zip(ix[:-1],ix[1:])]
   def block(k):
    dy=np.concatenate([chunks[(k+j)%34] for j in range(h)],axis=-1)
    cum=np.cumsum(dy,axis=-1)
    running=np.maximum.accumulate(np.maximum(0.,cum),axis=-1)
    return cum[...,-1],running[...,-1],np.minimum(0.,cum.min(-1)),(running-cum).max(-1)
   moves,peaks,lows,falls=[np.stack(d) for d in zip(*(block(k) for k in range(34)))]
   if sc==0:
    for i in range(1,4):
     std=(moves[:,-1,i]-moves[:,-1,0]).std(ddof=1)
     for p in (36,60):
      se=std*np.sqrt(p/h)/(p/12)
      power=norm.cdf(.01/se-crit)
      detectable=(crit+norm.inv_cdf(.8))*se
      prows.append([labels[i],h,p,std,se,power,detectable])
   # Calo massimo dell'intero percorso, inclusi picchi e minimi in blocchi diversi.
   net=np.zeros((size,*history.shape[:2]));high=net.copy();maxdd=net.copy()
   for k in starts.T:
    maxdd=np.maximum(maxdd,np.maximum(falls[k],high-net-lows[k]))
    high=np.maximum(high,net+peaks[k])
    net+=moves[k]
   maxdd=-np.expm1(-maxdd)
   # Controprova esplicita, comprese le giunzioni di dicembre e la fine del campione.
   for r in [0,1,730,2156,9999]:
    sub=np.concatenate([chunks[(k+j)%34] for k in starts[r] for j in range(h)],axis=-1)
    path=np.exp(np.concatenate([np.zeros((*sub.shape[:2],1)),sub.cumsum(-1)],axis=-1))
    np.testing.assert_allclose(np.log(path[...,-1]),net[r],atol=2.e-13,rtol=0.)
    np.testing.assert_allclose(mdd(path),maxdd[r],atol=2.e-13,rtol=0.)
   for group,sl in groups:
    total=net[:,sl,:];aggregate=np.median(total,axis=1);dd=np.median(maxdd[:,sl,:],axis=1)
    for i,key in enumerate(labels):
     x=aggregate[:,i];rv=np.expm1(x);d=dd[:,i]
     absmed=np.median(np.expm1(total[:,:,i]),axis=1)
     arows.append([group,scens[sc],h,key,len(rv),np.sum(x< -tol),np.sum(np.abs(x)<=tol),np.median(rv),np.quantile(rv,.05),np.sort(rv)[:500].mean(),np.quantile(d,.95),np.quantile(absmed,.05),np.sort(absmed)[:500].mean()])
    for i,j in pairs:
     l=total[:,:,i]-total[:,:,j];x=np.median(l,axis=1)
     rv=np.expm1(x);rawmed=np.median(np.expm1(l),axis=1)
     brows.append([group,scens[sc],h,labels[i],labels[j],len(x),np.sum(x>tol),np.sum(x< -tol),np.sum(abs(x)<=tol),np.median(rv),np.quantile(rv,.05),np.sort(rv)[:500].mean(),np.quantile(x,.05),np.sort(x)[:500].mean(),np.quantile(rawmed,.05),np.sort(rawmed)[:500].mean()])
 a=save(arows,'group scenario block strategy n loss tie median q05 avg500 DD95 q05SimpleMedian avg500SimpleMedian','blocks')
 b=save(brows,'group scenario block strategy ref n win loss tie median q05 avg500 q05Log avg500Log q05SimpleMedian avg500SimpleMedian','pairs')
 save(prows,'strategy block months stdLogBlock SEannual power alphaCorrectedMDE','power')
 print(a.query("block==6 and scenario=='base'").round(6).to_string(index=False),flush=True)
 print(b.query("block==6 and ref=='U'").round(6).to_string(index=False),flush=True)
if __name__=='__main__':
 u,x,ids,dates,months,nav=read_inputs()
 summary(dates,months,nav)
 attribution(u,x,ids,dates,months,nav)
 bootstrap(dates,months,nav)

