"""W26. Replica condizionata degli ingressi, perturbazione dei voti e conti continui."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()/'W24'))
from conti24 import *
P=A.P
dest=root/'W26/privato'
ref=root/'W25/privato'
assert __debug__ and C.keys[-4:]==['H_UNICA','H_E0013','H_E0414','H_S11']
def plan(g,m,ko):
 b=P.H[m];keep=U[f'{g}_{m}_B'].copy()
 if ko and m=='TR':keep &= ~drop
 p=P.ridge(b,keep)
 for k,(v,w) in P.histplan(b,keep).items():p[k]=v;p[k+'_mode']=w
 if not ko or m!='TR':
  with np.load(ref/f'plan_{g}_{m}.npz') as prev:
   for k,x in p.items():same(x,prev[k])
 assert np.min(p['timing'][:,0]-p['timing'][:,1])>=5
 return p,keep
def job(args):
 g,scen=args;ko=scen=='KO';out=dest/scen;old=ref/'KO' if ko else ref
 with np.load(out/f'dist_{g}.npz') as dist,np.load(old/f'dist_{g}.npz') as control_dist:
  assign(dist)
  for m in M:same(dist[m],control_dist[m])
 pp={};mem={}
 for m in M:pp[m],mem[m]=plan(g,m,ko)
 model.choices=lambda m,typ:(pp[m][typ],pp[m][typ+'_mode'])
 pred=model.train(('NO_CLUSTER',0))
 for k in range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3):
  part=pred[:,:12].copy();te=(part[:,9]>=k)&(part[:,9]<k+3)
  part[part[:,10]>=k,6:9]=np.nan;part[part[:,9]>=k+3,:9]=np.nan
  np.testing.assert_allclose(pred[te,12:],model.from_pairs(part)[te,12:],atol=1.e-12,rtol=0.)
 audit=[]
 for m in M:
  z=model.market(m);d=z.days;en=z.n-1;p=pp[m];b=P.H[m];keep=mem[m]
  mo=np.flatnonzero(~d.to_period('M').duplicated());start=mo[48];init=mo[27];h=mo[24:82]+1
  assert en==mo[82] and np.array_equal(h,p['I'][-58:]) and (mo[48:82]-mo[47:81]).min()>=18
  lib=C.getlib(m,p,pred);raw=A.assembly(m,z,p)
  allowed=np.r_[keep,True,True]
  assert allowed[raw[init:en]].all() and allowed[lib[0][:,init:en]].all()
  common=C.ensemble(lib,z.cash)[2:]
  def vote(idx):
   short=[x[idx] for x in lib];pairs=np.sort(np.ascontiguousarray(raw[:,idx]),axis=2)
   weights=1./(pairs[:,:,None,:]==pairs[:,None,:,:]).all(-1).sum(-1)
   weights/=weights.sum(1,keepdims=True)
   if len(idx)==13:same(weights,A.vote(raw)['D'])
   return control(A.finalvote(short,weights,z.cash,common))
  D=Factory(m,z,raw,lib,init).make(np.zeros((z.n,7),np.int8))
  check=vote(np.arange(13))
  same(D[0][start:en],check[0][start:en])
  np.testing.assert_allclose(D[1][start:en],check[1][start:en],atol=1.e-14,rtol=0.)
  N=vote(np.arange(9));R=control(tuple(x[0] for x in lib))
  data=dict(dates=d.values,mo=mo,h=h,raw=raw[h],ids=lib[0][:,h],w=lib[1][:,h],alpha=A.vote(raw)['D'][h],keep=keep,
            event=z.ix,plan=p['D'][0],plain=p['NO_CLUSTER'][0],timing=p['timing'],betas=p['betas'])
  assert (raw[h,9]==raw[h,10]).all() and (raw[h,9]==raw[h,11]).all()
  for name,pl in [('D',D),('N',N),('R',R)]:
   data[name+'_ids']=pl[0];data[name+'_w']=pl[1]
  if not ko:
   for j,name in enumerate(C.keys[9:],9):
    u=vote(np.delete(np.arange(13),j))
    data['no_'+name]=u[0][h];data['peso_no_'+name]=u[1][h]
  with np.load(old/f'conti_{g}_{m}.npz') as a:
   for name in (['D','R'] if ko else ['D','R','N']):
    same(data[name+'_ids'][start:en],a[name+'_ids'])
    same(data[name+'_w'][start:en],a[name+'_w'])
   def fix(u):return u[0],.5*(u[1]>0),*R[2:]
   plans={'R':R,'D':D,'DP':fix(D),'NP':fix(N),'RP':fix(R)}
   for key,pl in plans.items():
    for sc in (['base','ritardo','costi'] if ko else ['base']):
     tag=key+'_'+sc
     v,f,lim,er,cash=run(m,pl,start,en,sc,True)
     assert keep[f['id']].all() and er<1e-6 and cash>=-1.e-6
     if tag in a:same(v,a[tag]);same(f,a[tag+'_ord'])
     c=mo[72];u,o=run(m,pl,start,c,sc);same(u,v[:len(u)]);same(o,f[f['day']<c])
     data[tag]=v;data[tag+'_ord']=f
     audit.append([scen,g,m,key,sc,len(f),er,cash,int(tag in a)])
  np.savez_compressed(out/f'{g}_{m}.npz',**data)
 print(scen,g,flush=True)
 return audit
if __name__=='__main__':
 cat=pd.read_csv(ref/'universo.csv',keep_default_na=False).query("market=='TR'")
 drop=cat.indice.str.contains('^(?:msci|ftse) korea |gold miners|commodity producers gold').values
 assert drop.sum()==11
 C.raw={m:C.pre(m) for m in M}
 P.fc=P.sel.load_fc();P.H={m:P.hist(m) for m in M}
 with mp.get_context('fork').Pool(4) as pool:
  rs=list(pool.imap(job,[(g,t) for t in ('base','KO') for g in groups],chunksize=1))
 f=pd.DataFrame(sum(rs,[]),columns='universo g area modello scenario ordini errore cassa replica'.split())
 assert len(f)==1860
 f.to_csv(dest/'audit.csv',index=False)
 print(f.groupby('universo').agg({'ordini':'sum','errore':'max','cassa':'min','replica':'sum'}))
