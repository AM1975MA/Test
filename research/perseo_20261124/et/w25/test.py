"""W25 · catena annidata e controfattuali prestabiliti. D equivale a D_I."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'W24'))
import conti24 as w
from conti24 import *
import esecuzione as ex
dest=root/'W25/privato'
def local9(lib,raw,z):
 ids,wt,mode,br,cap,shock=[x[:9] for x in lib]
 common=((mode.sum(0)>=5).astype('u1'),br.sum(0)>=5,np.median(cap,0),shock.sum(0)>=5)
 a=np.sort(raw[:,:9],axis=2);wd=1./(a[:,:,None,:]==a[:,None,:,:]).all(-1).sum(-1);wd/=wd.sum(1,keepdims=True)
 return control(A.finalvote([ids,wt],wd,z.cash,common))
def job(g):
 pp={}
 with np.load(dest/f'dist_{g}.npz') as dist:
  w.assign(dist)
  with np.load(w.dest/f'dist_{g}.npz') as old:
   for m in M:same(dist[m],old[m])
 for m in M:
  with np.load(dest/f'plan_{g}_{m}.npz') as a:pp[m]={k:a[k] for k in a}
 model.choices=lambda m,typ:(pp[m][typ],pp[m][typ+'_mode'])
 pred=model.train(('NO_CLUSTER',0))
 np.testing.assert_allclose(pred,np.load(w.dest/f's11_{g}.npy'),atol=1.e-12,rtol=0.)
 for k in range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3):
  part=pred[:,:12].copy();te=(part[:,9]>=k)&(part[:,9]<k+3)
  part[part[:,10]>=k,6:9]=np.nan
  part[part[:,9]>=k+3,:9]=np.nan
  np.testing.assert_allclose(pred[te,12:],model.from_pairs(part)[te,12:],atol=1.e-12,rtol=0.)
 rows=[];cutslog=[]
 for m in M:
  z=model.market(m);d=z.days;en=z.n-1;keep=U[f'{g}_{m}_B'];p=pp[m]
  mo=np.flatnonzero(~d.to_period('M').duplicated());start=mo[48];init=mo[27];cuts=mo[47:81];test=mo[48:82]
  assert en==mo[82] and np.array_equal(test+1,p['I'][-34:])
  assert min(test-cuts)>=18 and (p['timing'][:,0]-p['timing'][:,1]>=5).all() and (p['timing'][:,2]>=12).all()
  lib=C.getlib(m,p,pred);raw=A.assembly(m,z,p)
  allowed=np.r_[keep,True,True]
  assert allowed[raw[init:en]].all() and allowed[lib[0][:,init:en]].all()
  fac=Factory(m,z,raw,lib,init);zero=np.zeros((z.n,7),np.int8)
  D=fac.make(zero);R=control(tuple(x[0] for x in lib));zero[:,4]=2
  std=fac.make(zero)
  N=local9(lib,raw,z)
  def past(plan):
   v,o=run(m,plan,init,cuts[-1])
   assert keep[o['id']].all() and (o['day']<cuts[-1]).all()
   for c in cuts[[0,17,23,24]]:
    u,f=run(m,plan,init,c)
    same(u,v[:len(u)]);same(f,o[o['day']<c])
   return v
  hR=past(R);hS=past(std)
  sx=apply_risk(hR,hS,mo,init,z.n,False)
  for t,c,k,j in zip(test,cuts,mo[35:69],range(34)):
   def risk(h):
    x=h[:c-init+1][k-init:]
    return np.std(x[1:]/x[:-1]-1,ddof=1)
   den=risk(hS)
   assert abs(sx[t]-(min(1,risk(hR)/den) if den else 1))<1e-12
   cutslog.append((g,m,str(d[t].date()),str(d[c].date()),t-c,int(p['timing'][j-34,0]-p['timing'][j-34,1]),sx[t]))
  X=scale(std,sx)
  XB=(X[0],band(X[0],X[1],np.full(len(d),.05),start),*X[2:])
  same((XB[1]>0)[start:en],(D[1]>0)[start:en])
  def fixed(h,ctrl=R):return (h[0],.5*(h[1]>0),*ctrl[2:])
  # Sostituzione progressiva per isolare i passaggi nel medesimo conto
  plans=dict(R=R,RP=fixed(R),DP=fixed(D),DG=fixed(D,D),S=std,D=D,X=X,XB=XB,N=N,NP=fixed(N))
  plans['DF']=(D[0],D[1],D[2],R[3],*D[4:])
  data=dict(dates=d.values,mo=mo[48:83]-start,start=start,scala=sx[test],pastR=hR,pastS=hS)
  with np.load(w.dest/f'ex_{g}_{m}.npz') as ref,np.load(w.dest/f'{g}_{m}.npz') as ref0:
   same(sx[test],ref0['scale_X'])
   same(XB[1][start:en],ref['XB_w'])
   for key,plan in plans.items():
    ids,wgt,mode,br,cap,shock,gate=plan
    assert not gate.any() and allowed[ids[start:en]].all() and wgt.max()<=1+1e-10
    for fld,x in zip(['ids','w','mode','br','cap','shock','gate'],plan):data[key+'_'+fld]=x[start:en]
    if key in ['D','R','X']:
     tag={'R':'R','D':'D_I','X':'XD101_I'}[key]
     same(data[key+'_ids'],ref0[tag+'_ids']);same(data[key+'_w'],ref0[tag+'_w'])
    for sc in (['base','ritardo','prima','volume','severo','costi'] if key in ['D','XB','R'] else ['base','ritardo']):
     tag=key+'_'+sc;lag,bp,slip,volume=stress[sc]
     ds=Distance(m,br,gate)
     if sc in ('prima','volume'):
      ex.env['available']=valid[m]
      v,f,lim,sh,miss=ex.pre(m,ids,wgt,mode,ds,cap,start,en,lag=lag,bp=bp,slip=slip,volume=volume,intere=1,shock=shock)
      er,cash=C.check(m,start,en,v,f,ds,1,lag,bp,slip,volume,m=='TR')
     else:
      v,f,lim,er,cash=run(m,plan,start,en,sc,True)
      c=test[24];u,f2=run(m,plan,start,c,sc)
      same(u,v[:len(u)]);same(f2,f[f['day']<c])
     assert keep[f['id']].all()
     if key in ['D','XB','R','X']:
      k={'D':'D_I','X':'XD101_I'}.get(key,key)+('' if sc=='base' else '_'+sc)
      same(v,ref[k]);same(f,ref[k+'_ord'])
     data[tag]=v;data[tag+'_ord']=f
     rows.append([g,m,sc,key,len(f),er,cash,lim])
  np.savez_compressed(dest/f'conti_{g}_{m}.npz',**data)
 print(g,flush=True)
 return rows,cutslog
if __name__=='__main__':
 assert __debug__
 C.raw={m:C.pre(m) for m in M}
 valid={}
 for m in M:
  pc=conto.griglia(m,m=='TR')[2]
  if m=='TR':
   with np.load(root/'conto_TR/barre.npz') as r:
    op,lo,hi,close,volume,div,sp,obs=np.moveaxis(r['raw'],2,0)
    ok=(obs==1)&(volume>0)&(lo>0)&(hi>=lo)&(close>0)&(op>0)&(op<=hi+1e-6)&(op>=lo-1e-6)
    prev=pd.DataFrame(np.where(ok,close,np.nan)).ffill().shift().values
  else:
   with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as r:
    t=pd.DatetimeIndex(r['dates']).get_indexer(pd.DatetimeIndex(conto.carica(m)['dates']))
    prev=pd.DataFrame(r['close']).ffill().shift().values[t];pc=pc[:,:-2]
  valid[m]=np.isfinite(prev)&(prev>0)
  np.testing.assert_allclose(pc[valid[m]],prev[valid[m]],atol=1e-7)
 with mp.get_context('fork').Pool(5) as pool:out=pool.map(job,groups,chunksize=1)
 for i,(name,cols) in enumerate([('audit','g area scenario modello ordini errore cassa limitati'),('tagli','g area mese taglio distanza margine_ridge scala')]):
  df=pd.DataFrame(sum([s[i] for s in out],[]),columns=cols.split())
  df.to_csv(dest/(name+'.csv'),index=False)
  print(name,len(df),df.describe(),flush=True)
