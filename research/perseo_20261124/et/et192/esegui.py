from motore import *
from broker import _Fill
import hashlib,sys
def execute(m):
 a=np.load(T/f'piani_{m}.npz');p={k:a[k] for k in a.files}
 o=np.load(D.parent/f'tmp/prices_{m}.npz')
 q={k:np.ascontiguousarray(o[k]) for k in o.files if k not in ('calendar','close','UH','SA','sig')}
 q['risk_mode']=q['risk_mode'].astype(np.uint8)
 days=pd.DatetimeIndex(q['dates']);n=len(days);ix=p['ix'];months=p['mesi'];first=months[24]
 z=NS(m=m,days=days,q=q,cash=len(q['tickers'])-2,n=n,start=months[0],months=months,ix=ix,
      y=(days[-1]-days[months[0]]).days/365.2425,fixed=np.full((n,2),.055),nocap=np.ones(n))
 z.original=br.Broker(q,q['bm'].item())
 q2={**q}
 for k in ['ud1','uneg']:
  q2[k]=q[k].copy();q2[k][:first-1]=0
 z.cap=q['g'].copy();z.cap[:first]=1.
 z.protected=br.Broker(q2,q['bm'].item())
 assert days[first]==pd.Timestamp('2024-01-02') and days[-1]==pd.Timestamp('2026-11-02')
 mask=np.load(D.parent/f'tmp/mask_{m}.npy')
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 plan=np.isin(np.arange(n),ix).astype('u1')
 zero=np.zeros(n,np.int32);R=p['r']
 navs=np.empty((91,len(L),4,n));vals=np.empty((91,len(L),4,81));actions=np.zeros_like(navs,dtype=np.int16)
 fills=[];sizes=[];audit=[];fp=hashlib.sha256()
 for j,r in enumerate(R):
  for b,key in enumerate(L):
   base=[0,1,2,3,4,0,4,4,3][b]
   t=NS(z=z,mode=p['mode'][j,base])
   ids=p['ids'][j,base];w=p['D'][j] if b==8 else p['w'][j,base]
   al=p['alert'][j,b-5] if b in [5,6] else zero
   assert not (w<0).any() and np.all(w.sum(1)<=1+1e-12)
   for sc in range(4):
    y,nav,ac,f=compute(z,t,key,r,ids,w,sc,al,plan,buf,arr)
    chk=check(z,key,r,sc,f,nav,mask)
    if b<7:np.testing.assert_array_equal(y,p['expected'][j,b,sc])
    if b<6:fp.update(f.tobytes())
    if b>=5:np.testing.assert_array_equal(nav[:first+1+sc//2],navs[j,base,sc,:first+1+sc//2])
    if b in (5,6) and not ac.any():assert np.array_equal(nav,navs[j,base,sc])
    vals[j,b,sc]=y;navs[j,b,sc]=nav;actions[j,b,sc]=ac
    fills.append(f);sizes.append(len(f));audit.append(chk)
 assert fp.hexdigest()==p['hash_fills'].item()
 assert hashlib.sha256(navs[:,:6].tobytes()).hexdigest()==p['hash_nav'].item()
 a=np.array(audit);print(m,len(a),int(a[:,0].sum()),a[:,1].max(),flush=True)
 np.savez_compressed(T/f'conti_{m}.npz',y=vals,nav=navs,azioni=actions,r=R,giorni=days.strftime('%Y-%m-%d').to_numpy(str),mesi=months,labels=L,SC=SC,sizes=sizes,fills=np.concatenate(fills),check=a,nETF=z.cash)
 return [m,z.cash,len(a),int(a[:,0].sum()),*a[:,1:4].max(0),*a[:,4:].min(0)]
if __name__=='__main__':
 rows=[execute(m) for m in ['TR','USA','EU']]
 pd.DataFrame(rows,columns='area etf percorsi eseguiti erroreNAV erroreFee errorePrezzo minCassa minQuote'.split()).to_csv(O/'audit.csv',index=False,float_format='%.13g')
