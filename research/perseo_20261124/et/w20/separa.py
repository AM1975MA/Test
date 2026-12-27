"""W20B. Funzioni fisse, nessuna scelta del modello. Eseguire come motore.py."""
from motore import *
table=np.array(list(product([0.,.5,1.],repeat=2)));tags=['Q'+str(i)+str(j) for i in range(3) for j in range(3)]
def layers(plan,tilt,budget,brake,common=None):
 ids,w,mode,br,cap,shock=plan
 active=w>0;cnt=active.sum(1)
 total=w.sum(1);standard=cnt/2
 target=standard+budget*(total-standard)
 relative=w/np.where(total>0,total,1)[:,None]
 uniform=active/np.maximum(cnt,1)[:,None]
 share=uniform+np.asarray(tilt).reshape(-1,1)*(relative-uniform)
 new=share*target[:,None]
 # Preservare i bit degli obiettivi agli estremi, anche vicino agli arrotondamenti.
 if np.all(tilt==1) and np.all(budget==1):new=w.copy()
 assert np.array_equal(new>0,active)
 np.testing.assert_allclose(new.sum(1),target,atol=1.e-12)
 if common is not None:mode,_,cap,shock=common
 return (ids,new,mode,np.full(len(w),brake,bool),cap,shock)
def one(job):
 g,tag,only=job;now=time.time();result=[];fits=[];sums=[]
 pp={};name='T123' if only else g
 for m in M:
  with np.load(W/'piani'/g/(m+'_'+(tag if not only or only==m else 'B')+'.npz')) as file:pp[m]={k:file[k] for k in file.files}
 def provide(m,typ):return pp[m][typ],pp[m][typ+'_mode']
 model.choices=provide
 pred=model.train(('NO_CLUSTER',0))
 for m in M:
  if only and m!=only:continue
  old=np.load(priv/(name+'_'+m+'.npz'));z=model.market(m);d=z.days
  init,st,en=int(old['init']),int(old['start']),z.n-1
  mo=old['month']+st;cuts=old['cuts'];yr=(d[en]-d[st]).days/365.2425
  keep=U[f'{g}_{m}_{tag}'];allowed=np.r_[keep,True,True]
  lib=C.getlib(m,pp[m],pred);raw=assembly(m,z,pp[m])
  R=tuple(x[0] for x in lib);common=C.ensemble(lib,z.cash)[2:]
  def distinct(sl):
   a=np.sort(raw[:,sl],axis=-1);n=(a[:,:,None,:]==a[:,None,:,:]).all(-1).sum(-1)
   wd=1/n;wd/=wd.sum(1,keepdims=True)
   return finalvote([x[sl] for x in lib],wd,z.cash,common)
  D=distinct(slice(None));plans={'NOVE':distinct(slice(9)),'STORICO':distinct(slice(9,None))}
  for label,plan in [('R',R),('D',D)]:
   assert np.all(plan[3]==(label=='D'))
   for k,x in zip(fields,plan):np.testing.assert_array_equal(x[st:en],old[label+'_'+k])
   for t,e,b in product([0,1],repeat=3):
    plans[label+str(t)+str(e)+str(b)]=layers(plan,t,e,b)
   plans[label+'COM']=layers(plan,0,0,False,R[2:])
  for k,(a,b) in zip(tags,table):plans[k]=layers(D,a,b,True)
  data={};av=[];check=0
  for k in ['R110']+tags:
   v,o=run(m,plans[k],init,cuts[-1]);av.append(v)
   for c in cuts[[0,17]]:
    u,f=run(m,plans[k],init,c)
    np.testing.assert_array_equal(u,v[:len(u)]);np.testing.assert_array_equal(o[o['day']<c],f);check+=1
  av=np.array(av);data['train']=av
  params=[]
  for i,c in enumerate(cuts):
   ab,obj=fit(av[:,:c-init+1],table);assert c<mo[i]-5
   np.testing.assert_allclose(ab,np.average(table,axis=0,weights=np.exp(4*obj)),rtol=0,atol=1.e-12)
   params.append(ab)
   fits.append([name,m,str(d[mo[i]].date()),str(d[c].date()),*ab,*obj])
  data['coeff']=np.array(params)
  index=np.maximum(0,mo[:-1].searchsorted(np.arange(z.n),side='right')-1)
  a,b=data['coeff'][index].T
  plans['B']=layers(D,a,b,True)
  for lab,plan in plans.items():
   ids,w=plan[:2];assert allowed[ids[st:en]].all()
   for k,x in zip(fields,plan):data[lab+'_'+k]=x[st:en]
   # Differenze nei nomi effettivamente richiesti, prima dello stop del conto.
   u=np.sort(np.where(w[st:en]>0,ids[st:en],z.cash),axis=1)
   changes=np.any(u[1:]!=u[:-1],axis=1).sum()
   share=w[st:en].sum(1);two=(w[st:en]>0).all(1)
   sums.append([name,m,lab,changes,100*share.mean(),100*two.mean(),100*(w[st:en][two].max(1)/share[two]).mean()])
   for sc in stress:
    if sc!='base' and lab not in ['B','Q11','D111','R110','RCOM','DCOM','NOVE','STORICO']:continue
    v,f,lim,er,cash=run(m,plan,st,en,sc,True)
    assert keep[f['id']].all()
    if lab in ['R110','D111','Q22']:
     key=('R' if lab=='R110' else 'D')+('' if sc=='base' else '_'+sc)
     np.testing.assert_array_equal(v,old[key]);np.testing.assert_array_equal(f,old[key+'_ord'])
    if sc=='base' and lab in ['B','STORICO','NOVE','DCOM']:
     c=mo[17];u2,h=run(m,plan,st,c);check+=1
     np.testing.assert_array_equal(u2,v[:len(u2)]);np.testing.assert_array_equal(h,f[f['day']<c])
    key=lab if sc=='base' else lab+'_'+sc
    data[key]=v;data[key+'_ord']=f
    r=v[1:]/v[:-1]-1;vy=v[mo[[0,12,24,34]]-st];dd=100*(v/np.maximum.accumulate(v)-1).min()
    result.append([name,m,sc,lab,100*((v[-1]/10000)**(1/yr)-1),dd,v[-1],np.sqrt(252)*r.mean()/r.std(ddof=1),len(f),f['stop'].sum(),f['fee'].sum(),lim,er,cash,*list(100*(vy[1:]/vy[:-1]-1))])
  old.close();data['n_prefix']=check
  np.savez_compressed(priv/('B_'+name+'_'+m+'.npz'),**data)
 print(name,round(time.time()-now,2),flush=True)
 return result,fits,sums
if __name__=='__main__':
 assert __debug__
 C.raw={m:C.pre(m) for m in M}
 headings=['gruppo area scenario metodo CAGR maxDD saldo Sharpe ordini stop costi limitati erroreNAV cassaMin anno24 anno25 anno26','gruppo area mese taglio concentrazione budget '+' '.join(tags),'gruppo area metodo variazioni esposizione due peso_primo']
 jobs=[(g,'B',None) for g in groups]+[('FULL','X123','TR')]
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
  rows=pool.map(one,jobs,chunksize=1)
 for i,name in enumerate(['supplemento','parametri','stati']):
  df=pd.DataFrame([x for r in rows for x in r[i]],columns=headings[i].split())
  df.to_csv(priv/(name+'.csv'),index=False,float_format='%.13g')
 print('W20B OK',len(rows))
