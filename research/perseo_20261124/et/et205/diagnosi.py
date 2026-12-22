"""Confronti abbinati di esposizione e rischio, senza leva. Esiti e decisioni restano separati."""
from analisi import *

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
 esposta=np.divide(netto-cassa-credit[j,b,s],netto,out=np.zeros_like(netto),where=netto>0)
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
  f=carica(T/(n+'.npz'))
  z=np.load(T/(n+'.npz'));d=pd.DatetimeIndex(z['dates'])[f[-1]:];yr=(d[-1]-d[0]).days/365.2425
  for s,b in np.ndindex(4,1):
   paths=[cronologia(f,a*91+90,b,s) for a in range(5)]
   y=np.stack([r[0] for r in paths]);ex=np.stack([r[1] for r in paths]);risk=pd.DataFrame(y.T).shift(1).rolling(63,min_periods=20).std().to_numpy().T
   for a,label in enumerate('ACVST'):
    act.append([n,sc[s],mod[b],label,*paths[a][2:],ex[a].mean(),sum(ex[a]<1.e-8),sum(ex[a]>.9)])
   for i,j in [(0,1),(0,2),(0,3),(1,2),(2,3),(1,3),(0,4),(1,4),(2,4),(3,4)]:
    ai,aj='ACVST'[i],'ACVST'[j]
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
 export('attivita',act,'conto scenario modello variante ordini acquisti stop esposizione seduteLiquide seduteOltre90')
 export('parita',out,'conto scenario modello variante controllo prova sedute attive cagr0 cagr1 delta vol0 vol1 scala0 scala1')
 export('parita_giorni',daily,'conto modello variante controllo prova data scala0 scala1 r0 r1',T)
def appaiati():
 rows=[];mo=[]
 for name in ('L','P','D2_TR','D2_EU','D2_USA'):
  m,ln,yr,d=load(name)
  for a,c in [(2,1),(3,2),(3,1),(1,0),(2,0),(3,0),(4,0),(4,1),(4,2),(4,3)]:
   delta=m[a,:,0,:,0]-m[c,:,0,:,0]
   for s in range(4):
    x=delta[:90,s];rows.append([name,sc[s],variants[a],variants[c],delta[90,s],np.median(x),sum(x>1e-12),sum(x< -1e-12),sum(abs(x)<=1e-12)])
   y=ln[a,90,0,0]-ln[c,90,0,0];i=np.argmax(y)
   mo.append([name,variants[a],variants[c],sum(y>1e-12),sum(y< -1e-12),np.expm1(sum(y)),d[i].strftime('%Y-%m'),np.expm1(y[i]),np.expm1(sum(y)-y[i]),np.expm1(sum(y)-np.maximum(np.sort(y)[-3:],0.).sum())])
 export('diretti',rows,'conto scenario variante controllo delta mediana migliori peggiori pari')
 export('concentrazione',mo,'conto variante controllo mesiMigliori mesiPeggiori totale meseTop contributo senzaTop senzaTre')
 z=pd.read_csv(T/'parita_giorni.csv',float_precision='round_trip').query("prova=='rischio'")
 rows=[]
 for (n,v,c),g in z.groupby(['conto','variante','controllo']):
  t=(pd.Timestamp('2026-11-02')-pd.Timestamp(g.data.iloc[0])).days/365.2425
  def ann(y):return np.expm1(np.log1p(y).sum()/t)
  i=ann(g.r0);j=ann(g.r1);u=ann(g.r0*g.scala0);v1=ann(g.r1*g.scala1)
  rows.append([n,v,c,g.data.iloc[0],len(g),i,j,j-i,u,v1,v1-u])
 export('stesse_date',rows,'conto variante controllo inizio sedute cagr0 cagr1 delta rischio0 rischio1 deltaRischio')
if __name__=='__main__':controllo();appaiati()
