import numpy as np,pandas as pd
from previsioni import weights,score
import warnings
warnings.filterwarnings('ignore',message='All-NaN slice')
series={};rows=[];events=[]
for area in ['TR','EU','USA']:
 u=np.load('priv2/'+area+'.npz');x=u['X'];t=x[:,-1].astype(int)
 q=np.load('private/forecast'+area+'.npz')['pre']
 y=np.load('priv3/y'+area+'.npy');f=x[:,2].astype(int);B=x[:,5]
 prior=np.load('priv3/pred'+area+'.npz')['pq'][:,0,0,1]
 Q=np.c_[prior,q[:,3:5]];np.testing.assert_equal(q[:,1],x[:,1])
 bits=u['bits']&(1<<list(u['groups']).index('F7'))>0
 assert (bits.sum(1)==68).all()
 scores=np.full((91,34,3),np.nan);ba=np.zeros((91,3));miss=[]
 for j,g in enumerate(bits):
  conf=np.zeros((3,4));lines=[]
  for k in range(34):
   ix=(t==k)&g&np.isfinite(y)
   if not ix.any():continue
   scores[j,k]=weights(f[ix])@score(B[ix,None],Q[ix],y[ix,None])
   v=ix&(abs(y)>=.03)
   if v.any():
    pos=y[v,None]>0;up=Q[v]>=.5;w=weights(f[v])
    conf+=np.stack([w@(up&pos),np.repeat(w@pos,3),w@(~up&~pos),np.repeat(w@~pos,3)],1)
  ba[j]=.5*(conf[:,0]/conf[:,1]+conf[:,2]/conf[:,3])
  # Limiti esatti per riga su tre esiti ammissibili per le sole righe mancanti.
  idx=g&~np.isfinite(y);ok=g&np.isfinite(y)
  R=score(B[ok,None],Q[ok],y[ok,None])
  l=R[:,0].sum()-R[:,2].sum()
  variants=np.array([score(B[idx],Q[idx,0],v)-score(B[idx],Q[idx,2],v) for v in [-.04,0.,.04]])
  miss.append([(l+variants.min(0).sum())/68,(l+variants.max(0).sum())/68])
 for scope,idx in [('catalogo',[90]),('panieri',list(range(90)))]:
  av=np.nanmean(scores[idx],1)
  rows.append(dict(area=area,tipo=scope,base=np.median(av[:,0]),C=np.median(av[:,1]),J15b=np.median(av[:,2]),BA0=np.median(ba[idx,0]),BAC=np.median(ba[idx,1]),BA=np.median(ba[idx,2]),vince_base=sum(av[:,2]<av[:,0]),vince_C=sum(av[:,2]<av[:,1]),minimo=np.median(np.array(miss)[idx,0]),massimo=np.median(np.array(miss)[idx,1])))
  for k in range(2):series[area+scope+'_pred'+str(k)]=np.nanmedian(scores[idx,:,k]-scores[idx,:,2],axis=0)
 c=pd.read_csv('privB/conti'+area+'.csv')
 for (met,book),a in c.groupby(['metodo','conto']):
  src=area+met+book+'.npz';z=np.load('privB/'+src);orig=np.load('private/'+src);v=z['nav']
  np.testing.assert_array_equal(v[:,:4],orig['nav'][:,[0,1,2,8]])
  d=np.diff(np.log(v),axis=-1);assert str(z['dates'][25])[:7]=='2026-02'
  for s,sc in enumerate(['base','costo','ritardo','congiunto']):
   for b,label in enumerate(z['models']):
    for scope,idx in [('catalogo',[90]),('panieri',list(range(90)))]:
     r=d[idx,b,s]-d[idx,0,s]
     obs=a[(a.scenario==sc)&(a.modello==label)&a.j.isin(idx)]
     nofeb=100*np.expm1(12*np.delete(r,25,axis=1).mean(1))
     minus=100*np.expm1(12*np.sort(r,axis=1)[:,:-3].mean(1))
     events.append(dict(area=area,metodo=met,conto=book,scenario=sc,modello=label,tipo=scope,cagr=obs.cagr.median(),dd=obs.dd.median(),stop=obs.stop.median(),ingresso=obs.stop_ingresso.median(),febbraio=np.median(np.expm1(d[idx,b,s,25])),senza_feb=np.median(nofeb),vince_senza_feb=sum(nofeb>1.e-8),meno3=np.median(minus),vince=sum(r.sum(1)>1.e-8)))
     if sc=='base' and met!='replica' and book!='L' and b>=3:series[area+scope+'_'+label]=np.median(r,axis=0)*1200
pd.DataFrame(rows).to_csv('J15/predB.csv',index=False)
pd.DataFrame(events).to_csv('J15/stopB.csv',index=False)
pd.DataFrame(series).to_csv('J15/J15B_aggregati.csv',index=False,float_format='%.12g')
