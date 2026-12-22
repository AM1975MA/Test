"""Confronti fattoriali. Prima gli scarti per singolo percorso, poi le mediane."""
from analisi import *
def main():
 rows=[];priv=[];tests=[];risk=[];perf=[]
 for n in ('P','L','D2_TR','D2_EU','D2_USA'):
  m,ln,yr,d=load(n);z=np.load(T/(n+'.npz'))
  nav=z['nav'].reshape(5,91,4,-1)[...,z['mesi'][24]:]
  vol=(nav[...,1:]/nav[...,:-1]-1).std(-1,ddof=1)*np.sqrt(252)
  for s,l in enumerate(sc):
   g=m[:,:,0,s,0];dd=m[:,:,0,s,1]
   a,c,v,r,t=g
   eff=np.stack([r-v,c-t,(r-v)-(c-t),r-c,v-r,v-c,t-c,v-t],axis=-1)
   np.testing.assert_allclose(eff[:,3]+eff[:,4],eff[:,5],atol=1.e-14)
   np.testing.assert_allclose(eff[:,6]+eff[:,7],eff[:,5],atol=1.e-14)
   for j in range(91):priv.append([n,l,j,*eff[j]])
   for group,h in [('catalogo',slice(90,None)),('panieri',slice(None,90))]:
    rows.append([n,l,group,*np.median(eff[h],axis=0)])
   for i,j in [(3,2),(1,4),(3,1),(3,0),(1,0)]:
    dx=g[i]-g[j];dy=dd[i]-dd[j];dv=vol[i,:,s]-vol[j,:,s]
    risk.append([n,l,variants[i],variants[j],dx[90],dy[90],dv[90],*np.quantile(dx[:90],[.25,.5,.75]),np.median(dy[:90]),np.median(dv[:90]),sum(dx[:90]>1e-12),sum(dy[:90]<-1e-12),sum((dx[:90]>1e-12)&(dy[:90]<-1e-12)),sum((dx[:90]<-1e-12)&(dy[:90]>1e-12))])
   if s==0:
    loss=c-v;gain=r-v
    rate=gain[90]/loss[90] if loss[90]>1.e-12 else np.nan
    good=(loss>1e-12)&(gain>=.5*loss)
    worst=(m[3,90,0,:,1]-m[2,90,0,:,1]).max()
    tests.append([n,loss[90],gain[90],rate,int(good[90]),sum(good[:90]),sum(loss[:90]>1e-12),sum(gain[:90]>1e-12),worst,int(good[90] and sum(gain[:90]>1e-12)>=46 and worst<=.01+1e-12)])
   if n in ('P','L') and s==0:
    for i,dt in enumerate(pd.DatetimeIndex(z['dates'])[z['mesi'][24]:]):
     perf.append([n,dt.date(),*nav[:,90,s,i]])
 cols='SvV CvT interazione SvC VvS VvC TvC VvT'
 export('fattori',rows,'conto scenario gruppo '+cols)
 export('contributi',priv,'conto scenario paniere '+cols,T)
 export('recupero',tests,'conto perdita guadagno frazione metaCatalogo panieriMeta panieriPerdita panieriMeglio massimoCaloAggiunto supera')
 export('rischio',risk,'conto scenario variante controllo cagr calo vol q25 mediana q75 medCalo medVol migliori menoCalo miglioriEntrambi peggioriEntrambi')
 export('capitale',perf,'conto data A C V S T',T)
if __name__=='__main__':main()
