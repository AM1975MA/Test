"""Diagnosi descrittiva post hoc. Il segno del rendimento di C non entra nelle decisioni."""
from diagnosi import *
def main():
 rows=[];mm=[]
 for n in ('P','L'):
  f=carica(T/(n+'.npz'));z=np.load(T/(n+'.npz'));ix=z['mesi'][24:]-f[-1]
  dates=pd.DatetimeIndex(z['dates'])[z['mesi'][24:-1]].strftime('%Y-%m')
  data=[cronologia(f,a*91+90,0,0)[:2] for a in range(4)]
  y,ex=map(np.stack,zip(*data))
  lr=np.add.reduceat(np.log1p(y),ix[:-1],axis=1)
  avg=np.add.reduceat(ex,ix[:-1],axis=1)/np.diff(ix)
  for a in (2,3):
   delta=lr[a]-lr[1]
   for i,dt in enumerate(dates):
    mm.append([n,variants[a],dt,avg[1,i],avg[a,i],*np.expm1(lr[[1,a],i]),np.expm1(delta[i])])
   total=0.
   for name,k in [('rialzo',lr[1]>0),('altro',lr[1]<=0)]:
    scarto=delta[k].sum();total+=scarto
    rows.append([n,variants[a],name,k.sum(),sum(delta[k]>1e-12),np.expm1(lr[1,k]).mean(),np.expm1(lr[a,k]).mean(),avg[1,k].mean(),avg[a,k].mean(),np.expm1(scarto)])
   lab=variants[a]
   np.testing.assert_allclose(np.expm1(total),pd.read_csv(O/'concentrazione.csv').query("conto==@n and controllo=='C' and variante==@lab").totale.item(),atol=1.e-10)
 export('fasi',rows,'conto variante mesiC n migliori medioC medioVar espC espVar saldoRelativo')
 export('dettaglio_mesi',mm,'conto variante mese espC espVar rendimentoC rendimentoVar saldoRelativo')
if __name__=='__main__':main()
