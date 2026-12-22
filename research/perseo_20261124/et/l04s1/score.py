"""Evaluate the frozen probabilities. All subsamples use the same archive."""
import pandas as pd,numpy as np,sys
from scipy.stats import rankdata
from pathlib import Path
out=Path('final')
def rat(x,y):return np.divide(x,y,out=np.full(np.broadcast(x,y).shape,np.nan),where=y>0)
def ba(v):return (rat(v[...,0],v[...,1])+rat(v[...,2],v[...,3]))*.5
def run(m,k):
 a=np.load(f'et172/{m}{k}.npy',mmap_mode='r')
 p=np.load(out/f'pred{m}{k}.npy').astype('float64')
 meta=np.load(out/f'meta{m}.npz');family=meta['family'];first=meta['first'];f7=meta['f7']&first
 j=a[:,0].astype(int)-24;d=a[:,1].astype(int);d-=d.min()
 dates=pd.read_csv(f'et172/train_{m}.csv').query('k==@k').date.values
 year=np.array([int(t[:4]) for t in dates])
 starts=np.r_[0,np.flatnonzero(np.diff(d))+1];stops=np.r_[starts[1:],len(j)];nd=len(starts)
 assert np.array_equal(d[starts],np.arange(nd))
 month=j[starts]
 y=np.expm1(a[:,8]);ok=np.isfinite(y);pos=y>0;ex=ok&(abs(y)>=.03);nz=ok&(y!=0)
 common=np.ones(len(ok),bool)
 for h in (5,10,20):
  other=np.load(f'et172/{m}{h}.npy',mmap_mode='r');assert np.array_equal(a[:,:3],other[:,:3])
  common &= np.isfinite(other[:,8])&(other[:,8]!=0)
 def top(x,f,eligible=None):
  ans=np.zeros(len(j),bool)
  for l,h in zip(starts,stops):
   ix=np.arange(l,h) if eligible is None else np.flatnonzero(eligible[l:h])+l
   ans[ix[np.argsort(-x[ix],kind='stable')[:int(np.ceil(len(ix)*f))]]]=True
  return ans
 high=top(p[:,9],.1)
 def weights(sel):
  ix=np.flatnonzero(sel);day=d[ix];id=day*(family.max()+1)+family[ix]
  den=np.bincount(id)[id];v=1/den
  w=v/np.bincount(day,v,minlength=nd)[day]
  return ix,w
 def daily(ix,w,x):return np.bincount(d[ix],w*x,minlength=nd)
 def conf(ix,w,up):
  true=pos[ix];call=up[ix]
  return np.stack([daily(ix,w,b) for b in (true&call,true,~true&~call,~true)],axis=1)
 def bymonth(x):return np.bincount(month,x,minlength=34)
 def auc(ix,prob):
  ds=d[ix];z=np.r_[0,np.flatnonzero(np.diff(ds))+1,len(ds)];vals=[]
  for l,h in zip(z[:-1],z[1:]):
   ii=ix[l:h];b=pos[ii];n=b.sum();nn=len(ii)-n
   if n and nn:
    ranks=rankdata(prob[ii]);vals.append((ranks[b].sum()-n*(n+1)/2)/(n*nn))
  return len(vals),np.mean(vals) if vals else np.nan
 bs={};rows=[];mon=[];annual=[];match=[];audit=[]
 ref=pd.read_csv('et172/direction.csv')
 for name,pred in [('R',a[:,11]),('GR',a[:,10]+a[:,11]),('Full',a[:,9]+a[:,10]+a[:,11])]:
  for scope,mask in [('all',nz),('large',ex)]:
   ix=np.flatnonzero(mask);up=pred>=0
   v=conf(ix,np.ones(len(ix)),up);vmo=np.stack([bymonth(c) for c in v.T],axis=1)
   orig={'R':'R','GR':'noM','Full':'full'}[name]
   old=ref.query('m==@m and k==@k and model==@orig and scope==@scope').iloc[0]
   assert old.n==len(ix) and abs(float(ba(v.sum(0)))-old.ba)<1e-7
   for period,mask2 in [('total',np.ones(34,bool))]+[(str(yr),year==yr) for yr in np.unique(year)]+[(s,np.arange(34)==u) for u,s in enumerate(dates)]:
    vv=vmo[mask2].sum(0);tp,pp,tn,nn=vv
    match.append([m,k,scope,name,period,pp+nn,rat(tp,pp),rat(tn,nn),ba(vv)])
 for scope,mask in [('large',ex),('all',nz)]:
  ix,w=weights(mask)
  cnt=daily(ix,w,np.ones(len(ix)));nmo=bymonth(cnt)
  if scope=='large':
   methods=dict(zip(['Freq','AR','ARG','A','B','C'],p[:,:6].T));methods['Half']=np.full(len(j),.5)
  else:methods=dict(zip('ABC',p[:,6:9].T))
  for name,q in methods.items():
   up=q>.5;vv=conf(ix,w,up);loss=daily(ix,w,(q[ix]-pos[ix])**2)
   lmo=bymonth(loss);vmo=np.stack([bymonth(c) for c in vv.T],axis=1)
   if scope=='large':bs[name]=lmo
   if scope=='large' and name=='B':primary=(nmo,vmo)
   na,ar=auc(ix,q)
   def add(label,counts,bb,n):
    tp,pp,tn,nn=counts
    return [m,k,scope,name,label,round(n),rat(bb,n),rat(tp,pp),rat(tn,nn),ba(counts)]
   for u,s in enumerate(dates):mon.append(add(s,vmo[u],lmo[u],nmo[u]))
   for yr in np.unique(year):
    b=year==yr;annual.append(add(yr,vmo[b].sum(0),lmo[b].sum(),nmo[b].sum()))
   for label,days in [('total',np.ones(nd,bool)),('market+',a[starts,14]>=0),('market-',a[starts,14]<0),('step',np.arange(nd)%k==0),('P01',first[starts])]:
    b=days[d[ix]];rows.append(add(label,vv[days].sum(0),loss[days].sum(),cnt[days].sum())+[b.sum(),na if label=='total' else 0,ar if label=='total' else np.nan])
   for label,sel in [('F7',f7),('common',common)]:
    ir,wr=weights(sel&mask);v=conf(ir,wr,up).sum(0)
    rows.append(add(label,v,wr@((q[ir]-pos[ir])**2),wr.sum())+[len(ir),0,np.nan])
 ix,w=weights(ok);dailyN=w.sum()
 for name,col,amp in [('A',3,9),('B',4,9),('C',5,10)]:
  q=p[:,col];ae=p[:,amp];up=q>.5
  l3=(ae*q-(ex&pos))**2+(ae*(1-q)-(ex&~pos))**2+(ae-ex)**2
  for label,selected in [('full',np.ones(len(j),bool)),('sure',top(abs(q-.5),.2)),('high',high),('highsure',top(abs(q-.5),.2,high))]:
   ir,wr=weights(ex&selected);v=conf(ir,wr,up).sum(0)
   tp,pp,tn,nn=v;it,wt=weights(selected&ok)
   audit.append([m,k,name,label,len(j),selected.sum(),len(it),len(ir),ex.sum(),(ex&pos).sum(),(ex&~pos).sum(),(ex&pos&selected&up).sum(),(ex&~pos&selected&~up).sum(),(selected&ok&~ex).sum(),(selected&ex&(pos!=up)).sum(),round(wr.sum()),rat(tp,pp),rat(tn,nn),ba(v),rat(wr@((q[ir]-pos[ir])**2),wr.sum()),rat(wt@l3[it],wt.sum())])
 head='m k scope model period days brier TPR TNR BA'
 def save(key,t,h):
  pd.DataFrame(t,columns=h.split()).to_csv(out/f'{key}_{m}{k}.csv',index=False,float_format='%.10g')
 save('replica',match,'m k scope model period n TPR TNR BA')
 save('summary',rows,head+' rows auc_days auc');save('months',mon,head);save('years',annual,head)
 save('coverage',audit,'m k model segment origins selected valid extreme all_ext up down captured_up captured_down neutral opposite days TPR TNR BA brier brier3')
 nmo,vmo=primary
 bands=[]
 for length in (3,6):
  rng=np.random.default_rng(17204)
  ids=((rng.integers(34,size=(5000,int(np.ceil(34/length)),1))+np.arange(length))%34).reshape(5000,-1)[:,:34]
  base=np.arange(34)
  for control in ['Half','Freq','A','BA']:
   def measure(t):
    if control=='BA':return ba(vmo[t].sum(axis=-2))-.5
    return rat((bs[control]-bs['B'])[t].sum(axis=-1),nmo[t].sum(axis=-1))
   v=measure(ids);good=np.isfinite(v)
   lo,hi=np.quantile(v[good],[.025/4,1-.025/4]) if good.all() else (np.nan,np.nan)
   cont=measure(base)-np.array([measure(np.delete(base,i)) for i in base])
   keep=np.argsort(cont)[:-3]
   bands.append([m,k,length,control,measure(base),lo,hi,measure(keep),*[measure(base[year==yr]) for yr in np.unique(year)],good.sum()])
 save('bands',bands,'m k block control effect low high minus3 y2024 y2025 y2026 valid')
 print(m,k,'completed',flush=True)
if __name__=='__main__':
 for k in (20,10,5):run(sys.argv[1],k)

