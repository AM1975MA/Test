"""EQ15. Riproduzione di EQ10/11/12 con piani datati. Nucleo contabile da EQ13."""
from pathlib import Path
import numpy as np,pandas as pd,sys,ctypes as ct,subprocess
sys.path.insert(0,'et193')
import broker as br
T=Path('tmp12');O=Path('eq15')
models=['UNICA','X','UO','PARI_D','PARI_X']
scenarios=['base','costo','ritardo','congiunto']
def export(rows,n):
 pd.DataFrame(rows).to_csv(O/(n+'.csv'),index=False,float_format='%.12g')
def run(tag):
 old=tag in ('S','F','K'); B=Path('tmp11') if old else Path('esecuzione')/tag
 subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared','eq11/motore.cpp','-o','tmp12/motore'+tag+'.so'],check=True)
 fn=ct.CDLL('tmp12/motore'+tag+'.so').run_et196
 i,p,d=ct.c_int,ct.c_void_p,ct.c_double
 fn.argtypes=list(br._load().argtypes)+[p,p,p,i,d,i,d,d,d,d,p,p,p,p,p,i];fn.restype=i
 P=dict(np.load('tmp201/piani_TR.npz' if old else B/'piani.npz'));Z=dict(np.load(B/'segnali.npz'))
 q0=np.load('tmp/prices_TR.npz' if old else T/'prices_TR.npz')
 q={k:np.ascontiguousarray(q0[k]) for k in q0 if k not in ('calendar','close','UH','SA','sig','width','recover')}
 q['risk_mode']=q['risk_mode'].astype(np.uint8)
 days=pd.DatetimeIndex(q['dates']);n=len(days);m=Z['m'];start=0;
 if not old:q['dist']=np.load(T/tag/'dist_TR.npy')
 a=np.load(B/'olc.npz');cols=a['ids']
 op,low,high,close,volume,div,split,obs=np.moveaxis(a['raw'],2,0)
 valid=(obs==1)&(volume>0)&(low>0)&(high>=low)&(close>0)&(op>0)&(op<=high+1e-6)&(op>=low-1e-6)
 pc=a['pc']
 oldok=q['observed'][:,cols]&valid&(pc>0)
 opening=(op>0)&np.isfinite(op)&(pc>0)
 div=np.nan_to_num(div)
 hist=a['med']
 threshold=np.zeros(q['O'].shape);threshold[:,cols]=.05*hist
 limitsL=np.floor(threshold);limitsP=np.zeros_like(threshold);limitsP[:,cols]=np.floor(.01*hist)
 loc=np.full(len(q['tickers']),-1,int);loc[cols]=np.arange(len(cols))
 buf=(br._Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 schedule=np.isin(np.arange(n),P['ix']).astype('u1')
 months=np.isin(np.arange(n),Z['plans']).astype('u1')
 active=np.searchsorted(Z['plans'],np.arange(n),side='right')-1
 zero=np.zeros(n,np.int32);mode0=np.ones(n,np.uint8)
 fixed=np.full((n,2),.055);none=np.ones_like(fixed);uncapped=np.ones(n)
 E=Z['E'];masks=Z['masks'];results=[];windows=[];checks=[];events=[];monthly=[]
 def test(b,j,s,first,last,suffix):
  eq=b>=3;mod=False;dyn=b==1
  h=j if len(V['ids'])==91 else 0
  l=int(b in (1,4))
  ids=V['ids'][h,l]
  plan=schedule
  if eq:
   w=np.ascontiguousarray((ids<1848)*.5)
   cap,dist,mode,alert=uncapped,none,mode0,zero
  else:
   mode=V['mode'][h,l];w=V['w'][h,l]
   cap=q['g'];dist=q['dist'] if dyn else fixed
   alert=V['alert'][h,l] if b else zero
  book=original
  book._buffers[5][:]=mode
  book._market.days=last+1
  assert ids.flags.c_contiguous and w.flags.c_contiguous and alert.dtype==np.int32 and mode.dtype==np.uint8
  out=np.zeros((4,last+1));cnt=np.zeros((3,last+1),np.int32)
  ac=np.zeros(n,np.int32);diag=np.zeros((n,13));fac=np.ones((n,3))
  stride=[u//dist.itemsize for u in dist.strides]
  impact=.003 if s%2 else .0015;slip=.002 if s==3 else .001
  nt=fn(book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*stride,dist.shape[1]==2,dist.itemsize==4,cap.ctypes.data,s,1,int(not eq),out.ctypes.data,cnt.ctypes.data,buf,alert.ctypes.data,plan.ctypes.data,ac.ctypes.data,first,10000.,1,1.,.05,impact,slip,diag.ctypes.data,limits.ctypes.data,threshold.ctypes.data if name=='P' else None,E.ctypes.data if mod else None,fac.ctypes.data,int(eq))
  assert 0<nt<=len(arr) and nt==cnt[0].sum() and (out[0,first:]>0).all(),(nt,b,j,s,first,last)
  f=arr[:nt].copy();k=f['day'];ii=f['id'];l=loc[ii];st=f['stop']>0
  qty=f['quantity'];v=f['price']*qty
  assert (k>=first).all() and (k<last).all() and (l>=0).all() and ok[k,l].all() and masks[j,ii].all()
  assert np.max(abs(qty-np.rint(qty)))<1e-8 and (qty<=limits[k,ii]+1e-7).all()
  if eq:assert not st.any() and not ac.any()
  px=op[k,l].copy()
  if st.any():
   kk,ll=k[st],l[st]
   bar=pc[kk,ll]*(1-(dist[kk-s//2,ii[st]].astype(float) if dyn else .055))
   assert ((low[kk,ll]<=bar+1e-8)|(px[st]<=bar+1e-8)).all()
   px[st]=np.minimum(px[st],bar)*(1-slip)
  assert np.max(abs(px-f['price']))<1e-7
  extra=np.where((qty<-threshold[k,ii]-1e-7)&(name=='P'),.005,0.)
  assert np.max(abs(f['fee']-1-abs(v)*(impact+extra)))<1e-7
  bal=10000-np.cumsum(v+f['fee'])
  assert bal.min()>-1e-6 and np.min(bal[qty>0]-.05*v[qty>0])>-1e-6
  c=10000-np.bincount(k,v+f['fee'],minlength=last+1).cumsum()
  u,inv=np.unique(l,return_inverse=True)
  ht=np.zeros((last+1,len(u)));np.add.at(ht,(k,inv),np.rint(qty));np.cumsum(ht,axis=0,out=ht)
  nav=out[0];recon=c[:-1]+(ht[:-1]*mark[1:last+1,u]).sum(1)
  er=np.max(abs(recon[first:]-nav[first+1:]))
  assert ht.min()>=0 and er<2e-6,(er,b,j,s)
  nav[1:]+=np.cumsum((ht[:-1]*div[1:last+1,u]).sum(1))
  raw,lam,adj=fac[first:last].T;cut=raw<1
  onset=cut&~np.r_[False,cut[:-1]]
  if mod:
   pos=np.maximum.accumulate(np.where(onset,np.arange(first,last),0))
   assert np.allclose(lam[cut],E[pos[cut]-s//2],rtol=0,atol=1e-15)
   assert np.allclose(adj,1-lam*(1-raw)) and (adj>=raw-1e-14).all()
  else:assert np.array_equal(raw,adj)
  if mod and j==90 and suffix=='main' and s==0:
   for h in np.flatnonzero(cut):
    events.append(dict(metodo=method,conto=name,modello=models[b],data=days[first+h],inizio=days[pos[h]],ultimo_dato_E=days[pos[h]-1],fattore=raw[h],intensita=lam[h],modulato=adj[h]))
  val=nav[first:];dd=1-val/np.maximum.accumulate(val)
  item=dict(metodo=method,conto=name,modello=models[b],paniere=P['r'][j],scenario=scenarios[s],inizio=days[first],fine=days[last],
   finale=val[-1],cagr=(val[-1]/10000)**(365.2425/(days[last]-days[first]).days)-1,dd=dd.max(),minimo=days[first+dd.argmax()],
   ordini=nt,stop=st.sum(),costi=f['fee'].sum(),oltre_volume=(abs(qty)>np.nan_to_num(volume[k,l])).sum(),
   non_convalidati=(~oldok[k,l]).sum(),volume_zero=(volume[k,l]==0).sum(),avvisi=np.count_nonzero(ac),blocchi=diag[:,2].sum(),
   episodi=onset.sum(),giorni=cut.sum(),modifiche=(adj>raw+1e-12).sum(),errore=er,cassa=np.mean(c[first:last]/val[:-1]))
  item['rotazione']=out[2].sum()
  return item,nav,f,ac
 method='apertura'
 ok=opening
 mark=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
 for k,vv in [('O',mark),('PC',np.where(pc>0,pc,mark)),('L',low),('observed',ok),('low_observed',ok)]:q[k][:,cols]=vv
 original=br.Broker(q,q['bm'].item())
 confirm=original._buffers[2];confirm[:,cols]=np.where(np.isfinite(confirm[:,cols]),close,np.nan)
 parts=[]
 for name in ['L','P']:
  limits=limitsP if name=='P' else limitsL
  base=dict(np.load(B/(name+'.npz')))
  assert np.array_equal(P['r'][:91],np.load('tmp201/piani_TR.npz')['r'][:91])
  assert np.array_equal(masks,np.load('tmp11/segnali.npz')['masks'])
  V=({key:np.ascontiguousarray(P[key][:91][:,[0,4]]) for key in ['ids','w','mode']}|{'alert':P['alert'][:91]}) if old else dict(np.load(T/(tag+'.npz')))
  if not old:schedule=np.isin(np.arange(n),V['ix']).astype('u1')
  if tag in ('F','K'):
   fixedpar=dict(np.load(T/('fisso'+tag+'.npz')));V['w'][:,1]=fixedpar['w'];V['alert']=fixedpar['alert'];q['dist']=fixedpar['dist']
  for shift in [0,48]:
   ref=base if not shift else dict(np.load('tmp10/apertura_'+name+'.npz')) if old else None
   if tag in ('F','K'):ref=None
   if ref:
    off=np.r_[0,np.cumsum(ref['sizes'])]
    if shift:
     et=dict(np.load('tmp201/'+name+'.npz'))
     rep=dict(np.load('tmp10/replica_'+name+'.npz'));off3=np.r_[0,np.cumsum(rep['sizes'])]
     off2=np.r_[0,np.cumsum(et['sizes'].ravel())]
   paths=[];stats=[];orders=[];chk=0;err=0;err2=0
   for j,b,s in np.ndindex(91,3,4):
    row,nav,f,ac=test(b,j,s,m[shift],n-1,'main')
    val=nav[m[shift:]];paths.append(val)
    if ref:
     ix=(j*ref['nav'].shape[1]+b)*4+s;sl=slice(off[ix],off[ix+1])
     err=max(err,np.max(abs(val-ref['nav'][j,b,s])))
     for col in ['day','id','quantity','stop','price','fee']:
      np.testing.assert_allclose(f[col],ref['qty' if col=='quantity' else col][sl],atol=1e-8,rtol=0)
     chk+=len(f)
     if shift:
      ib=list(et['models']).index(models[b]);h=(j*3+ib)*4+s
      err2=max(err2,np.max(abs(rep['nav'][j,b,s]-et['nav'][j,ib,s,m[shift:]])))
      for col in et['fills'].dtype.names:
       np.testing.assert_allclose(rep[col][off3[ix]:off3[ix+1]],et['fills'][col][off2[h]:off2[h+1]],atol=1e-8,rtol=0)
    if j==90 and s==0:
     for end in m[[60,72] if shift else [12,36,48,72]]:
      _,part,f2,_=test(b,j,s,m[shift],end,'prefix')
      np.testing.assert_array_equal(part[m[shift]:],nav[m[shift]:end+1])
      np.testing.assert_array_equal(f2,f[f['day']<end])
    if s==0:
     for lo,hi in [(k,min(k+12,82)) for k in range(shift,82,12)]+[(shift,82)]+([(0,48),(48,82)] if not shift else []):
      x,y=m[lo],m[hi];u=nav[x:y+1];mask=(f['day']>=x)&(f['day']<y)
      stats.append([tag,name,2020+shift//12,models[b],int(P['r'][j]),str(days[x].date()),str(days[y].date()),hi-lo,u[0],u[-1],u[-1]/u[0]-1,(u[-1]/u[0])**(365.2425/(days[y]-days[x]).days)-1,1-np.min(u/np.maximum.accumulate(u)),mask.sum(),f['fee'][mask].sum()])
    row.update(ramo=tag);results.append(row)
   assert max(err,err2)<1e-5
   key=tag+name+str(shift);np.save(T/('eq15_'+key+'.npy'),np.array(paths).reshape(91,3,4,-1))
   pd.DataFrame(stats,columns='ramo conto origine modello paniere dal al mesi iniziale finale rendimento cagr dd ordini costi'.split()).to_csv(T/('periodi_'+key+'.csv'),index=False)
   checks.append([tag,name,shift,len(paths),sum(t['ordini'] for t in results[-len(paths):]),chk,err if ref else np.nan,err2 if shift and tag=='S' else np.nan,max(t['errore'] for t in results[-len(paths):])])
   print(checks[-1],flush=True)
 pd.DataFrame(checks,columns='ramo conto offset conti ordini ordini_archivio max_nav max_et201 quadratura'.split()).to_csv(T/('audit15_'+tag+'.csv'),index=False)
 export(results,'conti_'+tag)
if __name__=='__main__':run(sys.argv[1])
