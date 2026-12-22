"""Diagnosi descrittiva aggiunta dopo la prova, separata dai criteri di promozione."""
from analisi import *
from lista import dettaglio
def main():
 rows=[];weekly=pd.read_csv(O/'lista_settimane.csv').query("area=='TR'")
 anomaly=np.logical_or.reduce([weekly[f'cop_{h}'] < .5*weekly[f'mediana20_{h}'] for h in (5,21,63)])
 l=np.load(T/'lista_TR.npz');ks=l['ks'];mask=l['mask'];q=mask[1]
 dates=pd.DatetimeIndex(l['dates'])
 i=np.searchsorted(ks,np.arange(len(dates)),side='right')-1
 odd=anomaly[i];paused=l['sospesa'][i]
 for n in ('L','P'):
  f=np.load(T/(n+'.npz'));info=f['info'];fills=f['fills'];sz=f['sizes'];cum=np.r_[0,sz.ravel().cumsum()]
  def orders(a,b,s):
   idx=np.ravel_multi_index((90+91*a,b,s),sz.shape)
   return fills[cum[idx]:cum[idx+1]]
  for a,b,s in np.ndindex(3,3,4):
   orig=orders(0,b,s);orig=orig[orig['qty']>0];k=orig['day'].astype(int);id0=orig['id'].astype(int)
   excluded=~mask[a,k,id0];eligible=q[k,id0];cur=orders(a,b,s)
   days=cur['day'].astype(int);ids=cur['id'].astype(int)
   rows.append([n,variants[a],mod[b],sc[s],info[90+91*a,b,s,6],len(orig),sum(excluded),sum(excluded&eligible),sum(excluded&odd[k]),sum(excluded&paused[k]),sum(cur['qty']>0),sum(cur['qty']<0),sum(~mask[a,days,ids]&(cur['qty']<0))])
 export('attivita',rows,'conto variante modello scenario cassaMedia acquistiA esclusiDiA esclusiConQ esclusiSettimaneAnomale esclusiSospensione acquisti vendite venditeFuori')
 t=dettaglio('TR',dates[ks[-1]])
 cat=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[t.ticker]
 t.insert(1,'simbolo',cat.symbol.values);t.insert(2,'nome',cat.product_name.values)
 t.to_csv(T/'universo_TR.csv',index=False,float_format='%.8f')
 t[t.acquisto_D].to_csv(T/'lista_TR.csv',index=False,float_format='%.8f')
 # Scorrere la graduatoria fino a dieci ammissibili. Mai usare il rendimento per riempire un posto.
 rows=[]
 for area in ['TR','EU','USA']:
  p=np.load('tmp/prices_'+area+'.npz');d=pd.DatetimeIndex(p['dates']);op=p['O'];obs=p['observed']
  mask=np.load(T/f'lista_{area}.npz')['mask']
  r=np.load(f'tmp201/riduzione_{area}.npz')
  for day,raw in zip(pd.DatetimeIndex(r['dates']),r['rankings']):
   k=d.get_loc(day);ids=np.flatnonzero(raw>=0);ids=ids[np.argsort(raw[ids])]
   for a in range(3):
    chosen=ids[mask[a,k,ids]][:10];valid=obs[k,chosen].astype(bool)&obs[k+20,chosen].astype(bool);j=chosen[valid]
    y=(op[k+20,j]/op[k,j]-1).mean() if len(j) else np.nan
    rows.append([area,str(day.date()),variants[a],len(chosen),len(j),sum(raw[chosen]>=10),y])
 export('graduatoria',rows,'area data variante scelti valutabili sostituzioni rendimento20')
 df=pd.read_csv(O/'graduatoria.csv');rows=[]
 for area,g in df.groupby('area'):
  v=g.pivot(index='data',columns='variante',values='rendimento20');count=g.pivot(index='data',columns='variante',values='valutabili')
  for a in ['Q','D']:
   delta=v[a]-v.A
   for lab,ok in [('disponibili',delta.notna()),('completi',(count.A==10)&(count[a]==10))]:
    z=delta[ok]
    rows.append([area,a,lab,len(z),v.A[ok].mean(),v[a][ok].mean(),z.mean(),sum(z>1.e-10),sum(abs(z)<=1.e-10),sum(z< -1.e-10)])
 export('primi10',rows,'area variante confronto mesi A filtrata delta migliori pari peggiori')
if __name__=='__main__':main()
