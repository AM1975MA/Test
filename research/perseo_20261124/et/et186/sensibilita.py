"""Diagnosi descrittiva delle varianti esplorative. Nessuna ottimizzazione."""
from origine import *
from campioni import calend,MESI
span=np.diff(calend())[:,24:];dire=ROOT/'extra186'
def rate(x,d,sel):
 return np.expm1(x[:,sel].sum(1)*365.2425/d[sel].sum())
def check():
 x=np.load(T/'conti.npz')['y']
 ls=[]
 for mi,m in enumerate(M):
  f=np.load(dire/f'diagnosi_{m}.npz');a=f['attivita'][:-1];allc=f['conti'][:-1]
  assert np.array_equal(f['r'][:-1],VAL)
  d=span[mi];ev=pd.read_csv(O/f'calendario_{m}.csv');e=ev[ev.primario];cal=np.load(T/f'percorsi_{m}.npz')['dates'];ix=np.searchsorted(cal,e.lettura)
  p=np.load(T/f'input_{m}.npz');y=p['Y'][VAL][:,e.index];ids=p['id'][VAL][:,e.index]
  for i,key in enumerate(f['regole']):
   c=allc[:,i,0];b=x[VAL,mi,0,0]
   u=c[:,41:75];v=b[:,41:75]
   def diff(k):return np.median(rate(u,d,k))-np.median(rate(v,d,k))
   adv=(u-v).mean(0);seq=np.argsort(-adv,kind='stable')
   assert abs(diff(slice(None))-(np.median(c[:,9])-np.median(b[:,9])))<1.e-10
   o=[]
   for n in (1,3):
    drop=seq[adv[seq]>1.e-12][:n]
    o.extend([' '.join(MESI[24:][drop]),diff(~np.isin(np.arange(34),drop))])
   w=[sum(diff(slice(k,k+n))>1.e-12 for k in range(35-n)) for n in (12,24)]
   ac=a[:,i][:,ix];rr=ac<0;op=ac>0
   pred=np.where(ac==ids[:,:,0]+1,y[:,:,1],y[:,:,2])
   assert np.all(((ac==ids[:,:,0]+1)|(ac==ids[:,:,1]+1))[op])
   ls.append([m,key,(ac!=0).any(0).sum(),np.median(c[:,11]-b[:,11]),np.median(c[:,13]-b[:,13]),np.isfinite(y[:,:,0][rr]).sum(),np.nansum(y[:,:,0][rr]),np.isfinite(pred[op]).sum(),np.nansum(pred[op]),*w,*o])
 pd.DataFrame(ls,columns='area regola dateIntervento medDeltaOrdini medDeltaCosti difeseValutabili difeseVere occasioniValutabili occasioniVere vince12 vince24 omesso delta1 omessi delta3'.split()).to_csv(dire/'sensibilita.csv',index=False,float_format='%.13g')
if __name__=='__main__':check()
