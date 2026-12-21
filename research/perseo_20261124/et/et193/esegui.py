from motore import *
from broker import _Fill
import hashlib,sys
def execute(m):
 a=np.load(D.parent/f'tmp192/piani_{m}.npz');p={k:a[k] for k in a.files}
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
 ref=np.load(T/f'controlli_{m}.npz');Y=ref['y'];assert np.array_equal(R,ref['r'])
 assert np.array_equal(months,ref['ix']) and np.array_equal(days.to_numpy().astype('datetime64[D]'),ref['giorni'].astype('datetime64[D]'))
 X=np.empty((91,4,81));nav=np.empty((91,4,n));act=np.empty((91,4,n),np.int16)
 fills=[];sizes=[];audit=[];om=[];old=np.empty((3,91,4,n))
 vals0=z.protected._buffers[3];vals1=z.protected._buffers[4]
 assert np.shares_memory(vals0,q2['ud1']) and np.shares_memory(vals1,q2['uneg'])
 dates=days.strftime('%Y-%m-%d').to_numpy(str)
 count_om=0
 for j,r in enumerate(R):
  t=NS(z=z,mode=p['mode'][j,4]);ids=p['ids'][j,4];w=p['w'][j,4];alert=p['alert'][j,1]
  assert not alert[:first].any() and not alert[ix].any() and not (alert<0).any()
  def sim(al,protected=True,s=0):
   return compute(z,t,'DIN+difese' if protected else 'DIN',r,ids,w,s,al,plan,buf,arr)
  for s in range(4):
   for b,(i,pr,al) in enumerate([(4,False,zero),(6,False,alert),(7,True,zero)]):
    y,v,ac,f=sim(al,pr,s);np.testing.assert_array_equal(y,Y[j,i,s]);old[b,j,s]=v
   y,v,ac,f=sim(alert,True,s)
   chk=check(z,'DIN+difese',r,s,f,v,mask)
   np.testing.assert_array_equal(v[:first+1+s//2],old[0,j,s,:first+1+s//2])
   if not ac.any():np.testing.assert_array_equal(v,old[2,j,s])
   X[j,s]=y;nav[j,s]=v;act[j,s]=ac
   fills.append(f);sizes.append(len(f));audit.append(chk)
  # Bersaglio DIN prima dei blocchi, stesso ordine di precedenza del motore ET186.
  k=np.arange(first,n-1);gap=(w[k]*q['gap'][k[:,None]-1,ids[k]]).sum(1)
  shock=((vals0[k-1]>=.70)&(gap<=-.032))|((vals1[k-1]>=.75)&(gap<=-.044))
  active=k[(z.cap[k]<1)|shock]
  blocks=np.split(active,np.flatnonzero(np.diff(active)>5)+1) if len(active) else []
  def record(kind,block,al):
   nonlocal count_om
   y,v,ac,f=sim(al);count_om+=1
   check(z,'DIN+difese',r,0,f,v,mask)
   assert np.array_equal(v[:block[0]+1],nav[j,0,:block[0]+1])
   om.append([m,j,r,kind,dates[block[0]],dates[block[-1]],len(block),y[9],y[10],y[11],y[13],y[75],X[j,0,9]-y[9],y[9]-Y[j,4,0,9],y[9]-Y[j,6,0,9],y[9]-Y[j,7,0,9],y[9]-Y[j,0,0,9]])
  for day in np.flatnonzero(act[j,0]):
   al=alert.copy();al[day]=0;record('O_7',[day],al)
  for block in blocks:
   a,b=block[0],block[-1]+1
   z.cap[a:b]=1.;vals0[a-1:b-1]=0;vals1[a-1:b-1]=0
   try:record('difese',block,alert)
   finally:
    z.cap[a:b]=q['g'][a:b];vals0[a-1:b-1]=q['ud1'][a-1:b-1];vals1[a-1:b-1]=q['uneg'][a-1:b-1]
  # Disattivando insieme tutte le date protette si deve riprodurre B.
  z.cap[active]=1.;vals0[active-1]=0;vals1[active-1]=0
  np.testing.assert_array_equal(sim(alert)[1],old[1,j,0])
  z.cap[active]=q['g'][active];vals0[active-1]=q['ud1'][active-1];vals1[active-1]=q['uneg'][active-1]
 assert [hashlib.sha256(v.tobytes()).hexdigest() for v in old]==ref['hashes'].tolist()
 np.testing.assert_array_equal(ref['pre'],nav[:,:,:first+1])
 audit=np.array(audit)
 np.savez_compressed(T/f'X_{m}.npz',y=X,nav=nav,azioni=act,r=R,giorni=dates,mesi=months,SC=SC,sizes=sizes,fills=np.concatenate(fills),check=audit)
 pd.DataFrame(om,columns='area j r tipo inizio fine giorni cagr DD ordini costi azioni effetto controA controB controC controU'.split()).to_csv(T/f'episodi_{m}.csv',index=False,float_format='%.15g')
 print(m,len(audit),int(audit[:,0].sum()),count_om,flush=True)
 return [m,z.cash,len(audit),int(audit[:,0].sum()),count_om,*audit[:,1:4].max(0),*audit[:,4:].min(0)]
if __name__=='__main__':
 rows=[execute(m) for m in ['TR','USA','EU']]
 pd.DataFrame(rows,columns='area etf percorsi eseguiti omissioni erroreNAV erroreFee errorePrezzo minCassa minQuote'.split()).to_csv(O/'audit.csv',index=False,float_format='%.13g')
