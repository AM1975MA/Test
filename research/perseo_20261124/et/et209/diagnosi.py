"""Verifiche esplorative a parametri e scelte congelati dopo la lettura principale."""
from conti import *
import motore as engine
out=[];events=[]
for b,bid in enumerate(B):
 R,C=[p[b,M.index(k)] for k in ('R','C')]
 assert np.array_equal(R[:,0],C[:,0])
 def wv(pair,style):return risk(pair,style)[:2]
 u,v=wv(R,'U');w,zeta=wv(C,'U');a=u.sum(1);c2=w.sum(1)
 for sty in ['U','P']:
  ww1,v1=wv(R,sty);ww2,v2=wv(C,sty)
  common=np.minimum(v1,v2)
  for tag,pair,scale in [('R',R,common/v1),('C',C,common/v2)]:
   if sty=='P':scale=ww1*scale[:,None]
   nav,o,rec=run(ix,pair,style=sty,scale=scale)
   out.append([bid,'solo_'+sty,tag,*measure(nav),rec['esposizione'],len(o)])
 for tag,pair,scale in [('RR',R,a/a),('RC',R,c2/a),('CR',C,a/c2),('CC',C,c2/c2)]:
  nav,o,rec=run(ix,pair,style='U',scale=scale)
  out.append([bid,'riserva',tag,*measure(nav),rec['esposizione'],len(o)])
 # Cambia una sola decisione nel percorso R. Misura il saldo netto e la successiva apertura mensile.
 allp=p[b].copy();allp[M.index('F'),:,1]=R[:,0]
 vars=np.array([wv(pair,'P')[1] for pair in allp]);target=np.minimum(.20,vars.min(0))
 wr=np.repeat((.5*target/vars[M.index('R')])[:,None],2,axis=1)
 wc=np.repeat((.5*target/vars[M.index('C')])[:,None],2,axis=1)
 base,orders,_=run(ix,R,style='P',scale=wr)
 for i in np.where(R[:,1]!=C[:,1])[0]:
  pair=R.copy();pair[i]=C[i];sc=wr.copy();sc[i]=wc[i]
  nav,o,rec=run(ix,pair,style='P',scale=sc)
  assert np.array_equal(nav[:ix[i]+1],base[:ix[i]+1])
  e=ix[i+1] if i+1<len(ix) else n-1
  events.append([bid,dates[ix[i]].date(),int(R[i,1]),int(C[i,1]),(nav[e]/base[e]-1)*100,nav[-1]-base[-1],len(o)-len(orders)])
pd.DataFrame(events,columns='paniere data originale nuovo prossimo_pct saldo_euro ordini_delta'.split()).to_csv(P/'singoli.csv',index=False)
f=pd.DataFrame(out,columns='paniere test modello cagr dd vol sharpe saldo esposizione ordini'.split());f.to_csv(P/'diagnosi.csv',index=False)
v=f[f.paniere>0]
print(v.groupby(['test','modello']).median().round(3))
k=v.pivot(index='paniere',columns=['test','modello'],values='cagr')
for s,r,t in [('solo_P','C','R'),('solo_U','C','R'),('riserva','CR','RR'),('riserva','CC','RC'),('riserva','RC','RR'),('riserva','CC','CR')]:
 delta=k[s,r]-k[s,t]
 print(s,r,t,delta.median(),(delta>1e-8).sum())
e=pd.read_csv(P/'singoli.csv').query('paniere>0')
print('singole',len(e),(e.saldo_euro>1e-8).sum(),(e.prossimo_pct>1e-8).sum(),e.median(numeric_only=True))
