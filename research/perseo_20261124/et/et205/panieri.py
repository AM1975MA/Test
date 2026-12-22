"""Sensibilità aggiuntiva. Nessuna riscalatura è un ordine o una nuova variante."""
from diagnosi import *
def main():
 rows=[];priv=[];mesi=[]
 checks=pd.read_csv(O/'parita.csv').query("scenario=='base'")
 for n in ('L','P'):
  f=carica(T/(n+'.npz'));z=np.load(T/(n+'.npz'))
  d=pd.DatetimeIndex(z['dates'])[f[-1]:];h=z['mesi'][24:]-f[-1];assert h[0]==0 and h[-1]==len(d)-1
  data=[cronologia(f,j,0,0)[:2] for j in range(455)]
  y,ex=[np.stack(cols).reshape(5,91,-1) for cols in zip(*data)]
  vol=pd.DataFrame(y.reshape(455,-1).T).shift(1).rolling(63,min_periods=20).std().to_numpy().T.reshape(y.shape)
  for i,j in [(0,1),(0,2),(0,3),(1,2),(2,3),(1,3),(0,4),(1,4),(2,4),(3,4)]:
   c,v=variants[i],variants[j]
   for lab,a,k in [('effettivo',np.ones_like(y),0),('stesseDate',np.ones_like(y),20),('esposizione',ex,0),('rischio',vol,20)]:
    ab=a[[i,j],:,k:];assert np.isfinite(ab).all()
    cap=ab.min(axis=0);cap[cap<1e-8]=0.
    w=np.divide(cap,ab,out=np.zeros_like(ab),where=ab>1e-8)
    np.testing.assert_allclose((ab*w)[0],(ab*w)[1],atol=1.e-10)
    r=y[[i,j],:,k:]*w
    t=(d[-1]-d[k]).days/365.2425
    ann=np.expm1(np.log1p(r).sum(-1)/t)
    delta=ann[1]-ann[0]
    if lab!='stesseDate':
     ref=checks.query("conto==@n and variante==@v and controllo==@c and prova==@lab")
     np.testing.assert_allclose(delta[-1],ref.delta.item(),atol=1e-10)
    x=delta[:90]
    rows.append([n,v,c,lab,len(d)-k-1,delta[-1],np.median(x),*np.quantile(x,[.25,.75]),sum(x>1e-12),sum(x< -1e-12)])
    for p,val in enumerate(delta):priv.append([n,v,c,lab,p,val])
   ln=np.add.reduceat(np.log1p(y[j])-np.log1p(y[i]),h[:-1],axis=1)
   dates=d[h[:-1]].strftime('%Y-%m')
   order=np.argsort(-ln[90])
   for removed in range(4):
    b=order[:removed];val=np.expm1(ln.sum(1)-ln[:,b].sum(1))
    mesi.append([n,v,c,removed,' '.join(dates[b]),val[90],np.median(val[:90]),sum(val[:90]>1e-12)])
 export('panieri_parita',rows,'conto variante controllo prova sedute catalogo mediana q25 q75 migliori peggiori')
 export('panieri_dettaglio',priv,'conto variante controllo prova j delta',T)
 export('mesi_comuni',mesi,'conto variante controllo tolti mesi catalogo mediana migliori')
if __name__=='__main__':main()
