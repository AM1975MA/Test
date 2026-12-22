"""Letture aggiuntive, non usate per la decisione di promozione."""
from analisi import *
def main():
 d=pd.read_csv(O/'lista_mesi.csv')
 seed=20261230
 rows=[]
 for m in ['TR','EU','USA']:
  f=d[d.area==m]
  x=f.pivot(index='data',columns='filtro',values='rendimento20')
  c=f.pivot(index='data',columns='filtro',values='valutabili')
  z=(x.B-x.A).where((c.B==10)&(c.A==10)).to_numpy()
  assert z.shape==(34,)
  for b in (3,6,12):
   rng=np.random.default_rng(seed+b)
   idx=((rng.integers(34,size=(12000,(33+b)//b,1))+np.arange(b))%34).reshape(12000,-1)[:,:34]
   samples=np.nanmean(z[idx],axis=1)
   rows.append([m,b,np.isfinite(z).sum(),np.nanmean(z),*np.nanquantile(samples,[.025,.975]),np.isfinite(samples).sum()])
 export('intervalli10',rows,'area blocco completi delta basso alto repliche')
 f=pd.read_csv(T/'parita_giorni.csv',float_precision='round_trip')
 rows=[]
 for (n,m),g in f.query("variante=='B' and controllo=='A' and prova=='rischio'").groupby(['conto','modello']):
  t=(pd.Timestamp('2026-11-02')-pd.Timestamp(g.data.iloc[0])).days/365.2425
  def cagr(y):return np.expm1(np.log1p(y).sum()/t)
  a=cagr(g.r0);b=cagr(g.r1);u=cagr(g.r0*g.scala0);v=cagr(g.r1*g.scala1)
  rows.append([n,m,g.data.iloc[0],len(g),a,b,b-a,u,v,v-u])
 export('stesse_date',rows,'conto modello inizio sedute A B delta rischioA rischioB deltaRischio')
if __name__=='__main__':main()
