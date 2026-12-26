"""Esecuzione diagnostica W08. Tutte le chiamate usano il broker ET186 originale."""
from start import *
from broker import _Fill
import math, itertools
saved=np.load(base/'nav.npz')
orders=np.load(base/'ordini.npz')
summary=[];contrib=[];sensitivity=[];monthly=[];audit=[];events=[]
curves={};fills={};signals={}
labels=['base','mensile','intermedio','obiettivi','rischio','mensile_rischio','intermedio_rischio','tutto_1','tutto_2']
for m in ['TR','USA','EU']:
 z=market(m);n=z.n;days=z.days;ix=np.arange(n)
 plan=np.isin(ix,z.ix).astype('u1')
 dates=pd.read_csv(base/(m+'_csv_piani.csv'),parse_dates=['date','known'])
 assert (dates.known<dates.date).all()
 formation=days.isin(dates.date[~dates.date.dt.to_period('M').duplicated()])
 assert formation.sum()==82 and plan[formation].all()
 first=np.where(~days.to_period('M').duplicated())[0]
 assert len(first)==83 and first[-1]==n-1
 j=first[-35];years=(days[-1]-days[j]).days/365.2425
 curves[m+'_date']=days.to_numpy()
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 for key in ['E0414','S11']:
  rec=recipes[key];t=model.path(m,0,rec.typ)
  ids,w=apply(t,pred,rec,output=True)
  code=m+'_'+key
  for s,a in [('ids',ids),('weights',w),('monthly',formation),('tickers',z.q['tickers'])]:signals[code+'_'+s]=a
  def run(delay,risk):
   # Per la seduta k il broker legge la riga h=k-risk. Riallinea solo i bersagli
   # alla riga k-delay[k]. Per h negativo il broker parte dalla liquidità.
   target=ix-delay
   assert np.all(target<=ix)
   p=target[risk:]
   a=ids.copy();b=w.copy()
   a[:len(p)]=ids[p.clip(min=0)];b[:len(p)]=w[p.clip(min=0)]
   b[np.where(p<0)[0]]=0.
   a[np.where(p<0)[0]]=z.cash
   _,nav,_,f=compute(z,t,key,0,a,b,2*risk,np.zeros(n,np.int32),plan,buf,arr)
   ck=check(z,key,0,2*risk,f,nav,None)
   return nav,f,ck
  recent={};long={}
  for l,name in enumerate(labels):
   risk=int(bool(l&4)) if l<8 else 2
   delay=np.where(formation,l&1,(l>>1)&1) if l<8 else np.full(n,2)
   nav,f,ck=run(delay,risk)
   referr=np.nan
   if l in (0,7):
    ref=m+'_archivio_'+key+('_base' if l==0 else '_lag')
    referr=np.max(abs(nav-saved[ref]))
    assert referr<1.e-6 and np.array_equal(f,orders[ref]),(ref,referr)
   curves[code+'_'+name]=nav;fills[code+'_'+name]=f
   audit.append([m,key,name,len(f),ck[1],ck[2],ck[3],referr])
   for k in [0,j]:
    v=nav[k:];y=(days[-1]-days[k]).days/365.2425
    cagr=100*np.expm1(np.log(v[-1]/v[0])/y)
    dd=100*(1-v/np.maximum.accumulate(v)).max()
    q=f[f['day']>=k]
    summary.append([m,key,name,34 if k else 82,cagr,dd,v[0],v[-1],len(q),q['stop'].sum(),q['fee'].sum()])
    (recent if k else long)[l]=cagr
  for span,cg in [(82,long),(34,recent)]:
   v=np.zeros(3)
   for perm in itertools.permutations(range(3)):
    i=0
    for bit in perm:
     h=i|(1<<bit);v[bit]+=(cg[h]-cg[i])/6;i=h
   assert abs(v.sum()-cg[7]+cg[0])<1e-8
   contrib.append([m,key,span,cg[0],cg[7],cg[7]-cg[0],*v,cg[8]])
  v0=curves[code+'_base'];v1=curves[code+'_tutto_1']
  r0=np.diff(np.log(v0[first]));r1=np.diff(np.log(v1[first]));gap=r1-r0
  for k in range(82):monthly.append([m,key,days[first[k]].strftime('%Y-%m'),100*np.expm1(r0[k]),100*np.expm1(r1[k]),100*gap[k]])
  for span in (34,82):
   a=gap[-span:];y=(days[-1]-days[first[-span-1]]).days/365.2425
   removed=np.sort(a)[:3].sum()
   sensitivity.append([m,key,span,(a< -1e-10).sum(),(a>1e-10).sum(),100*a.sum(),100*removed,100*np.expm1((r1[-span:].sum()-removed)/y),100*np.expm1(a.sum())])
  delta=np.any((ids[1:]!=ids[:-1])|(abs(w[1:]-w[:-1])>1e-12),axis=1)
  for k in np.flatnonzero(np.r_[False,delta] & (ix>=j)&(ix<n-1)):
   d=np.zeros(n,int);d[k]=1
   nav,f,ck=run(d,0)
   assert np.allclose(nav[:k+1],v0[:k+1],atol=1.e-8,rtol=0.)
   change=100*np.expm1(np.log(nav[-1]/nav[j])/years)-recent[0]
   def names(u):
    return ' '.join(str(z.q['tickers'][a]) for a,b in zip(ids[u],w[u]) if b>0)
   events.append([m,key,days[k].date(),days[k+1].date(),int(formation[k]),names(k-1),names(k),change,100*(nav[k+1]/v0[k+1]-1),ck[1]])
  print(contrib[-1],flush=True)
for nm,rows,cols in [
 ('conti',summary,'area modello scenario mesi CAGR DD iniziale finale ordini stop costi'),
 ('attribuzione',contrib,'area modello mesi base ritardo delta mensile intermedio rischio due_sedute'),
 ('concentrazione',sensitivity,'area modello mesi peggio meglio scarto_log tre_log CAGR_parita_tre delta_relativo'),
 ('mensili',monthly,'area modello mese base ritardo scarto_log'),
 ('eventi',events,'area modello data seduta_successiva mensile prima dopo delta_CAGR delta_giorno errore'),
 ('controlli',audit,'area modello scenario ordini err_NAV err_costi err_prezzo err_W07')]:
 pd.DataFrame(rows,columns=cols.split()).to_csv(out/(nm+'.csv'),index=False,float_format='%.12g')
for nm,items in [('nav',curves),('ordini',fills),('obiettivi',signals)]:np.savez_compressed(out/(nm+'.npz'),**items)
