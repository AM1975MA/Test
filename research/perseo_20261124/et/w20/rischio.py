"""W20C. Graduatoria unica, pesi condizionati al sostegno e rischio interno."""
from motore import *
from separa import layers
names=['D','B','D101','STORICO','R001','R011','K']
def core(job):
 g,tag,only=job;now=time.time();result=[];fits=[];volumes=[];name='T123' if only else g
 pp={}
 for m in M:
  with np.load(W/'piani'/g/(m+'_'+(tag if not only or only==m else 'B')+'.npz')) as file:pp[m]={k:file[k] for k in file.files}
 def provide(m,typ):return pp[m][typ],pp[m][typ+'_mode']
 model.choices=provide;pred=model.train(('NO_CLUSTER',0))
 for m in M:
  if only and m!=only:continue
  old=np.load(priv/(name+'_'+m+'.npz'));b=np.load(priv/('B_'+name+'_'+m+'.npz'))
  z=model.market(m);d=z.days;init,st,en=int(old['init']),int(old['start']),z.n-1
  mo=old['month']+st;cuts=old['cuts'];yr=(d[en]-d[st]).days/365.2425
  keep=U[f'{g}_{m}_{tag}'];allowed=np.r_[keep,True,True]
  lib=C.getlib(m,pp[m],pred);raw=assembly(m,z,pp[m])
  R=tuple(x[0] for x in lib);common=C.ensemble(lib,z.cash)[2:]
  alpha=vote(raw)['D'];D=finalvote(lib,alpha,z.cash,common)
  # Normalizzare il voto solo tra le coppie della branca storica, anche in caso di coppie condivise.
  q=np.sort(raw[:,9:],axis=-1);u=1/(q[:,:,None,:]==q[:,None,:,:]).all(-1).sum(-1)
  H=finalvote([x[9:] for x in lib],u/u.sum(1,keepdims=True),z.cash,common)
  index=np.maximum(0,mo[:-1].searchsorted(np.arange(z.n),side='right')-1)
  a,bb=b['coeff'][index].T
  B=layers(D,a,bb,True)
  # Calcolo del sostegno grezzo prima di applicare il limite a due nomi.
  idx,w=R[:2];total=w.sum(1);score=np.zeros_like(w)
  for j in range(2):
   same=lib[0]==idx[None,:,j,None]
   score[:,j]=np.sum(np.sum(lib[1]*same,axis=-1)*alpha.T,axis=0)*(w[:,j]>0)
  counts=(w>0).sum(1);den=score.sum(1)
  eq=(w>0)/np.maximum(counts,1)[:,None]
  rel=np.divide(score,den[:,None],out=eq.copy(),where=den[:,None]>0)
  weight=.5*(eq+rel)*total[:,None]
  np.testing.assert_allclose(weight.sum(1),total,atol=1e-12)
  assert np.array_equal(weight>0,w>0)
  K=(idx,weight,R[2],np.ones(z.n,bool),*R[4:])
  plans={'R':R,'D':D,'B':B,'D101':layers(D,1,0,True),'STORICO':H,'R001':layers(R,0,0,True),'R011':layers(R,0,1,True),'K':K}
  for label,plan in plans.items():
   if label=='K':continue
   for k,x in zip(fields,plan):np.testing.assert_array_equal(x[st:en],(old if label in ['R','D'] else b)[label+'_'+k])
  av=[];data={};npref=0
  for k,pl in plans.items():
   calc=pl if k!='B' else layers(D,.5,.5,True)
   v,f=run(m,calc,init,cuts[-1]);av.append(v)
   for c in cuts[[0,17]]:
    u,o=run(m,calc,init,c)
    np.testing.assert_array_equal(u,v[:len(u)]);np.testing.assert_array_equal(o,f[f['day']<c]);npref+=1
  data['train']=av=np.array(av)
  h=np.flatnonzero(~d.to_period('M').duplicated())[35:69]
  scale=[]
  for i,(l,c) in enumerate(zip(h,cuts)):
   assert d[c].to_period('M').ordinal-d[l].to_period('M').ordinal==12 and c<mo[i]-5
   hist=av[:,l-init:c-init+1]
   sd=(hist[:,1:]/hist[:,:-1]-1).std(1,ddof=1)*np.sqrt(252)
   assert sd.min()>0
   ss=np.minimum(1,sd[0]/sd);scale.append(ss)
   for j,k in enumerate(plans):fits.append([name,m,str(d[mo[i]].date()),str(d[l].date()),str(d[c].date()),k,100*sd[j],ss[j]])
  data['scale']=np.array(scale)
  for j,k in enumerate(names):
   plan=plans[k];scale=data['scale'][index,j+1]
   plans['X'+k]=(plan[0],plan[1]*scale[:,None],*plan[2:])
  for lab,plan in plans.items():
   ids,w=plan[:2];assert allowed[ids[st:en]].all() and (w>=0).all() and w.sum(1).max()<=1+1e-10
   for k,x in zip(fields,plan):data[lab+'_'+k]=x[st:en]
   for sc in stress:
    v,f,lim,er,cash=run(m,plan,st,en,sc,True)
    assert keep[f['id']].all()
    if sc=='base':
     c=mo[17];v2,f2=run(m,plan,st,c);npref+=1
     np.testing.assert_array_equal(v[:len(v2)],v2);np.testing.assert_array_equal(f[f['day']<c],f2)
    key=lab if sc=='base' else lab+'_'+sc
    if lab in ['R','D','B','STORICO']:
     ref=old if lab in ['R','D'] else b
     np.testing.assert_array_equal(v,ref[key]);np.testing.assert_array_equal(f,ref[key+'_ord'])
    data[key]=v;data[key+'_ord']=f
    r=v[1:]/v[:-1]-1;vy=v[mo[[0,12,24,34]]-st];dd=100*(v/np.maximum.accumulate(v)-1).min()
    result.append([name,m,sc,lab,100*((v[-1]/10000)**(1/yr)-1),dd,v[-1],np.sqrt(252)*r.mean()/r.std(ddof=1),len(f),f['stop'].sum(),f['fee'].sum(),lim,er,cash,*list(100*(vy[1:]/vy[:-1]-1)),100*r.std(ddof=1)*np.sqrt(252)])
    if m=='TR' and name=='FULL':
     q=f[f['qty']>0];i,j=q['day'],q['id'];sz=q['qty']
     med=conto.griglia(m,True)[5][i,j];vv=vol[i,j]
     volumes.append([lab,sc,len(sz),sum(~(vv>0)),sum((vv>0)&(sz>vv)),sum(~(med>0)),sum((med>0)&(sz>.01*med+1.e-9)),np.max(sz[vv>0]/vv[vv>0])*100])
  old.close();b.close();data['n_prefix']=npref
  np.savez_compressed(priv/('X_'+name+'_'+m+'.npz'),**data)
 print(name,round(time.time()-now,2),flush=True)
 return result,fits,volumes
def report(df,fit,volumes):
 df.to_csv(priv/'rischio.csv',index=False,float_format='%.13g')
 fit.to_csv(priv/'scale.csv',index=False,float_format='%.13g')
 volumes.to_csv(out/'liquidita.csv',index=False,float_format='%.9g')
 rec=[];ci=[];stats=[]
 rng=np.random.default_rng(20261227)
 idx=(rng.integers(0,34,(10000,6,1))+np.arange(6))%34;idx=idx.reshape(-1,36)[:,:34]
 counts=np.stack([np.bincount(i,minlength=34) for i in idx])
 methods=['R',*names,*['X'+k for k in names]]
 for area in ['TR','USA','EU']:
  for sc in stress:
   a=df.query("area==@area and scenario==@sc and gruppo!='T123'");full=a.query("gruppo=='FULL'").set_index('metodo')
   q=a[a.gruppo!='FULL'];r=q[q.metodo=='R'].set_index('gruppo')
   for k in methods:
    b=q[q.metodo==k].set_index('gruppo').loc[r.index];u=full.loc[k]
    dc=b.CAGR-r.CAGR;dd=b.maxDD-r.maxDD
    key=k[1:] if k.startswith('X') else None
    scale=fit.query("area==@area and metodo==@key and gruppo!='T123'").peso.median() if key else 1.
    rec.append([area,sc,k,u.CAGR,u.maxDD,u.vol,b.CAGR.median(),b.maxDD.median(),b.vol.median(),dc.median(),dd.median(),sum(dc>1.e-8),sum((dd>1.e-8)&(dc>1.e-8)),(b.CAGR<0).sum(),b.CAGR.quantile(.1),b.Sharpe.median(),b.costi.median(),scale])
  series=[]
  for g in groups:
   with np.load(priv/('X_'+g+'_'+area+'.npz')) as x,np.load(priv/(g+'_'+area+'.npz')) as old:
    mo=old['month'];d=pd.DatetimeIndex(old['dates']);yr=(d[-1]-d[0]).days/365.2425
    series.append(np.array([np.diff(np.log(x[k][mo])) for k in methods]))
  a=np.array(series);obs=100*np.expm1(a.sum(-1)/yr)
  b=df.query("area==@area and scenario=='base' and gruppo!='T123'").pivot(index='gruppo',columns='metodo',values='CAGR')
  np.testing.assert_allclose(obs,b.loc[groups,methods].values,atol=1.e-8,rtol=0)
  sims=100*np.expm1((counts@a.reshape(-1,34).T/yr).reshape(-1,len(groups),len(methods)))
  for k,l in [('X'+k,'R') for k in names]+[('K','R011')]:
   i=methods.index(k);j=methods.index(l);delta=obs[:,i]-obs[:,j];sd=sims[:,:,i]-sims[:,:,j]
   for lab,y,s in [('catalogo',delta[0],sd[:,0]),('panieri',np.median(delta[1:]),np.median(sd[:,1:],axis=1))]:
    ci.append([area,lab,k,l,y,s])
 sims=np.array([v[-1] for v in ci]);sd=sims.std(1,ddof=1);z=np.array([v[-2] for v in ci])
 mult=np.quantile(np.max(abs((sims-z[:,None])/np.maximum(1e-10,sd[:,None])),axis=0),.95)
 pd.DataFrame([x[:-1]+[x[-2]-mult*t,x[-2]+mult*t] for x,t in zip(ci,sd)],columns='area ambito metodo riferimento scarto basso alto'.split()).to_csv(out/'intervalli_rischio.csv',index=False,float_format='%.10g')
 pd.DataFrame(rec,columns='area scenario metodo catalogo DD_catalogo vol_catalogo mediana DD_mediano vol_mediana delta_R delta_DD_R batte_R entrambi perdite p10 Sharpe costi scala'.split()).to_csv(out/'rischio.csv',index=False,float_format='%.10g')
 print('W20C',len(df),len(fit),'errore',df.erroreNAV.max(),'cassa minima',df.cassaMin.min())
if __name__=='__main__':
 assert __debug__
 C.raw={m:C.pre(m) for m in M}
 with np.load(base/'conto_TR/barre.npz') as x:vol=x['raw'][:,:,4].copy()
 headings=['gruppo area scenario metodo CAGR maxDD saldo Sharpe ordini stop costi limitati erroreNAV cassaMin anno24 anno25 anno26 vol','gruppo area data inizio taglio metodo vol peso','metodo scenario acquisti volumeAssente oltreVolume medAssente oltre1pct massimoPctSeduta']
 jobs=[(g,'B',None) for g in groups]+[('FULL','X123','TR')]
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
  rows=pool.map(core,jobs,chunksize=1)
 report(*[pd.DataFrame([x for r in rows for x in r[i]],columns=headings[i].split()) for i in range(3)])
