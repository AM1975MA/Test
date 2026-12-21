"""ET193. Confronti appaiati contro le basi ET192."""
from motore import T,O,L,SC
import numpy as np,pandas as pd
areas=['USA','EU','TR'];e=1e-12
L=L+['DIN+O_7+difese']
labels=['UNICA','F7','E14','E0013','A','UO','B','C','D','X']
parent=[0,0,0,0,0,0,4,4,3,7]
groups={'panieri':slice(90),'catalogo':slice(90,91),'40':slice(30),'60':slice(30,60),'80':slice(60,90)}
pairs=[(9,j) for j in [0,4,6,7,5,3,8,2]]
def save(a,path):
 pd.DataFrame(a).to_csv(O/path,index=False,float_format='%.13g')
def load(m,h):
 z=np.load(T/f'X_{m}.npz');old=np.load(T/f'controlli_{m}.npz')
 y=np.concatenate([old['y'],z['y'][:,None]],axis=1)
 ix=z['mesi'];d=z['giorni'].astype('datetime64[D]');v=z['nav']
 assert list(z['SC'])==SC and np.array_equal(z['r'],np.r_[71:101,171:201,271:301,0])
 assert v.shape==(91,4,len(d)) and (v>0).all() and (np.diff(d).astype(int)>0).all()
 t=ix[-h-1];dt=int((d[-1]-d[t]).astype(int));w=v[...,t:]
 g=np.expm1(y[...,75-h:75].sum(-1)*365.2425/dt)
 k=9 if h==34 else 0
 np.testing.assert_allclose(g,y[...,k],atol=2e-12,rtol=0)
 dd=y[...,k+1]
 np.testing.assert_allclose((1-w/np.maximum.accumulate(w,axis=-1)).max(-1),dd[:,-1],atol=2e-12,rtol=0)
 np.testing.assert_allclose(np.diff(np.log(v[...,ix]),axis=-1),y[:,-1,:,17:75],atol=2e-12,rtol=0)
 r=np.expm1(y[...,75-h:75])
 sh=r.mean(-1)*np.sqrt(12)/r.std(-1,ddof=1)
 so=r.mean(-1)*np.sqrt(12)/np.sqrt((np.minimum(0,r)**2).mean(-1))
 assert np.isfinite(so).all() and np.isfinite(sh).all()
 return y,r,np.stack([g,dd,sh,so],-1)
def positive(log):
 return log.sum(-1)-np.maximum(np.sort(log,axis=-1)[...,-3:],0.).sum(-1)
def positive1(d):return d.sum(-1)-np.maximum(0,d.max(-1))
def run():
 rows=[];effects=[];tern=[];stress=[];priv=[];mechanism=[]
 for h in [34,58]:
  ok=[];wins=[]
  for m in areas:
   y,r,v=load(m,h)
   G=v[...,0];R=v[...,1];dg=G-G[:,:1];dr=R-R[:,:1];worst=dr.max(-1);test=dg[:,:,1:].min(-1)
   log=np.log1p(r[:,:,0]);net=positive(log-log[:,:1])
   parts=dict(punto=dg[:,:,0]>=.01-e,rischio=worst<=.01+e,stressOK=test>=-e,treMesi=net>e,F7=G[:,:,0]>=G[:,1:2,0]-e)
   common=np.all(list(parts.values()),axis=0);passes=common.copy()
   for i in [5,6,9]:passes[:,i]&=G[:,i,0]>G[:,parent[i],0]+e
   ok.append(passes);wins.append(dg[:,:,0]>e)
   for j in range(91):
    for i in range(10):
     priv.append([h,m,j,labels[i],*v[j,i,0],worst[j,i],net[j,i],test[j,i],int(passes[j,i])])
   k=11 if h==34 else 2
   z=np.load(T/f'X_{m}.npz');p=np.load(T.parent/f'tmp192/piani_{m}.npz');t=p['mesi'][24]
   actions=z['azioni'][:,:,t:];act0=np.load(T/f'controlli_{m}.npz')['azioni'][:,:,t:]
   for gr,q in groups.items():
    n=len(passes[q]);med=np.median(v[q],axis=0)
    if h==34:
     for s,sc in enumerate(SC):
      logs=y[q,:,s,41:75].sum(-1)
      inter=logs[:,9]-logs[:,7]-logs[:,6]+logs[:,4]
      diff=med[9,s]-med[7,s]-med[6,s]+med[4,s]
      a=actions[q,s]
      mechanism.append([m,gr,n,sc,(p['ks']>=t).sum(),(a!=0).sum(),(a!=0).any(0).sum(),(a!=0).any(1).sum(),(a!=act0[q,s]).any(1).sum(),np.median(inter),np.median(np.expm1(inter)),(inter>e).sum(),(inter<-e).sum(),np.abs(inter).max(),*diff])
    for i,b in enumerate(labels):
     conf=dict(area=m,gruppo=gr,mesi=h,n=n,nome=b,strategia=L[i])
     rows.append(dict(**conf,cagr=med[i,0,0],DD=med[i,0,1],Sh=med[i,0,2],So=med[i,0,3],cost=med[i,1,0],lag=med[i,2,0],joint=med[i,3,0],filtri=common[q,i].sum(),passa=passes[q,i].sum(),vinceU=wins[-1][q,i].sum(),peggioDD=np.median(worst[q,i]),netto=np.median(net[q,i]),stress=np.median(test[q,i]),**{k1:t1[q,i].sum() for k1,t1 in parts.items()},ordini=np.median(y[q,i,0,k]),costi=np.median(y[q,i,0,13 if h==34 else 4]),interventi=np.median(y[q,i,0,75]),sotto=np.median((r[q,i,0]<0).sum(-1)),P90DD=np.quantile(R[q,i,0],.9)))
     for s,sc in enumerate(SC):stress.append([m,gr,h,b,sc,*med[i,s],med[i,s,0]-med[0,s,0],med[i,s,1]-med[0,s,1]])
    for i,b in pairs+[(6,4),(7,4),(5,0),(8,3)]:
     delta=v[q,i,0]-v[q,b,0];plus=delta>e
     effects.append([m,gr,h,labels[i],labels[b],*(med[i,0]-med[b,0]),*np.median(delta,axis=0),*plus[:,[0,2,3]].sum(0),plus[:,2:].all(1).sum(),plus[:,[0,2,3]].all(1).sum(),(delta[:,1]<-e).sum(),((delta[:,0]<-e)&(delta[:,1]<-e)).sum(),(positive(log[q,i]-log[q,b])>e).sum(),(G[q,i,1:]-G[q,b,1:]>=-e).all(1).sum(),((delta[:,1]<-e)&(delta[:,0]>e)).sum(),(positive1(log[q,i]-log[q,b])>e).sum(),np.median(np.expm1(positive(log[q,i]-log[q,b]))),np.median((G[q,i,1:]-G[q,b,1:]).min(1))])
  for gr,q in groups.items():
   for i,b in enumerate(labels):tern.append([h,gr,b,np.all(np.array(wins)[:,q,i],axis=0).sum(),np.all(np.array(ok)[:,q,i],axis=0).sum()])
 save(rows,'esiti.csv')
 save(pd.DataFrame(effects,columns="area gruppo mesi nome riferimento deltaG deltaDD deltaSh deltaSo appG appDD appSh appSo vinceG vinceSh vinceSo vinceDue vinceTre DDmigliore DDmiglioreGpeggio restaSenzaTre stressTutti miglioraGD restaSenzaUno margineSenzaTre minimoStress".split()),'differenze.csv')
 save(pd.DataFrame(tern,columns='mesi gruppo nome vince3 passa3'.split()),'terne.csv')
 save(pd.DataFrame(stress,columns='area gruppo mesi nome scenario cagr DD Sh So deltaG deltaDD'.split()),'stress.csv')
 save(pd.DataFrame(mechanism,columns='area gruppo conti scenario letture interventi dateDistinte contiAttivi diversiB logInterazione relativaInterazione positivi negativi maxAssoluto interG interDD interSh interSo'.split()),'azioni.csv')
 pd.DataFrame(priv,columns='mesi area indice nome cagr DD Sh So eccessoDD residuo stress passa'.split()).to_csv(T/'riscontri.csv',index=False,float_format='%.13g')
 main=pd.DataFrame(rows).query("mesi==34 and gruppo in ['catalogo','panieri'] ")
 save(main,'principale.csv')
if __name__=='__main__':run()
