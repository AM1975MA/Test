"""EQ11. Da lab. Conti separati e controllo degli eseguiti per ricostruzione delle posizioni."""
from pathlib import Path
import numpy as np,pandas as pd,sys,ctypes as ct,subprocess
sys.path.insert(0,'et193')
import broker as br
T=Path('tmp11');O=Path('eq11')
models=['UNICA','X','UO','D3','EQ08-A','EQ09-B','EQ09-E','UNICA+E','X+E','X23','UO23']
scenarios=['base','costo','ritardo','congiunto']
def export(rows,n):
 pd.DataFrame(rows).to_csv(O/(n+'.csv'),index=False,float_format='%.12g')
def run():
 subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared','eq11/motore.cpp','-o','tmp11/motore.so'],check=True)
 fn=ct.CDLL('tmp11/motore.so').run_et196
 i,p,d=ct.c_int,ct.c_void_p,ct.c_double
 fn.argtypes=list(br._load().argtypes)+[p,p,p,i,d,i,d,d,d,d,p,p,p,p,p,i];fn.restype=i
 P=dict(np.load('tmp201/piani_TR.npz'));Z=dict(np.load(T/'segnali.npz'))
 q0=np.load('tmp/prices_TR.npz')
 q={k:np.ascontiguousarray(q0[k]) for k in q0 if k not in ('calendar','close','UH','SA','sig','width','recover')}
 q['risk_mode']=q['risk_mode'].astype(np.uint8)
 days=pd.DatetimeIndex(q['dates']);n=len(days);m=Z['m'];start=0;extra23=dict(np.load(T/'anticipati.npz'))
 a=np.load('tmp11/olc.npz');cols=a['ids']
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
  eq=3<=b<=6;mod=b in (7,8);dyn=b in (1,8,9)
  if eq:
   ids=np.ascontiguousarray(Z['picks'][j][active],dtype=np.int64)
   w=np.ascontiguousarray(Z['weights'][b-3,j][active])
   inactive=(active<0)|(Z['plans'][active]<first)
   ids[inactive]=1848;w[inactive]=0
   cap,dist,mode,plan,alert=uncapped,none,mode0,months,zero
  else:
   k=4 if dyn else 0
   ids=P['ids'][j,k];w=P['w'][j,k];mode=P['mode'][j,k]
   cap=q['g'];dist=q['dist'] if dyn else fixed
   plan=schedule;alert=P['alert'][j,1] if dyn else P['alert'][j,0] if b==2 else zero
   if b==9:w=extra23['w'][j]
   if b>=9:alert=extra23['alert'][j,int(dyn)]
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
  paths=np.zeros((91,11,4,83))
  fills=[];sizes=[];perf=[];num=0
  baseline=dict(np.load('tmp10/apertura_'+name+'.npz'))
  starts=np.r_[0,np.cumsum(baseline['sizes'])]
  for j,b,s in np.ndindex(91,11,4):
   row,nav,f,ac=test(b,j,s,0,n-1,'main')
   if j==90:
    for end in [m[12],m[36],m[48],m[72]]:
     _,part,f2,_=test(b,j,s,0,end,'prefix')
     np.testing.assert_array_equal(part,nav[:end+1])
     for col in f.dtype.names:np.testing.assert_array_equal(f2[col],f[col][f['day']<end])
    if b<9:
     _,rebased,ff,_=test(b,j,s,m[48],n-1,'restart')
     ind=(j*9+b)*4+s;sl=slice(starts[ind],starts[ind+1])
     np.testing.assert_allclose(rebased[m[48:]],baseline['nav'][j,b,s],atol=1e-6,rtol=0)
     for col in ['day','id','quantity','stop','price','fee']:
      np.testing.assert_allclose(ff[col],baseline['qty' if col=='quantity' else col][sl],atol=1e-8,rtol=0)
     num+=1
    monthly.extend(dict(conto=name,modello=models[b],scenario=scenarios[s],data=days[h],capitale=nav[h]) for h in m)
   paths[j,b,s]=nav[m];R=nav[m[1:]]/nav[m[:-1]]-1
   row.update(sharpe=12**.5*R.mean()/R.std(ddof=1),sortino=12**.5*R.mean()/np.sqrt(np.mean(np.minimum(R,0)**2)))
   results.append(row);perf.append(row);sizes.append(len(f));fills.append(f)
   if s==0:
    for tag,i0,i1 in [('iniziale',0,24),('sviluppo',24,48),('aggiunto',0,48),('EQ10',48,82)]+[(str(2020+i),12*i,min(82,12*i+12)) for i in range(7)]:
     a0,a1=m[i0],m[i1];v=nav[a0:a1+1];g=v[-1]/v[0];mask=(f['day']>=a0)&(f['day']<a1)
     parts.append(dict(conto=name,modello=models[b],paniere=P['r'][j],periodo=tag,dal=days[a0],al=days[a1],rendimento=g-1,cagr=g**(365.2425/(days[a1]-days[a0]).days)-1,dd=1-min(v/np.maximum.accumulate(v)),ordini=mask.sum(),avvisi=np.count_nonzero(ac[a0:a1])))
   if b==10 and s==3 and j%20==0:print(name,j,flush=True)
  ff=np.concatenate(fills)
  np.savez_compressed(T/(name+'.npz'),nav=paths,sizes=sizes,day=ff['day'].astype('u2'),id=ff['id'].astype('u2'),qty=ff['quantity'].round().astype('i4'),stop=ff['stop'].astype('u1'),price=ff['price'],fee=ff['fee'])
  checks.append(dict(conto=name,conti=len(perf),ordini=sum(sizes),repliche=num,prefissi=176,errore=max(r['errore'] for r in perf)))
  print(checks[-1],flush=True)
 export(results,'conti');export(parts,'periodi');export(checks,'audit');export(events,'episodi');export(monthly,'mesi')
if __name__=='__main__':run()
