"""Riapplica il metodo del revisore anche a dati aperti e verifica il taglio del passato."""
from valuta import *
import revisione as rv
from selezione import fn
from functools import lru_cache
def repeat():
 prior=pd.read_csv(O/'conti.csv.gz').query("scenario=='base'").set_index(['regola','scelta','r'])
 ryear=pd.read_csv(O/'anni.csv.gz').set_index(['regola','scelta','campione','anno'])
 rows=[]
 for group,rr in IDX.items():
  if group=='tutti':continue
  # Il revisore ha usato i soli 210. Qui il coordinatore estende il suo controllo ai 90 a dati aperti.
  rv.SELEZIONE=tuple(int(i+1) for i in rr)
  for n,m in [('UNICA','UNICA'),('A00','EXTRA'),('D00','MAX900'),('S10','POST'),('B10','MAIN')]:
   for yearly,choices in [(False,schedules(n)),(True,plans(n))]:
    giorni,piani,locali=rv.ingressi(m,yearly)
    prezzi=locali.copy();prezzi[:,:,0]/=rv.cambio(giorni)[:,None]
    for k,s in choices.items():
     z=schedule(s,24 if yearly else 0)
     nav=rv.percorso(prezzi,dict(zip(piani[:-1],z)),rv.COSTO)
     r,c,d=rv.misure(giorni,nav)
     old=prior.loc[(n,k)].loc[rr+1]
     err=max(abs(old.cagr.values-c).max(),abs(old.dd.values-d).max())
     assert err<1.e-10
     if yearly:
      for j,(i,l) in enumerate([(0,12),(12,24),(24,34)]):
       sl=slice(piani[i],piani[l]+1);yr,_,yd=rv.misure(giorni[sl],nav[sl])
       prev=ryear.loc[(n,k,group,2024+j)]
       e=max(abs(prev.medRend-np.median(yr)),abs(prev.dd90-np.quantile(yd,.9)))
       assert e<1.e-10,(n,k,j,e)
       err=max(err,e)
     rows.append([group,n,k,len(rr),err])
 t=pd.DataFrame(rows,columns='campione regola scelta n errore'.split());save(t,'controprova.csv')
 print('Conti ricalcolati',t.n.sum(),t.errore.max(),flush=True)
def cutoff():
 rows=[]
 for n in RULES:
  p=load(n,TR)
  for j,b in enumerate(CUT[:3]):
   # Nessuna apertura successiva nemmeno in memoria passata alla funzione.
   z=np.ascontiguousarray(p[:,:,:I[b]+1])
   out=np.empty((len(TR),len(WS),4,2))
   fn(len(TR),z.shape[2],len(WS),int(b),z.ctypes.data,WS.ctypes.data,I.ctypes.data,CUT.ctypes.data,.003,out.ctypes.data)
   d=metric(out,n,j)
   for lim in [25,100]:
    x=best(d,lim);old=P[(P.group==n)&(P.cut==j)&(P.budget==lim)].iloc[0]
    assert x['k']==old.k
    rows.append([n,2024+j,lim,len(z[0,0]),str(DATES[I[b]].date()),str(DATES[I[START[j]]].date()),x['k'],int(old.k),abs(x['med']-old.med),abs(x['dd90']-old.dd90)])
 h=pd.DataFrame(rows,columns='regola anno budget giorni fine_dati applicazione k atteso errCAGR errDD'.split())
 assert h[['errCAGR','errDD']].max().max()<1.e-10
 save(h,'taglio_temporale.csv')
 print(len(h),'scelte replicate',flush=True)
if __name__=='__main__':
 if 'taglio' in sys.argv:cutoff()
 else:repeat()
