"""Confronti abbinati di esposizione e rischio, senza leva. Esiti e decisioni restano separati."""
from analisi import *
from lista import dettaglio
def cronologia(f,j,b,s):
 nav,credit,orders,sizes,offset,start=f
 ix=np.ravel_multi_index((j,b,s),sizes.shape)
 h=orders[offset[ix]:offset[ix+1]]
 v=nav[j,b,s]
 day=h['day'].astype(int);stop=h['stop']>0;fee=h['fee']
 def somma(x):return np.bincount(day,x,minlength=len(v))
 spesa=h['price']*h['qty']+fee
 sera=10000-np.cumsum(somma(spesa))
 cassa=sera+somma(spesa*stop)
 netto=v-somma(fee*~stop)
 esposta=(netto-cassa-credit[j,b,s])/netto
 a=esposta[start:-1]
 assert np.min(a)>-1.e-7 and np.max(a)<1.+1.e-7
 y=v[start+1:]/v[start:-1]-1
 return y,np.clip(a,0.,1.),len(h),sum(h['qty']>0),sum(stop)
def carica(path):
 o=np.load(path);sizes=o['sizes']
 return (o['nav'],o['credit'],o['fills'],sizes,np.r_[0,sizes.ravel().cumsum()],int(o['start']))
def controllo():
 act=[];out=[];daily=[];cmp=[]
 for n in ('L','P'):
  f=carica(T/(n+'.npz'));g=carica(Path('tmp202')/(n+'.npz'))
  z=np.load(T/(n+'.npz'));d=pd.DatetimeIndex(z['dates'])[f[-1]:];yr=(d[-1]-d[0]).days/365.2425
  for s,b in np.ndindex(4,3):
   paths=[cronologia(f,a*91+90,b,s) for a in range(3)]+[cronologia(g,272,b,s)]
   y=np.stack([r[0] for r in paths]);ex=np.stack([r[1] for r in paths]);risk=pd.DataFrame(y.T).shift(1).rolling(63,min_periods=20).std().to_numpy().T
   for a,label in enumerate('ARBD'):
    act.append([n,sc[s],mod[b],label,*paths[a][2:],ex[a].mean(),sum(ex[a]<1.e-8),sum(ex[a]>.9)])
   for i,j in [(0,1),(0,2),(3,1),(3,2),(1,2)]:
    ai,aj='ARBD'[i],'ARBD'[j]
    idx=[i,j]
    for lab,measure in [('effettivo',np.ones_like(y)),('esposizione',ex),('rischio',risk)]:
     a=measure[idx];valid=np.isfinite(a).all(0)
     both=a.min(0);both[both<1e-8]=0.
     k=np.divide(both,a,out=np.zeros_like(a),where=a>1e-8)
     assert np.all((k[:,valid]>=0)&(k[:,valid]<=1.00000001))
     np.testing.assert_allclose((a*k)[0,valid],(a*k)[1,valid],rtol=0,atol=1.e-9)
     r=(y[idx]*k)[:,valid]
     t=(d[-1]-d[np.flatnonzero(valid)[0]]).days/365.2425
     ann=np.expm1(np.log1p(r).sum(1)/t)
     sd=r.std(axis=1,ddof=1)*np.sqrt(252)
     out.append([n,sc[s],mod[b],aj,ai,lab,valid.sum(),(both[valid]>0).sum(),*ann,ann[1]-ann[0],*sd,*k[:,valid].mean(1)])
     if not s:
      for h in np.flatnonzero(valid):
       daily.append([n,mod[b],aj,ai,lab,d[h].date(),k[0,h],k[1,h],y[i,h],y[j,h]])
   # D veto di ET202A e R nuove coppie, a lista e conto invariati.
   def rend(x):
    v=x[:,:,s,f[-1]:]
    return np.expm1(np.log(v[:,:,-1]/v[:,:,0])/yr),1-(v/np.maximum.accumulate(v,axis=-1)).min(-1)
   old,dd=rend(g[0][182:]);new,nn=rend(f[0][91:182])
   v=new[:,b]-old[:,b]
   cmp.append([n,sc[s],mod[b],old[90,b],new[90,b],v[90],np.median(v[:90]),sum(v[:90]>1e-12),dd[90,b],nn[90,b]])
 export('attivita',act,'conto scenario modello variante ordini acquisti stop esposizione seduteLiquide seduteOltre90')
 export('parita',out,'conto scenario modello variante controllo prova sedute attive cagr0 cagr1 delta vol0 vol1 scala0 scala1')
 export('parita_giorni',daily,'conto modello variante controllo prova data scala0 scala1 r0 r1',T)
 export('riallocazione',cmp,'conto scenario modello veto riselezione delta mediana migliori caloVeto caloRiselezione')
def coppie():
 rows=[];dt=[]
 for m in ['TR','EU','USA']:
  l=np.load(T/f'lista_{m}.npz');d=pd.DatetimeIndex(l['dates']);nomi=l['tickers'];n=len(nomi)
  c=np.load(T/f'coppie_{m}_0.npz');ix=c['ix'];test=d[ix]>='2024'
  for typ in ['D','N']:
   x=c[typ][:,test,:2].astype(int).reshape(3,91,-1,2)
   for a in [1,2]:
    left=np.sort(x[0],-1);right=np.sort(x[a],-1)
    diff=(left!=right).any(-1);both=(left[:,:,:,None]!=right[:,:,None,:]).all((2,3))
    rows.append([m,typ,variants[a],diff.shape[1],diff[90].sum(),both[90].sum(),np.median(diff[:90].sum(1)),(right[90,:,0]==n).sum()])
    if m=='TR':
     for t,k in enumerate(ix[test]):
      dt.append([typ,variants[a],d[k].date(),*nomi[x[0,90,t]],*nomi[x[a,90,t]],int(diff[90,t])])
 export('sostituzioni',rows,'area selettore variante piani modificati entrambi mediana90 cassa')
 export('piani_TR',dt,'selettore variante data A1 A2 nuovo1 nuovo2 cambio',T)
 l=np.load(T/'lista_TR.npz');x=dettaglio('TR',pd.DatetimeIndex(l['dates'])[l['ks'][-1]])
 cat=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[x.ticker]
 x.insert(1,'simbolo',cat.symbol.values);x.insert(2,'nome',cat.product_name.values)
 for name,y in [('universo',x),('ammessi',x[x.B_acquisto])]:y.to_csv(T/(name+'_TR.csv'),index=False,float_format='%.10g')
if __name__=='__main__':coppie();controllo()
