"""W22. Decisioni da prefissi W21. Rami di un mese senza concatenazione."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'W21'))
from layers21 import *
import layers21 as L
dest=root/'W22'/'privato'
dest.mkdir(exist_ok=True)
# Estende il simulatore di W21 esclusivamente per copiare e ripristinare lo stato.
state='cash,pos.copy(),gates.copy(),cd,last.copy(),last_f,last_cash,acc,force'
copy_src=L.src.replace(L.a,L.b)
assert 'dist.shift' in copy_src
copy_src=copy_src.replace('nominale=None):','nominale=None,prior=None,save=None):')
copy_src=copy_src.replace('    nav=np.empty',f'''    if prior is not None:
        cash,pos,gates,cd,last,last_f,last_cash,acc,force=prior
        pos,gates,last=pos.copy(),gates.copy(),last.copy()
    nav=np.empty''').replace('        h=k-lag',f'''        if save is not None and k in save:save[k]=({state})
        h=k-lag''')
env=dict(conto.__dict__)
exec(copy_src,env)
branch=env['simula']
def execute(m,pl,start,end,prior=None,save=None):
 ids,w,mode,br,cap,shock,gate=pl
 return branch(m,ids,w,mode,Distance(m,br,gate),cap,start,end,slip=10,intere=1,shock=shock,prior=prior,save=save)[:2]

def pick(score):
 return int(score.argmax()) if score.max()>score[0]+.02 else 0
def decide(X,twelve):
 # Algoritmo con accesso al solo prefisso.
 a=np.log(X[:,twelve]/X[:,0])
 b=np.log(X[:,-1]/X[:,twelve])
 def penalty(z):return np.log((z/np.maximum.accumulate(z,1)).min(1))
 p=penalty(X)
 score=np.log(X[:,-1]/X[:,0])
 t=pick(score+p)
 g=pick(score)
 a12=pick(b+penalty(X[:,twelve:]))
 v=np.c_[a,b,p]
 return (t,g,a12),v-v[0]

def friction(f,bps=10):
 x=f[f['stop']>0]
 return f['fee'].sum()+(-x['qty']*x['price']).sum()*bps/(10000-bps)
def draw(v):return (v/np.maximum.accumulate(v)-1).min()*100
def events(m,left,right,base):
 op,lo,pc,obs,_,_,div=conto.griglia(m,m=='TR')
 out=[]
 def tags(f):return {(int(i['day']),int(i['id'])):i['price']/.999 for i in f if i['stop']}
 x,y=tags(left),tags(right)
 for kind,src,other in [('extra',x,y),('evitato',y,x)]:
  for i,j in sorted(set(src)-set(other)):
   k=i+5;ret=np.nan
   if k<len(op) and obs[k,j] and op[k,j]>0:
    plus=0 if div is None else div[i+1:k+1,j].sum()
    ret=100*((op[k,j]+plus)/src[i,j]-1)
   out.append([*base,kind,i,j,ret])
 return out
def local09(fac,a,b,c):
 # La sola inerzia di L09 ha memoria della graduatoria del giorno precedente.
 # Inizia dalla graduatoria D appena prima di a.
 col,vals,total=fac.v
 sub=np.zeros((b-a+1,7),int);sub[1:,1]=c
 return rank(col[a-1:b],vals[:,a-1:b],total[:,a-1:b],sub,fac.z.cash,1)

def batch(group):
 pp,pred=extract(group)
 allfit=[];rows=[];evt=[];trials=[]
 for m in M:
  p=pp[m];z=model.market(m);d=z.days;en=z.n-1
  mo=np.flatnonzero(~d.to_period('M').duplicated())
  init,st=mo[27],mo[48];test=mo[48:82];cuts=mo[47:81];ends=mo[49:83]
  assert mo[82]==en and np.array_equal(test+1,p['I'][-34:])
  assert min(test-cuts)>=18 and (p['timing'][:,0]-p['timing'][:,1]>=5).all() and (p['timing'][:,2]>=12).all()
  keep=U[f'{group}_{m}_B'];allowed=np.r_[keep,True,True]
  yr=(d[en]-d[st]).days/365.2425
  lib=C.getlib(m,p,pred);raw=A.assembly(m,z,p)
  assert allowed[raw[init:en]].all() and allowed[lib[0][:,init:en]].all()
  fac=Factory(m,z,raw,lib,init)
  old=np.load(priv/f'{group}_{m}.npz')
  zero=np.zeros((z.n,7),np.int8)
  D=fac.make(zero);R=tuple(x[0] for x in lib)
  plans={'D':D,'R':control(R),'R010':control(layers(R,0,1,False))}
  data=dict(dates=d[st:].values,month=mo[48:83]-st,start=st)
  fit=np.zeros((34,7,3),int)
  comps={};fixed={};counter=0
  for j,lab in enumerate(labels):
   train=[old['past_D']]
   for k in range(1,len(grid[j])):
    name=lab+'_'+str(k)
    tmp=zero.copy();tmp[:,j]=k
    fixed[j,k]=fac.make(tmp)
    train.append(old['past_'+name])
   X=np.array(train)
   for i,c in enumerate(cuts):
    left=mo[35+i]-init;end=c-init+1
    fit[i,j],comps[i,j]=decide(X[:,:end],left)
    assert mo[47+i]==c and mo[35+i]<c
    if i in (0,17,33):
     altered=X.copy();altered[:,end:]=1.e15
     assert np.array_equal(decide(altered[:,:end],left)[0],fit[i,j]);counter+=1
  np.testing.assert_array_equal(fit[:,:,0],old['chosen'])
  assert not np.any(fit[:,2,0])
  data['fit']=fit
  def timeline(ch):
   code=zero.copy();code[st:en]=np.repeat(ch,ends-test,axis=0)
   code[en]=ch[-1]
   assert np.array_equal(code[test],ch)
   return code
  settings={k:timeline(fit[:,:,h]) for h,k in enumerate(['T','G','A'])}
  settings['F']=timeline(np.repeat(fit[:1,:,0],34,axis=0))
  for j in (4,5):
   u=settings['T'].copy();u[:,j]=0;settings['M'+str(j+8)]=u
   v=zero.copy();v[:,j]=settings['T'][:,j];settings[labels[j]]=v
  settings['M1213']=settings['T'].copy();settings['M1213'][:,4:6]=0
  settings['L1213']=settings['L12']+settings['L13']
  for name,code in settings.items():
   pl=fac.make(code)
   plans[name]=pl
   if name in ['F','A','G','L1213','M1213']:
    for c in test[[1,17,33]]:
     altered=code.copy();altered[c:]=1
     for l,r in zip(pl,fac.make(altered)):assert np.array_equal(l[:c],r[:c])
     counter+=1
  std=fixed[4,2];plans['D101']=std
  rv=run(m,plans['R'],init,cuts[-1])[0];nv=old['past_L12_2'];scale=np.ones(z.n)
  for a,c,i,h in zip(mo[35:69],cuts,test,ends):
   def sd(v):
    u=v[a-init:c-init+1]
    return (u[1:]/u[:-1]-1).std(ddof=1)*np.sqrt(252)
   scale[i:h]=min(1.,sd(rv)/sd(nv))
  plans['XD101']=(std[0],std[1]*scale[:,None],*std[2:])
  opt12={}
  for k in range(4):
   tmp=settings['T'].copy();tmp[:,4]=k
   opt12[k]=fac.make(tmp)
   ix=settings['T'][:,4]==k
   assert np.array_equal(opt12[k][1][ix],plans['T'][1][ix])
  saved={};matches=0
  for name,pl in plans.items():
   assert allowed[pl[0][st:en]].all()
   if name in ['F','G','A','M1213','L1213']:
    for fld,x in zip(['ids','w','mode','stopcode','cap','shock','gate'],pl):
     data[name+'_'+fld]=x[st:en]
   for sc in stress:
    v,f,lim,er,cash=run(m,pl,st,en,sc,True)
    assert keep[f['id']].all() and er<1.e-7
    key=name if sc=='base' else name+'_'+sc
    k0='L12_2' if key=='D101' else key
    if k0 in old.files:
     assert np.array_equal(v,old[k0]) and np.array_equal(f,old[k0+'_ord']);matches+=1
    if name in ['D','T'] and sc=='base':
     saved[name]={k:None for k in test}
     v2,f2=execute(m,pl,st,en,save=saved[name])
     assert np.array_equal(v2,v) and np.array_equal(f2,f)
    if sc=='base' and name in ['F','G','A','M1213','L1213']:
     a=test[17];v2,f2=run(m,pl,st,a)
     assert np.array_equal(v2,v[:len(v2)]) and np.array_equal(f2,f[f['day']<a]);counter+=1
    data[key]=v;data[key+'_ord']=f
    r=v[1:]/v[:-1]-1;cost=friction(f,stress[sc][2])
    rows.append([group,m,sc,name,100*((v[-1]/10000)**(1/yr)-1),draw(v),v[-1],np.sqrt(252)*r.mean()/r.std(ddof=1),100*np.sqrt(252)*r.std(ddof=1),len(f),f['stop'].sum(),f['fee'].sum(),cost,lim,er,cash])
  data['parita']=matches;data['prefissi']=counter
  assert matches==28
  # Ogni diramazione inizia dallo stato precedente al primo ordine del mese.
  replay=0
  for parent in ['D','T']:
   orig=plans[parent];nav=data[parent];records=data[parent+'_ord']
   for i,(l,h) in enumerate(zip(test,ends)):
    before=saved[parent][l]
    base=nav[l-st:h-st+1];of=records[(records['day']>=l)&(records['day']<h)]
    a0,b0=execute(m,orig,l,h,prior=before)
    assert np.array_equal(a0,base) and np.array_equal(b0,of);replay+=1
    for j in (range(7) if parent=='D' else [4,5]):
     lab=labels[j];t,g,aa=fit[i,j];prior=fit[i-1,j,0] if i else -1
     meta=[group,m,str(d[l].date()),parent,lab]
     res={}
     for opt in (range(4) if j in [4,5] else sorted({0,t})):
      if opt==(0 if parent=='D' else t):
       v,f=base,of
      else:
       if parent=='D':
        plan=fixed[j,opt]
        if j==1:
         ids,w=local09(fac,l,h,opt)
         pt=list(plan);pt[0]=pt[0].copy();pt[1]=pt[1].copy()
         pt[0][l:h]=ids[1:];pt[1][l:h]=w[1:];plan=tuple(pt)
       else:
        pt=list(orig)
        if j==4:
         pt[1]=opt12[opt][1]
        else:
         pt[3]=pt[3].copy();pt[3][l:h]=opt
        plan=tuple(pt)
       v,f=execute(m,plan,l,h,prior=before)
      assert v[0]==base[0] and keep[f['id']].all()
      res[opt]=(v,f)
      trials.append([*meta,opt,t,1e4*(v[-1]/v[0]-1),draw(v),len(f),f['stop'].sum(),friction(f)*1e4/v[0]])
     v,f=res[t];v0,f0=res[0]
     delta=1e4*(v[-1]-v0[-1])/v[0];fees=1e4*(friction(f)-friction(f0))/v[0]
     avg=1e4*(v[-1]-np.mean([x[0][-1] for x in res.values()]))/v[0] if j in [4,5] else np.nan
     a,b,pn=comps[i,j][t]
     allfit.append([*meta,t,prior,g,aa,a,b,pn,a+b+pn,delta,fees,delta+fees,draw(v)-draw(v0),len(f)-len(f0),int(f['stop'].sum())-int(f0['stop'].sum()),int(not np.array_equal(f,f0)),avg])
     if j==5:evt.extend(events(m,f,f0,meta))
  data['replay']=replay
  np.savez_compressed(dest/f'{group}_{m}.npz',**data)
  old.close()
 print(group,flush=True)
 return rows,allfit,evt,trials
if __name__=='__main__':
 assert __debug__
 C.raw={m:C.pre(m) for m in M}
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
  result=pool.map(batch,groups,chunksize=1)
 for j,(fn,cols) in enumerate([('conti','gruppo area scenario metodo CAGR maxDD saldo Sharpe vol ordini stop commissioni attriti limitati erroreNAV cassaMin'),
 ('scelte','gruppo area mese stato layer scelta precedente G A remoto recente rischio vantaggio delta_pb costo_pb lordo_pb deltaDD ordini stop azione vs_media_pb'),
 ('stop','gruppo area mese stato layer tipo giorno id r5'),
 ('rami','gruppo area mese stato layer opzione scelta rendimento_pb maxDD ordini stop costo_pb')]):
  pd.DataFrame([row for x in result for row in x[j]],columns=cols.split()).to_csv(dest/(fn+'.csv'),index=False,float_format='%.15g')
