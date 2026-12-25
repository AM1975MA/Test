# Ricostruzione delle protezioni ereditate usando esplicitamente gli indici delle osservazioni
import pandas as pd,numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
P=Path('W05')
def panel(a):return np.load('inputs/Perseo_F29/frozen/corrette/'+a+'.npz')
us=panel('USA');D=pd.DatetimeIndex(us['dates']);sp=us['close'][:,list(us['names']).index('SPY')]
rows=[]
for m in ['TR','USA','EU']:
 a=panel(m);q=np.load('tmp12/prices_'+m+'.npz');d=pd.DatetimeIndex(q['dates']);A=pd.DatetimeIndex(a['dates']);j=A.get_loc(d[0]);c=a['close'];bm=list(a['names']).index(str(q['bm']))
 C=q['C'][:,:-2];X=np.where(q['low_observed'][:,:-2],C,np.nan)
 w=q['width'][:,:-2];rec=q['recover'][:,:-2];g=q['g'];gaps=q['gap'][:,:-2]
 idx=D.searchsorted(d)-1
 assert (D[idx]<d).all()
 if m=='TR':
  z=np.load('conto_TR/barre.npz');op,lo,hi,cl,vol,div,sp0,obs=np.moveaxis(z['raw'],2,0)
  good=(obs==1)&(vol>0)&(lo>0)&(hi>=lo)&(cl>0)&(op>0)&(op<=hi+1e-6)&(op>=lo-1e-6)
  pc=pd.DataFrame(np.where(good,cl,np.nan)).ffill().shift().values
  valid=np.isfinite(pc);assert np.allclose(pc[valid],z['pc'][valid])
  med=pd.DataFrame(np.where(good,vol,0.)).rolling(20).median().shift().values
  assert np.allclose(med[20:],z['med'][20:])
  del op,lo,hi,cl,vol,div,sp0,obs
 # Segnali di ampiezza dello shock e di rientro
 prev=pd.DataFrame(c).ffill().shift().values[j:j+len(d)]
 gap0=a['open'][j:j+len(d)]/prev-1
 assert np.allclose(np.nan_to_num(gap0,nan=0),gaps)
 for key,v in [('ud1',-.01),('uneg',0)]:
  assert np.allclose(q[key],np.nan_to_num(np.nanmean(np.where(np.isfinite(gap0),gap0<v,np.nan),axis=1)))
 b=pd.Series(c[j:j+len(d),bm]);up=(b>b.ewm(span=21,min_periods=21,adjust=False).mean())&(b>b.shift(5))
 recovery=(up.shift(1,fill_value=False)&up.shift(2,fill_value=False)).values
 assert np.array_equal(q['recovery'],recovery) and (q['cooldown_rule']==2*recovery).all()
 first=np.load(P/m/'segnali.npz')['I'][0]
 MA=pd.DataFrame(c).rolling(63,min_periods=40).mean().values;rounding=0
 for h in range(first,len(d)-1):
  win=X[h-22:h];r=np.diff(np.log(win),axis=0)
  width=np.where(np.isfinite(r).sum(0)>=18,np.clip(2*np.sqrt(5)*np.nanstd(r,axis=0,ddof=1),.08,.18),np.nan)
  assert np.allclose(w[h],width,equal_nan=True)
  assert np.array_equal(rec[h],(win[-1]>win[-6])&(win[-1]>win[-11:-1].max(0)))
  k=idx[h]+1;p=sp[k-200:k];ld=c[j+h-63:j+h];y=ld[-1]
  avg=np.where(np.isfinite(ld).sum(0)>=40,np.nanmean(ld,axis=0),np.nan)
  def above(t):
   ok=np.isfinite(t)&np.isfinite(y);return np.mean(y[ok]>t[ok])
  exact=MA[j+h-1];assert np.allclose(avg,exact,rtol=1e-10,equal_nan=True)
  rounding+=int((above(avg)<.32)!=(above(exact)<.32))
  avg=exact
  crisis=(p[-1]/np.nanmean(p)<.92 and np.isfinite(p).sum()>=150 and above(ld[-22])<.32 and above(avg)<.32 and np.nanstd(p[-20:]/p[-21:-1]-1,ddof=1)*np.sqrt(252)>.24)
  assert g[h]==(.66 if crisis else 1.),(m,d[h])
 inn=pd.read_csv(P/m/'audit_interno.csv.gz')
 assert len(inn)==5005 and inn.errore_saldo.max()<1e-6 and inn.errore_dd.max()<1e-7
 rows.append([m,rounding,len(d)-1-first,(len(d)-1-first)*X.shape[1],int((g[first:-1]<1).sum()),len(inn)*14,inn.errore_saldo.max(),inn.errore_dd.max()])
 print(rows[-1],flush=True)
pd.DataFrame(rows,columns='area casi_arrotondamento sedute celle_trail crisi interni errore_saldo errore_dd'.split()).to_csv(P/'protezioni.csv',index=False)