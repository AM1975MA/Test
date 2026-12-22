"""Esplorazione ulteriore delle finestre di rischio su sedute comuni, nessuna ottimizzazione."""
from diagnosi import *
def main():
 rows=[];date=[];eff=[]
 for n in ('L','P'):
  f=carica(T/(n+'.npz'));z=np.load(T/(n+'.npz'));d=pd.DatetimeIndex(z['dates'])[f[-1]:];h=z['mesi'][24:]-f[-1]
  y=np.diff(f[0][:,0,0,f[-1]:],axis=-1)/f[0][:,0,0,f[-1]:-1]
  old=pd.read_csv(O/'panieri_parita.csv')
  for span in (21,63,126):
   sig=pd.DataFrame(y.T).shift(1).rolling(span,min_periods=20).std().to_numpy().T.reshape(5,91,-1)
   for a in range(1,5):
    q=sig[[0,a],:,20:];common=q.min(0);common[common<1.e-8]=0
    k=np.divide(common,q,out=np.zeros_like(q),where=q>1.e-8)
    r=k*y.reshape(5,91,-1)[[0,a],:,20:]
    t=(d[-1]-d[20]).days/365.2425
    delta=np.diff(np.expm1(np.log1p(r).sum(-1)/t),axis=0)[0];v=variants[a]
    if span==63:
     line=old.query("conto==@n and controllo=='A' and variante==@v and prova=='rischio'").iloc[0]
     np.testing.assert_allclose([delta[-1],np.median(delta[:-1])],[line.catalogo,line.mediana],atol=1.e-9)
    rows.append([n,v,span,delta[-1],np.median(delta[:-1]),sum(delta[:-1]>1.e-12)])
    if span==63:
     gap=np.log1p(r[1])-np.log1p(r[0])
     for i,(l,u) in enumerate(zip(h,h[1:])):
      if u<=20:continue
      start=max(0,l-20)
      x=np.expm1(gap[:,start:u-20].sum(-1))
      date.append([n,v,d[l].strftime('%Y-%m'),x[90],np.median(x[:90]),sum(x[:90]>1e-12)])
     valid=(d[20:-1]<'2026-03-01')|(d[20:-1]>='2026-07-01')
     x=np.expm1(gap[:,valid].sum(1));eff.append([n,v,x[-1],np.median(x[:-1]),sum(x[:90]>1.e-12)])
 export('finestre_rischio',rows,'conto variante finestra catalogo mediana migliori')
 export('mesi_rischio',date,'conto variante mese catalogo mediana migliori')
 export('senza_marzo_giugno',eff,'conto variante catalogo mediana migliori')
if __name__=='__main__':main()
