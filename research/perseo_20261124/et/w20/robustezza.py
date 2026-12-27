"""Completamento degli stress sulle 16 celle W20B già fissate. Nessuna ristima."""
from motore import *
from separa import layers
labs=[code+str(i)+str(j)+str(k) for code in ['R','D'] for i,j,k in product([0,1],repeat=3)]
ref=labs.index('R110')
def block(task):
 g,m=task
 z=model.market(m)
 keep=U[f'{g}_{m}_B']
 with np.load(priv/(g+'_'+m+'.npz')) as orig,np.load(priv/('B_'+g+'_'+m+'.npz')) as other:
  st=int(orig['start']);end=z.n-1;mo=orig['month'];dates=pd.DatetimeIndex(orig['dates'])
  yr=(dates[-1]-dates[0]).days/365.2425
  rows=[];paths={}
  for k in labs:
   front=k[0];attrs=[]
   for name in fields:
    mat=orig[front+'_'+name]
    # Se il simulatore ritarda, anche il primo bersaglio va ricavato dal piano originale.
    attrs.append(mat)
   assert all(len(x)==end-st for x in attrs)
   np.testing.assert_array_equal(orig['R_PARI'],other['R010'])
   np.testing.assert_array_equal(orig['R_PARI_ord'],other['R010_ord'])
   expected=layers(attrs,int(k[1]),int(k[2]),bool(int(k[3])))
   for dim,v in zip(fields,expected):np.testing.assert_array_equal(other[k+'_'+dim],v)
  # Ricalcolare il piano completo, incluso il prefisso necessario per simulare eventuali ritardi.
  pp={}
  for mk in M:
   with np.load(W/'piani'/g/(mk+'_B.npz')) as p:pp[mk]={k:p[k] for k in p.files}
  def provide(mk,typ):return pp[mk][typ],pp[mk][typ+'_mode']
  model.choices=provide
  pred=model.train(('NO_CLUSTER',0))
  lib=C.getlib(m,pp[m],pred);raw=assembly(m,z,pp[m])
  src={'R':tuple(x[0] for x in lib),'D':finalvote(lib,vote(raw)['D'],z.cash,C.ensemble(lib,z.cash)[2:])}
  for k in labs:
   plan=layers(src[k[0]],int(k[1]),int(k[2]),bool(int(k[3])))
   for dim,v in zip(fields,plan):np.testing.assert_array_equal(other[k+'_'+dim],v[st:end])
   for sc in stress:
    v,o,lim,er,cash=run(m,plan,st,end,sc,True)
    assert keep[o['id']].all() and cash>-1e-6 and er<1e-6
    key=k if sc=='base' else k+'_'+sc
    if key in other:
     np.testing.assert_array_equal(v,other[key]);np.testing.assert_array_equal(o,other[key+'_ord'])
    paths[key]=v;paths[key+'_ord']=o
    rows.append([m,g,sc,k,100*((v[-1]/10000)**(1/yr)-1),100*(v/np.maximum.accumulate(v)-1).min(),len(o),o['fee'].sum(),er])
  np.savez_compressed(priv/('S_'+g+'_'+m+'.npz'),**paths)
  log=np.array([[np.diff(np.log(paths[k if sc=='base' else k+'_'+sc][mo])) for k in labs] for sc in stress])
  return rows,log,yr
if __name__=='__main__':
 assert __debug__
 C.raw={m:C.pre(m) for m in M}
 gs=['FULL']+[f'{i:02}{j}' for i in range(1,16) for j in 'AB']
 rng=np.random.default_rng(20261227)
 idx=(rng.integers(0,34,(10000,6,1))+np.arange(6))%34;idx=idx.reshape(-1,36)[:,:34]
 counts=np.stack([np.bincount(i,minlength=34) for i in idx])
 rows=[];ci=[];samples=[];vals=[]
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
  for m in ['TR','USA','EU']:
   items=pool.map(block,[(g,m) for g in gs],chunksize=1)
   rows.extend(v for item in items for v in item[0])
   yr=items[0][2];assert all(x[2]==yr for x in items)
   for isc,sc in enumerate(stress):
    logs=np.stack([x[1][isc] for x in items])
    obs=100*np.expm1(logs.sum(-1)/yr)
    dd=np.array([[r[5] for r in x[0] if r[2]==sc] for x in items])
    yy=np.array([[r[4] for r in x[0] if r[2]==sc] for x in items])
    np.testing.assert_allclose(obs,yy,rtol=0,atol=1.e-9)
    sims=100*np.expm1((counts@logs.reshape(-1,34).T/yr).reshape(-1,len(gs),len(labs)))
    for i,k in enumerate(labs):
     if i==ref:continue
     for lab,sl in [('catalogo',slice(0,1)),('panieri',slice(1,None))]:
      df=obs[sl,i]-obs[sl,ref];dg=dd[sl,i]-dd[sl,ref]
      z=np.median(sims[:,sl,i]-sims[:,sl,ref],axis=1)
      vals.append(np.median(df));samples.append(z)
      ci.append([m,sc,lab,k,np.median(obs[sl,i]),np.median(dd[sl,i]),np.median(df),np.median(dg),sum(df>1.e-8),sum((df>1.e-8)&(dg>1.e-8))])
 assert len(ci)==270 and len(rows)==93*16*3
 sims=np.array(samples);sd=sims.std(1,ddof=1);x=np.array(vals)
 mult=np.quantile(np.max(abs((sims-x[:,None])/np.maximum(1e-10,sd[:,None])),axis=0),.95)
 df=pd.DataFrame(ci,columns='area scenario ambito codice CAGR maxDD delta_R delta_DD_R batte_R entrambi'.split())
 df['basso']=x-mult*sd;df['alto']=x+mult*sd
 df.to_csv(out/'robustezza.csv',index=False,float_format='%.10g')
 raw=pd.DataFrame(rows,columns='area gruppo scenario codice CAGR maxDD ordini costi erroreNAV'.split())
 raw.to_csv(priv/'robustezza.csv',index=False,float_format='%.13g')
 print('Robustezza',len(rows),'errore massimo',raw.erroreNAV.max(),'intervalli escluso zero',sum((df.basso>0)|(df.alto<0)))
