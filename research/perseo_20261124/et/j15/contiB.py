import numpy as np,pandas as pd,sys,ctypes as ct,subprocess
sys.path.insert(0,'et182')
import broker as br
from pathlib import Path
models=['UNICA','X','UO','L13','Persistente','Ingresso']
scenarios=['base','costo','ritardo','congiunto']
def mods(label):
 allset=set(range(9,15))
 return allset if label=='J15' else allset-{int(label[-2:])} if label.startswith('senza') else {int(label[1:])} if label.startswith('L') else set()
def build(P,Y,q,j):
 ids0=P['ids'][j,0];idsX=P['ids'][j,4]
 ix=P['ix'];N=len(ids0);e=Y['est'];ii=Y['ix'];C=q['C']
 # Calcolo con chiusure rigorosamente precedenti, poi propagazione entro il singolo piano.
 end=ix[np.searchsorted(ix,ii)+1] if ii[-1]<ix[-1] else np.r_[ix,N][np.searchsorted(ix,ii)+1]
 uu=e[np.arange(34)[:,None],ids0[ii]];xx=e[np.arange(34)[:,None],idsX[ii]]
 sw=(np.sort(ids0[ii])!=np.sort(idsX[ii])).any(1)&(xx.mean(1)>uu.mean(1)+.005)
 active=np.full(N,-1);sel=np.zeros(N,bool)
 for t,(a,b) in enumerate(zip(ii,end)):active[a:b]=t;sel[a:b]=sw[t]
 result={}
 for pick in [False,True]:
  ids=np.where(sel[:,None],idsX,ids0) if pick else ids0
  W=np.where(sel[:,None],P['w'][j,4],P['w'][j,0]) if pick else P['w'][j,0]
  mode=np.where(sel,P['mode'][j,4],P['mode'][j,0]) if pick else P['mode'][j,0]
  mat=e[active[:,None],ids];weak=(active>=0)&((W[:,0]-W[:,1])*(mat[:,0]-mat[:,1])<=0)&(W.min(1)>0)
  rr=np.zeros(N,bool)
  for a,b in zip(ii,end):
   i,k=ids[a]
   if max(i,k)>=e.shape[1]-1:continue
   raw=np.where(q['low_observed'][a-64:a,[i,k]],C[a-64:a,[i,k]],np.nan)
   with np.errstate(all='ignore'):rt=np.diff(np.log(raw),axis=0)
   if np.isfinite(rt).all() and rt.std(0).min()>0 and np.corrcoef(rt.T)[0,1]>=.8:rr[a:b]=True
  result[pick]=ids,W,mode,weak,rr
 for label in models:
  v=mods(label) if label not in models[4:] else {13}
  if label=='X':
   yield P['ids'][j,4],P['w'][j,4],P['mode'][j,4],v
   continue
  ids,W,mode,weak,rr=result[9 in v];w=W.copy()
  if 11 in v:w[rr&(w.sum(1)>.999999)]*=.75
  if 12 in v:w[weak]=.5*(w[weak]+w[weak].mean(1,keepdims=True))
  if 10 in v:
   diff=np.flatnonzero((np.diff(w,axis=0)!=0).any(1))+1
   for k in diff:
    if k>=P['mesi'][24] and np.array_equal(ids[k],ids[k-1]) and abs(w[k].sum()-w[k-1].sum())<1.e-10 and np.max(abs(w[k]-w[k-1]))<.1-1.e-10:
     h=np.searchsorted(diff,k,side='right');stop=diff[h] if h<len(diff) else N
     ch=np.flatnonzero((ids[k:stop]!=ids[k]).any(1))
     w[k:k+ch[0] if len(ch) else stop]=w[k-1]
  assert w.min()>=0 and w.sum(1).max()<=1.00000001
  yield ids,w,mode,v
def run(area):
 so='privB/'+area+'.so'
 subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared','privB/motore.cpp','-o',so],check=True)
 fn=ct.CDLL(so).run_et196
 i,p,d=ct.c_int,ct.c_void_p,ct.c_double
 fn.argtypes=list(br._load().argtypes)+[p,p,p,i,d,i,d,d,d,d,p,p,p,p,p,i,i];fn.restype=i
 P=dict(np.load('tmp201/piani_'+area+'.npz'));Y=dict(np.load('private/forecast'+area+'.npz'))
 q0=np.load('tmp/prices_'+area+'.npz')
 q={k:np.ascontiguousarray(q0[k]) for k in q0 if k not in ('calendar','close','UH','SA','sig','width','recover')}
 q['risk_mode']=q['risk_mode'].astype(np.uint8)
 days=pd.DatetimeIndex(q['dates']);n=len(days);m=P['mesi'][24:];start=m[0]
 if area=='TR':
  a=np.load('tmp201/olc.npz');cols=a['ids']
  op,low,high,close,volume,div,split,obs=np.moveaxis(a['raw'],2,0)
  valid=(obs==1)&(volume>0)&(low>0)&(high>=low)&(close>0)&(op>0)&(op<=high+1e-6)&(op>=low-1e-6)
  pc=pd.DataFrame(np.where(valid,close,np.nan)).ffill().shift().to_numpy()
  oldok=q['observed'][:,cols]&valid&(pc>0)
  opening=(op>0)&np.isfinite(op)&(pc>0);div=np.nan_to_num(div)
  hist=pd.DataFrame(np.where(valid,volume,0)).rolling(20).median().shift().fillna(0).to_numpy()
  threshold=np.zeros(q['O'].shape);threshold[:,cols]=.05*hist
  limitsL=np.floor(threshold);limitsP=np.zeros_like(threshold);limitsP[:,cols]=np.floor(.01*hist)
  loc=np.full(len(q['tickers']),-1,int);loc[cols]=np.arange(len(cols))
  masks=np.load('tmp10/segnali.npz')['masks']
  ref=pd.read_csv('eq10/conti.csv').set_index(['metodo','conto','modello','paniere','scenario'])
 buf=(br._Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 schedule=np.isin(np.arange(n),P['ix']).astype('u1')
 zero=np.zeros(n,np.int32);fixed=np.full((n,2),.055);results=[];check=[];plans=[]
 choices=[list(build(P,Y,q,j)) for j in range(91)]
 for j,pp in enumerate(choices):
  for b,(ids,w,mode,v) in enumerate(pp):
   delta=((ids!=pp[0][0])|(abs(w-pp[0][1])>1.e-10)).any(1)
   plans.append([area,j,models[b],delta[start:-1].sum(),delta[Y['ix']].sum()])
 pd.DataFrame(plans,columns='area j modello giorni modifiche'.split()).to_csv('privB/piani'+area+'.csv',index=False)
 for method,name in ([('apertura','P'),('apertura','L'),('replica','P'),('replica','L')] if area=='TR' else [('D2','D2')]):
  print(area,method,name,flush=True)
  if area=='TR':
   ok=oldok if method=='replica' else opening
   mark=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
   for k,vv in [('O',mark),('PC',np.where(pc>0,pc,mark)),('L',low),('observed',ok),('low_observed',ok)]:q[k][:,cols]=vv
   limits=limitsP if name=='P' else limitsL
  book=br.Broker(q,q['bm'].item())
  if area=='TR':
   confirm=book._buffers[2];confirm[:,cols]=np.where(np.isfinite(confirm[:,cols]),close,np.nan)
  paths=np.zeros((91,len(models),4,35));fills=[];sizes=[]
  for j,items in enumerate(choices):
   for b,(ids,w,mode,v) in enumerate(items):
    label=models[b];dyn=b==1 or 13 in v;dist=q['dist'] if dyn else fixed
    alert=P['alert'][j,1] if b==1 else P['alert'][j,0] if b==2 else zero
    book._buffers[5][:]=mode
    assert ids.flags.c_contiguous and w.flags.c_contiguous and dist.flags.c_contiguous and q['g'].dtype==float
    for s in range(4):
     out=np.zeros((4,n));cnt=np.zeros((3,n),np.int32)
     ac=np.zeros(n,np.int32);diag=np.zeros((n,13));fac=np.ones((n,3))
     stride=[u//dist.itemsize for u in dist.strides];impact=.003 if s%2 else .0015;slip=.002 if s==3 else .001
     def call(last):
      book._market.days=last+1
      return fn(book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*stride,dist.shape[1]==2,dist.itemsize==4,q['g'].ctypes.data,s,int(14 not in v),1,out.ctypes.data,cnt.ctypes.data,buf,alert.ctypes.data,schedule.ctypes.data,ac.ctypes.data,start,10000.,1,1.,.05,impact,slip,diag.ctypes.data,limits.ctypes.data if area=='TR' else None,threshold.ctypes.data if name=='P' else None,None,fac.ctypes.data,0,max(0,b-3))
     nt=call(n-1)
     assert 0<nt<=len(arr) and nt==cnt[0].sum() and (out[0,start:]>0).all(),(nt,b,j,s)
     f=arr[:nt].copy();k=f['day'];ii=f['id'];st=f['stop']>0;qty=f['quantity'];val=f['price']*qty
     assert np.max(abs(qty-np.rint(qty)))<1e-8 and q['observed'][k,ii].all()
     if area=='TR':
      l=loc[ii];assert (l>=0).all() and ok[k,l].all() and masks[j,ii].all() and (qty<=limits[k,ii]+1e-7).all()
     px=q['O'][k,ii].copy()
     if st.any():
      kk,jj=k[st],ii[st]
      dd=dist[kk-s//2,jj].astype(float) if dyn else np.full(len(kk),.055)
      old=np.array([qty[(ii==j1)&(k<k1)].sum()>.5 for k1,j1 in zip(kk,jj)])
      if b>=4:dd=np.where(old==(b==4),dd,.055)
      bar=q['PC'][kk,jj]*(1-dd)
      px[st]=np.minimum(px[st],bar)*(1-slip)
     assert np.max(abs(px-f['price']))<1e-7
     extra=np.where(qty<-threshold[k,ii]-1e-7,.005,0.) if name=='P' else 0
     assert np.max(abs(f['fee']-1-abs(val)*(impact+extra)))<1e-7
     bal=10000-np.cumsum(val+f['fee'])
     assert bal.min()>-1e-6 and np.min(bal[qty>0]-.05*val[qty>0])>-1e-6
     nav=out[0].copy()
     u,inv=np.unique(ii,return_inverse=True)
     ht=np.zeros((n-start,len(u)));np.add.at(ht,(k-start,inv),np.rint(qty));np.cumsum(ht,axis=0,out=ht)
     c=10000-np.bincount(k-start,val+f['fee'],minlength=n-start).cumsum()
     recon=c[:-1]+(ht[:-1]*q['O'][start+1:,u]).sum(1)
     er=np.max(abs(recon-nav[start+1:]))
     assert ht.min()>=0 and er<2e-6,(er,b,j,s)
     if area=='TR':nav[start+1:]+=np.cumsum((ht[:-1]*div[start+1:,loc[u]]).sum(1))
     paths[j,b,s]=nav[m];R=nav[m[1:]]/nav[m[:-1]]-1
     V=nav[start:];dd=1-V/np.maximum.accumulate(V);cg=(V[-1]/10000)**(365.2425/(days[-1]-days[start]).days)-1
     if area=='TR' and b<3:
      ref0=ref.loc[(method,name,label,P['r'][j],scenarios[s])]
      assert abs(cg-ref0.cagr)<1.e-8 and abs(dd.max()-ref0.dd)<1.e-8 and ref0.ordini==nt,(label,j,s,cg,ref0.cagr)
     results.append([area,method,name,j,label,scenarios[s],V[-1],cg,dd.max(),nt,st.sum(),(~old).sum() if st.any() else 0,cnt[2].sum(),f['fee'].sum(),abs(val).sum()/V.mean(),er,12**.5*R.mean()/R.std(ddof=1),12**.5*R.mean()/np.sqrt(np.mean(np.minimum(R,0)**2)),(abs(qty)>np.nan_to_num(volume[k,l])).sum() if area=='TR' else np.nan,(~oldok[k,l]).sum() if area=='TR' else np.nan])
     sizes.append(nt);fills.append(f)
     if j==90 and s==0:
      for last in m[[6,18,30]]:
       out.fill(0);cnt.fill(0);ac.fill(0);diag.fill(0);fac.fill(1)
       size=call(last)
       assert abs(out.ravel()[last]-recon[last-start-1])<2.e-6
       for col in f.dtype.names:np.testing.assert_array_equal(arr[:size][col],f[k<last][col])
  np.savez_compressed('privB/'+area+method+name+'.npz',nav=paths,sizes=sizes,fills=np.concatenate(fills),dates=days[m].values,models=models)
 pd.DataFrame(results,columns='area metodo conto j modello scenario finale cagr dd ordini stop stop_ingresso rientri costi rotazione errore sharpe sortino oltre nonvalidi'.split()).to_csv('privB/conti'+area+'.csv',index=False)
if __name__=='__main__':run(sys.argv[1])
