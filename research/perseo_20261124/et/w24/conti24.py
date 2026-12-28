"""W24. Doppio calcolo sui segnali originali e dopo il fit ET12 per gruppo."""
import sys,os,time
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'W21'))
from layers21 import *
dest=root/'W24/privato'
stress['costi']=(0,30,10,0.)
def assign(vals):
 for m in M:
  q=conto.carica(m);z=model.market(m)
  q['dist']=z.q['dist']=np.ascontiguousarray(vals[m])
  assert q['dist'] is z.q['dist']
def same(a,b):
 np.testing.assert_array_equal(a,b)
def scale(plan,s):
 return (plan[0],plan[1]*s[:,None],*plan[2:])
def invest(v,lib):
 ids,w=v[:2]
 support=[]
 for sl in [slice(9),slice(9,None)]:
  match=(lib[0][sl,:,:,None]==ids[None,:,None,:]) & (lib[1][sl,:,:,None]>0)
  support.append(match.any((0,2)).all(axis=1))
 ok=(w>0).all(1)&support[0]&support[1]
 b=w.copy();s=w[ok].sum(1)
 b[ok]*=(.5*(1+s)/s)[:,None]
 return (ids,b,*v[2:])
def apply_risk(a,b,mo,init,n,down):
 sc=np.ones(n)
 for l,c,i,h in zip(mo[35:69],mo[47:81],mo[48:82],mo[49:83]):
  def risk(nav):
   x=nav[l-init:c-init+1]
   r=x[1:]/x[:-1]-1
   if down:return np.sqrt(np.mean(np.minimum(r,0.)**2))
   return r.std(ddof=1)*np.sqrt(252)
  den=risk(b);sc[i:h]=min(1.,risk(a)/den) if den else 1.
 assert (sc<=1).all() and (sc>0).all()
 return sc
def simulate(group):
 now=time.monotonic();records=[];log=[];mov=[];liq=[]
 assign(orig)
 pp,pred0=extract(group)
 old={}
 for m in M:
  z=model.market(m)
  lib=C.getlib(m,pp[m],pred0)
  with np.load(A.W/'ris'/group/(m+'_B.npz')) as w:
   for fld,x in zip(fields,lib):same(x,w['target_'+fld])
  raw=A.assembly(m,z,pp[m]);mo=np.flatnonzero(~z.days.to_period('M').duplicated())
  init=mo[27];fac=Factory(m,z,raw,lib,init)
  code=np.zeros((z.n,7),np.int8)
  D=fac.make(code)
  code[:,4]=2
  std=fac.make(code)
  R=control(tuple(x[0] for x in lib))
  v=run(m,R,init,mo[80])[0];u=run(m,std,init,mo[80])[0]
  old[m]=(D,scale(std,apply_risk(v,u,mo,init,z.n,False)))
 with np.load(dest/f'dist_{group}.npz') as dist:assign(dist)
 pred=model.train(('NO_CLUSTER',0))
 np.save(dest/f's11_{group}.npy',pred)
 for k in range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3):
  part=pred[:,:12].copy();te=(part[:,9]>=k)&(part[:,9]<k+3)
  part[part[:,10]>=k,6:9]=np.nan
  part[part[:,9]>=k+3,:9]=np.nan
  np.testing.assert_allclose(pred[te,12:],model.from_pairs(part)[te,12:],atol=1.e-12,rtol=0)
 if group=='FULL':np.testing.assert_allclose(pred0,pred,atol=1.e-11,rtol=0)
 for m in M:
  z=model.market(m);d=z.days;en=z.n-1
  mo=np.flatnonzero(~d.to_period('M').duplicated());start=mo[48];init=mo[27]
  cuts=mo[47:81];test=mo[48:82];p=pp[m];yr=(d[en]-d[start]).days/365.2425
  assert en==mo[82] and np.array_equal(test+1,p['I'][-34:])
  assert min(test-cuts)>=18 and (p['timing'][:,0]-p['timing'][:,1]>=5).all() and (p['timing'][:,2]>=12).all()
  keep=U[f'{group}_{m}_B'];allowed=np.r_[keep,True,True]
  lib=C.getlib(m,p,pred);raw=A.assembly(m,z,p)
  assert allowed[raw[init:en]].all() and allowed[lib[0][:,init:en]].all()
  fac=Factory(m,z,raw,lib,init);zero=np.zeros((z.n,7),np.int8)
  D=fac.make(zero);R=tuple(x[0] for x in lib)
  plans={'R':control(R),'R010':control(layers(R,0,1,False)),'D_I':D}
  data=dict(dates=d.values,init=init,start=start,cuts=cuts,month=mo[48:83]-start,pred_changes=np.sum(abs(pred[pred[:,11]==M.index(m),13]-pred0[pred0[:,11]==M.index(m),13])>1.e-10))
  history={};pref=0;chosen=np.zeros((34,7),np.int8)
  def past(key,pl):
   nonlocal pref
   if key not in history:
    v,o=run(m,pl,init,cuts[-1]);history[key]=v;data['past_'+key]=v
    assert keep[o['id']].all() and (o['day']<cuts[-1]).all()
    for c in cuts[[0,17]]:
     h,f=run(m,pl,init,c);same(h,v[:len(h)]);same(f,o[o['day']<c]);pref+=1
   return history[key]
  for j,lab in enumerate(labels):
   train=[]
   for opt in range(len(grid[j])):
    cod=zero.copy();cod[:,j]=opt
    pl=fac.make(cod) if opt else D
    if j==4 and opt==2:std=pl
    train.append(past(lab+'_'+str(opt) if opt else 'D',pl))
   train=np.array(train)
   for i,c in enumerate(cuts):chosen[i,j]=tune(train[:,:c-init+1])[0]
  data['chosen']=chosen
  code=zero.copy();code[start:en]=np.repeat(chosen,np.diff(mo[48:83]),axis=0);code[en]=code[en-1]
  plans['T_I']=fac.make(code)
  restored=code.copy();restored[:,4:6]=0
  plans['M1213_I']=fac.make(restored)
  sx=apply_risk(past('R',plans['R']),history['L12_2'],mo,init,z.n,False)
  plans['XD101_I']=scale(std,sx)
  common=C.ensemble(lib,z.cash)[2:]
  def bloc(a):
   q=np.sort(a,axis=2)
   v=1./(q[:,:,None,:]==q[:,None,:,:]).all(-1).sum(-1)
   return v/v.sum(1,keepdims=True)
  g=bloc(raw[:,:9]);h=bloc(raw[:,9:])
  V=control(A.finalvote(lib,np.column_stack([.5*g,.5*h]),z.cash,common))
  N=control(A.finalvote([x[:9] for x in lib],g,z.cash,common))
  B=invest(V,lib);J=invest(D,lib)
  sq=apply_risk(history['D'],past('B',B),mo,init,z.n,True)
  Q=scale(B,sq)
  P=(Q[0],band(Q[0],Q[1],np.full(z.n,.05),start),*Q[2:])
  plans.update(V=V,B=B,Q=Q,P=P,N=N,J=J,D=old[m][0],XD101=old[m][1])
  data.update(scale_X=sx[test],scale_Q=sq[test])
  current=conto.carica(m)['dist']
  y=pred[:,11]==M.index(m)
  log.append([group,m,int((abs(pred[y,7]-pred0[y,7])>1e-10).sum()),int(data['pred_changes']),int(((pred[y,13]>0)!=(pred0[y,13]>0)).sum()),int((sq[test]<1-1.e-10).sum()),np.mean(sq[test]),int((abs(current[start:en,:-2][:,keep]-orig[m][start:en,:-2][:,keep])>1e-12).sum())])
  with np.load(priv/f'{group}_{m}.npz') as before:
   for name,pl in plans.items():
    conto.carica(m)['dist']=orig[m] if name in ['D','XD101'] else current
    assert allowed[pl[0][start:en]].all() and (pl[1]>=0).all() and pl[1].sum(1).max()<=1+1.e-10
    for fld,x in zip(['ids','w','mode','stopcode','cap','shock','gate'],pl):
     data[name+'_'+fld]=x[start:en]
    for sc in stress:
     v,f,lim,er,cash=run(m,pl,start,en,sc,True)
     assert keep[f['id']].all()
     suffix='' if sc=='base' else '_'+sc;key=name+suffix
     if sc!='costi' and (name in ['R','R010','D','XD101'] or (group=='FULL' and name in ['D_I','XD101_I','T_I'])):
      other=name.removesuffix('_I')+suffix
      same(v,before[other]);same(f,before[other+'_ord'])
     if sc=='base':
      c=test[17];v2,f2=run(m,pl,start,c);pref+=1
      same(v2,v[:len(v2)]);same(f2,f[f['day']<c])
     data[key]=v;data[key+'_ord']=f
     r=v[1:]/v[:-1]-1;dd=(v/np.maximum.accumulate(v)-1).min()
     vy=v[mo[[48,60,72,82]]-start]
     records.append([group,m,sc,name,100*((v[-1]/10000)**(1/yr)-1),100*dd,v[-1],np.sqrt(252)*r.mean()/r.std(ddof=1),100*np.sqrt(252)*r.std(ddof=1),len(f),f['stop'].sum(),f['fee'].sum(),lim,er,cash,abs(f['qty']*f['price']).sum(),*list(100*(vy[1:]/vy[:-1]-1))])
     if m=='TR':
      buys=f[f['qty']>0];i,j=buys['day'],buys['id'];sz=buys['qty'];vv=vol[i,j];med=conto.griglia(m,True)[5][i,j]
      liq.append([group,name,sc,len(sz),sum(~(vv>0)),sum((vv>0)&(sz>vv)),sum(~(med>0)),sum((med>0)&(sz>.01*med+1.e-9)),np.max(sz[vv>0]/vv[vv>0],initial=0)*100])
  conto.carica(m)['dist']=current
  for x,y in [('D_I','D'),('XD101_I','XD101'),('M1213_I','T_I'),('D_I','M1213_I'),('V','D_I'),('B','V'),('Q','B'),('P','Q'),('P','D_I'),('N','D_I'),('J','D_I')]:
   a,b=data[x+'_w'],data[y+'_w']
   def held(k):return np.sort(np.where(data[k+'_w']>0,data[k+'_ids'],z.cash),axis=1)
   mov.append([group,m,x,y,len(a),sum((held(x)!=held(y)).any(1)),sum((abs(a-b)>1.e-10).any(1)),sum(abs(a.sum(1)-b.sum(1))>1.e-10),100*np.mean(a.sum(1)-b.sum(1)),100*a.sum(1).mean()])
  data['n_pref']=pref
  np.savez_compressed(dest/f'{group}_{m}.npz',**data)
 print(group,round(time.monotonic()-now,2),flush=True)
 return records,log,mov,liq
if __name__=='__main__':
 assert __debug__
 C.raw={m:C.pre(m) for m in M};orig={m:conto.carica(m)['dist'] for m in M}
 with np.load(root/'conto_TR/barre.npz') as x:vol=x['raw'][:,:,4].copy()
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
  result=pool.map(simulate,groups,chunksize=1)
 for i,(name,cols) in enumerate([('conti','gruppo area scenario metodo CAGR maxDD saldo Sharpe vol ordini stop costi limitati erroreNAV cassaMin controvalore anno24 anno25 anno26'),('log','gruppo area gain_S11 previsioni_S11 segni_S11 mesi_ridotti scala_media distanze'),('azioni','gruppo area variante controllo sedute nomi pesi budget esposizione_delta esposizione'),('liquidita','gruppo metodo scenario acquisti vol_assente sopra_volume med_assente sopra_uno_percento massimo_pct')]):
  pd.DataFrame([row for r in result for row in r[i]],columns=cols.split()).to_csv(dest/(name+'.csv'),index=False,float_format='%.15g')
