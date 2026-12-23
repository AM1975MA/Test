"""Riutilizzo dei due motori EQ13T, con confronti accoppiati."""
from pathlib import Path
import numpy as np,pandas as pd,sys
T=Path('tmp12');R=Path('eq14')
auto='auto' in sys.argv
outdir=T/'ord14';outdir.mkdir(exist_ok=True)
def config(area,masked):
 V={k:dict(np.load(T/(('test_' if masked else area+'_')+k+'.npz'))) for k in ['AM','CM','C']}
 x=V['CM'];ix=x['ix']
 nc=len(np.load(T/f'prices_{area}.npz')['tickers'])-2
 n=x['ids'].shape[-2];nmask=91 if masked else 1
 v=dict(np.load(T/f'storico{area}.npz'))
 if auto:v.update(dict(np.load(T/f'auto{area}.npz')))
 raw=np.load(T/'prima/plans_TR_NO_CLUSTER.npz') if masked else None
 if masked:
  group=np.load('esecuzione/C/piani.npz')['r']
  pre=raw['plan'][group][:,raw['ix'].searchsorted(ix),:2].astype(int)
  np.testing.assert_array_equal(pre[-1],v['U109'])
 def freeze(t):
  return t if masked else {k:y[None] for k,y in t.items() if k in ['ids','w','mode','alert']}|dict(ix=t['ix'])
 for key,t in V.items():V[key]=freeze(t)
 x=V['CM']
 for k,vs in v.items():
  if auto!=(k in ['AL','AP','H149']):continue
  if masked and k=='U109':a=pre
  else:a=vs[None]
  ids=np.full((len(a),2,n,2),nc,'i8')
  for j,(u,end) in enumerate(zip(ix,np.r_[ix[1:],n])):ids[:,1,u:end]=a[:,j,None]
  yield k,4,dict(x,ids=ids),[90] if len(a)==1 else range(91)
 if auto:return
 for k,ref,b in [('AF','AM',4),('AX','AM',1),('F7','CM',4),('DIN','CM',4),('PESI','CM',4),('DIF','CM',1),('XM','CM',1),('X','C',1)]:
  z=V[ref].copy()
  if k=='DIF':z['alert']=np.zeros_like(z['alert'])
  if k in ['DIN','PESI']:
   z['w']=z['w'].copy()
   if k=='DIN':
    for u,end in zip(ix,np.r_[ix[1:],n]):
     f=z['w'][:,1,u];w=f/f.sum(1,keepdims=True)
     z['w'][:,1,u:end]=w[:,None]
     z['ids']=z['ids'] if u!=ix[0] else z['ids'].copy()
     z['ids'][:,1,u:end]=z['ids'][:,1,u,None]
  yield k,b,z,range(nmask) if masked else [90]
def save(m,k,j,s,nav,f):
 np.savez_compressed(outdir/f'{m}_{k}_{j}_{s}.npz',nav=nav,ordini=f)
def frazioni():
 code=Path('eq13t/conti.py').read_text().split(" for label in ['A'")[0]
 code=code.replace("w=np.ascontiguousarray((ids<cash)*.5)","w=np.ascontiguousarray((ids<cash)*.5) if label not in ['DIN','PESI'] else w")
 code=code.replace("np.savez_compressed(T/('_'.join(base.values())+'.npz'),nav=nav,ordini=f,avvisi=ac)","save(m,label,90,s,nav,f)")
 code+="""
 for label,b,Z,_ in config(m,False):
  V={k:v[0] for k,v in Z.items() if k!='ix'}
  schedule=np.isin(np.arange(n),Z['ix']).astype('u1')
  brake=np.load(T/('A' if label=='AX' else 'C')/f'dist_{m}.npy')
  for s in range(4):sim(m,label,b,s)
 print(m,flush=True)
"""
 env=globals().copy();exec(code,env)
 df=pd.DataFrame(env['results']).query("periodo=='intero'").rename(columns={'ramo':'fase'}).assign(paniere=0)
 return df
def prudente():
 code=Path('eq13/conti.py').read_text().split(" for name in ['L','P']:")[0]
 code=code.replace("a=np.load(B/'olc.npz');cols=a['ids']","a=np.load(T/'barre.npz');cols=np.arange(1848)")
 code=code.replace("w=np.ascontiguousarray((ids<1848)*.5)","w=np.ascontiguousarray((ids<1848)*.5) if label not in ['DIN','PESI'] else V['w'][h,l]")
 code+="""
 name='P';limits=limitsP
 for label,b,V,groups in config('TR',True):
  q['dist']=np.load(T/('A' if label=='AX' else 'C')/'dist_TR.npy')
  schedule=np.isin(np.arange(n),V['ix']).astype('u1')
  for j in groups:
   for s in range(4):
    row,nav,f,ac=test(b,j,s,0,n-1,'main')
    save('P',label,j,s,nav,f)
    rr=nav[m[1:]]/nav[m[:-1]]-1
    results.append(dict(row,area='P',fase=label,sharpe=12**.5*rr.mean()/rr.std(ddof=1)))
  print(label,flush=True)
 return pd.DataFrame(results)
"""
 env=globals().copy();exec(code,env)
 return env['run']('C')
if __name__=='__main__':
 for key,fn in [('F',frazioni),('P',prudente)]:
  if sys.argv[1]!=key:continue
  df=fn()
  df.to_csv(R/(key+('auto' if auto else 'base')+'.csv'),index=False,float_format='%.12g')
