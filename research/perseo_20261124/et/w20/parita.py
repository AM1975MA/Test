"""Controllo dello spareggio. ID = posizione del titolo nel catalogo originale."""
from motore import *
from separa import layers,table
def agg(lib,alpha,cash,common,rev):
 ids,w=lib[:2];rows=np.arange(ids.shape[1]);v=np.zeros((len(rows),cash+2))
 np.add.at(v,(rows[None,:,None],ids),w*alpha.T[:,:,None]);v[:,cash:]=0
 total=v.sum(1);names=[];weights=[]
 for _ in range(2):
  mx=v.max(1);near=(v>=mx[:,None]-1.e-12)&(v>0)
  j=near.shape[1]-1-near[:,::-1].argmax(1) if rev else near.argmax(1)
  s=np.where(mx>0,v[rows,j],0);names.append(np.where(s>0,j,cash));weights.append(s);v[rows,j]=-1
 w=np.array(weights).T;w*= (total/np.where(total>0,w.sum(1),1.))[:,None]
 np.testing.assert_allclose(w.sum(1),total,atol=1.e-12)
 return (np.array(names).T,w,*common)
def one(job):
 g,tag,only=job;now=time.time();result=[];name='T123' if only else g
 pp={}
 for m in M:
  with np.load(W/'piani'/g/(m+'_'+(tag if not only or only==m else 'B')+'.npz')) as file:pp[m]={k:file[k] for k in file.files}
 def provide(m,typ):return pp[m][typ],pp[m][typ+'_mode']
 model.choices=provide;pred=model.train(('NO_CLUSTER',0))
 for m in M:
  if only and m!=only:continue
  old=np.load(priv/(name+'_'+m+'.npz'));z=model.market(m);d=z.days
  init,st,en=int(old['init']),int(old['start']),z.n-1
  mo=old['month']+st;cuts=old['cuts'];yr=(d[en]-d[st]).days/365.2425
  keep=U[f'{g}_{m}_{tag}'];allowed=np.r_[keep,True,True]
  lib=C.getlib(m,pp[m],pred);raw=assembly(m,z,pp[m]);alpha=vote(raw);common=C.ensemble(lib,z.cash)[2:]
  index=np.maximum(0,mo[:-1].searchsorted(np.arange(z.n),side='right')-1)
  train=old['train'][0];lower=np.flatnonzero(~d.to_period('M').duplicated())[35:69]
  data={}
  for rev in [False,True]:
   code='decrescente' if rev else 'crescente'
   plans={k:agg(lib,alpha[k],z.cash,common,rev) for k in ['C','F','D']}
   D=plans['D'];plans['D101']=layers(D,1,0,True)
   av=np.array([train]+[run(m,layers(D,a,b,True),init,cuts[-1])[0] for a,b in table])
   ab=[];risk=[]
   for i,c in enumerate(cuts):
    hh=av[:,:c-init+1];ab.append(fit(hh,table)[0])
    h=hh[[0,7],lower[i]-init:]
    sd=(h[:,1:]/h[:,:-1]-1).std(1,ddof=1)
    risk.append(min(1.,sd[0]/sd[1]))
   data[code+'_train']=av;data[code+'_ab']=np.array(ab);data[code+'_risk']=np.array(risk)
   a,b=np.array(ab)[index].T;plans['B']=layers(D,a,b,True);p0=plans['D101']
   plans['XD101']=(p0[0],p0[1]*np.array(risk)[index,None],*p0[2:])
   for lab,plan in plans.items():
    assert allowed[plan[0][st:en]].all()
    for k,x in zip(fields[:2],plan):data[code+lab+'_'+k]=x[st:en]
    for sc in stress:
     v,f,lim,er,cash=run(m,plan,st,en,sc,True)
     assert keep[f['id']].all()
     key=code+lab+'_'+sc;data[key]=v;data[key+'_ord']=f
     ref=old['R' if sc=='base' else 'R_'+sc]
     result.append([name,m,code,sc,lab,100*((v[-1]/10000)**(1/yr)-1),100*(v/np.maximum.accumulate(v)-1).min(),100*((v[-1]/10000)**(1/yr)-(ref[-1]/10000)**(1/yr)),len(f),er])
  old.close();np.savez_compressed(priv/('T_'+name+'_'+m+'.npz'),**data)
 print(name,round(time.time()-now,2),flush=True)
 return result
if __name__=='__main__':
 assert __debug__
 C.raw={m:C.pre(m) for m in M}
 jobs=[(g,'B',None) for g in groups]+[('FULL','X123','TR')]
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
  rows=pool.map(one,jobs,chunksize=1)
 t=pd.DataFrame([v for g in rows for v in g],columns='gruppo area ordine scenario metodo CAGR maxDD delta_R ordini erroreNAV'.split())
 t.to_csv(priv/'parita.csv',index=False,float_format='%.13g')
 outrows=[]
 for (m,o,s,k),q in t.groupby(['area','ordine','scenario','metodo']):
  v=q[~q.gruppo.isin(['FULL','T123'])];assert len(v)==30
  outrows.append([m,o,s,k,q[q.gruppo=='FULL'].CAGR.item(),v.CAGR.median(),v.maxDD.median(),v.delta_R.median(),sum(v.delta_R>1.e-8),q[q.gruppo=='T123'].CAGR.mean()])
 pd.DataFrame(outrows,columns='area ordine scenario metodo catalogo mediana DD_mediano delta_R batte_R T123'.split()).to_csv(out/'parita.csv',index=False,float_format='%.10g')
 print('Parità',len(t),'errore massimo',t.erroreNAV.max())
