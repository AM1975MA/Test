"""Taglio indipendente di dati, etichette e campioni. Riferimento alla prima apertura del periodo."""
from stime import *
from scelta import coppie,parentsA,calibrate
import pickle
out=[]
def check(x,y,s,model,d):
 x=np.asarray(x);y=np.asarray(y)
 assert x.shape==y.shape,(x.shape,y.shape)
 if x.dtype.kind in 'fi':
  np.testing.assert_allclose(x,y,rtol=0,atol=1.e-10,equal_nan=True)
  err=float(np.nanmax(np.abs(x-y)))
 else:
  np.testing.assert_array_equal(x,y);err=0.
 out.append([s,model,d,x.size,err]);print(out[-1],flush=True)
def monte():
 d='2024-06-14'
 fresh=[estrai(m,d) for m in M]
 ev,l=stima(d,fresh)
 ref=pd.read_pickle(T/'fattori')
 check(ev[['D_LIST','ridge_raw','top_raw']],ref[ref.date<=d][['D_LIST','ridge_raw','top_raw']],'AC','M4 M5',d)
 plansA,ranksA,_=parentsA(d)
 for tag in 'AC':
  plans,ranks=pickle.load(open(T/tag/'selezioni','rb'))
  if tag=='A':
   for m in M:
    check(plansA[m][['a','b']],plans[m].loc[:d,['a','b']],tag,'origine '+m,d)
    for k,i in ranksA[m].items():np.testing.assert_array_equal(i,ranks[m][k])
  # Solo calendario fino alla prima data di rotazione successiva per delimitare l'ultima etichetta.
  pl={m:p.iloc[:p.index.searchsorted(d,side='right')+1] for m,p in plans.items()}
  f,l=coppie(pl,ev,d)
  v=pd.read_pickle(T/tag/'fit')
  check(f[['pr','pd']],v[v.date<=d][['pr','pd']],tag,'M6',d)
  u=pd.read_csv(T/tag/'proposte.csv',parse_dates=['date','end'])
  pre=u[u.date<=d].copy();pre.loc[pre.end>d,'net']=np.nan
  new=calibrate(pre[['market','replica','event','date','end','a','b','pred','cost','net','n_pool']].copy())
  check(new[['mean','prob']],pre[['mean','prob']],tag,'F7',d)
def valle():
 collega()
 for tag in 'AC':
  B=T/tag;R=O/tag
  z=ambiente('TR',B)
  p=np.load(B/'o7_input.npz');old=np.load(B/'piani.npz')
  ref=pd.read_csv(R/'freno.csv')
  for d in ['2021-06-15','2024-06-14','2025-12-31']:
   k=z.days.searchsorted(d,side='right')
   pre,_=weekly(z,p['a'],p['b'],k)
   check(pre,old['alert'][:,:,:k],tag,'O7',d)
   new=din(B,R,d)
   check(new,np.load(B/'din.npy')[:,:new.shape[1]],tag,'DIN',d)
   x=freno(B,R,d)
   check(x.iloc[:,5:].values,ref.iloc[:len(x),5:].values,tag,'freno',d)
if __name__=='__main__':
 warnings.filterwarnings('ignore',category=RuntimeWarning)
 if sys.argv[1]=='monte':monte()
 else:valle()
 pd.DataFrame(out,columns='ramo modulo taglio valori errore'.split()).to_csv(O/('verifica_'+sys.argv[1]+'.csv'),index=False)
