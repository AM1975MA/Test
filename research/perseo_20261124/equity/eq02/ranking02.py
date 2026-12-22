"""EQ02. Domain-balanced learning before selection. No ETF enters the stock book."""
import os,sys
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
sys.path.insert(0,'stock')
import ranking as r, ranking_m6 as m, ranking_u94 as u
from pathlib import Path
import numpy as np,pandas as pd
from collections import defaultdict
T=Path('tmp02');O=Path('eq02/out')
T.mkdir(exist_ok=True)
def source():
 a=dict(np.load('tmpstock/prezzi.npz'))
 f=dict(np.load('inputs/Perseo_F29/frozen/corrette/USA.npz'))
 d=pd.DatetimeIndex(a['dates'])
 i=pd.DatetimeIndex(f['dates']).get_indexer(d);assert min(i)>=0
 nm=pd.Index(f['names']);j=nm.get_loc('SPY');idx=np.flatnonzero(nm!='SPY')
 etf=[f[k][i][:,np.r_[idx,j] if k in ['open','close'] else idx] for k in ['open','high','low','close','volume']]
 base=np.load('tmp/prices_USA.npz')
 stock=[np.c_[a[k],base[k][:,j]] if k in ['O','C'] else a[k] for k in ['O','H','L','C','volume']]
 for k in [0,3]:np.testing.assert_array_equal(stock[k][:,-1],etf[k][:,-1])
 return d,[pd.Index(a['tickers']),nm[idx]],a['sector'],[stock,etf]
def calc_B():
 d,n,s,A=source()
 # Preserve the U46 fallback during 2022, as in EQ01.
 cal=np.flatnonzero(~d.to_period('M').duplicated())[:-1]+1
 ix=cal[d[cal].year>=2022]
 o,h,l,c,v=A[0];lc=np.log(c[:,:-1])
 with np.errstate(divide='ignore',invalid='ignore'):
  roster,anc,audit=r.orders(d,n[0],cal,o,h,l,c,v,lc)
  par=m.parents(d,n[0],o,c,set(cal))
  masks=r.stratify(s)
  sw,log=m.propose(d,n[0],o,cal,anc,par,masks)
  result=r.pack(d,ix,masks,roster,anc,sw,lc,o,c)
 result.update(ix=ix,cut=ix-1,start=d.searchsorted('2022-01-01'),mask=masks,tickers=n[0].to_numpy(dtype='U'))
 test=dict(np.load('tmpstock/rank.npz'))
 for k in 'DN':np.testing.assert_array_equal(test[k],result[k][:,-34:])
 for k in 'dn':np.testing.assert_array_equal(test[k][:,ix[-34]:],result[k][:,ix[-34]:])
 assert np.all(result['D'][0,:,:2]<1000)
 np.savez_compressed(T/'dev_B.npz',**result)
 print('B: parità esatta sui 34 mesi di EQ01, piani totali',len(ix),flush=True)
if __name__=='__main__' and sys.argv[1]=='B':calc_B()

def joint_rank(d,n,cal,A):
 frames=[u.frame(d,n[i],d[cal],*a) for i,a in enumerate(A)]
 stats=[{},{}];X=[];audit=[];R=[];anchors=[]
 for i,p in enumerate(frames):
  x=np.c_[np.ones(len(p)),p.groupby('date')[u.FEATURES].rank(pct=True).fillna(.5).values-.5]
  y=(p.ret-p.bm_ret).clip(-.2,.2).to_numpy()
  X.append(x)
  for day,idx in p.groupby('date').indices.items():
   j=idx[np.isfinite(y[idx])]
   if len(j)>=8:stats[i][p.end.iloc[j[0]]]=(x[j].T@x[j]/len(j),x[j].T@y[j]/len(j))
 for i,p in enumerate(frames):
  ro={};an={}
  for day,idx in p.groupby('date').indices.items():
   k=d.get_loc(day);ids=n[i].get_indexer(p.ticker.iloc[idx])
   cid=np.full(len(n[i]),-1);cid[ids]=p.cluster.iloc[idx]
   used=[[e for e in s if e<day] for s in stats]
   f=np.full(len(n[i]),np.nan)
   if min(map(len,used))>=24:
    pen=np.diag([0]+[.04]*8)
    means=[np.mean([s[e][0] for e in ee],axis=0) for s,ee in zip(stats,used)]
    rhs=[np.mean([s[e][1] for e in ee],axis=0) for s,ee in zip(stats,used)]
    common=np.linalg.solve(np.mean(means,0)+pen,np.mean(rhs,0))
    local=np.linalg.solve(means[i]+pen,rhs[i])
    b=(common+local)/2
    f[ids]=X[i][idx]@b
    audit.append(dict(dominio=['azioni','ETF'][i],piano=day,ultimo=max(map(max,used)),mesi_a=len(used[0]),mesi_e=len(used[1]),**dict(zip(['intercept']+list(u.FEATURES),b))))
   else:
    assert day.year<2024
    f[ids]=r.initial(np.log(A[i][3][:,:-1]),k)[ids]
   ix=ids[np.isfinite(f[ids])];order=ix[np.lexsort((n[i][ix],-f[ix]))]
   an[k],_=u.scegli_coppia(order,f,cid)
   ro[k]=(order,cid)
  R.append(ro);anchors.append(an)
 return R,anchors,pd.DataFrame(audit)

def heads(d,n,cal,A):
 import itertools
 hist=[defaultdict(list) for _ in range(2)]
 plans=set(cal)
 out=[{},{}];logs=[]
 months=d.to_period('M')
 last={months[j]:j for j in np.flatnonzero(~months.duplicated(keep='last'))}
 seq=[m.features(d,n[i],a[0],a[3]) for i,a in enumerate(A)]
 stream=[iter(q) for q in seq];rows=[next(q,None) for q in stream]
 for j in range(253,len(d)):
  if j in plans and all(u is not None and u[0]==j for u in rows):
   mature=sorted(s for s in set(hist[0])&set(hist[1]) if last[s]+21<j-1)
   if len(mature)>=6 and mature[-1]-5==mature[-6]:
    batches=[[h[s] for s in mature[-6:]] for h in hist]
    common=m.train(batches[0]+batches[1])
    logs.append(dict(piano=d[j],ultimo=d[last[mature[-1]]+21],giorni_az=sum(map(len,batches[0])),giorni_etf=sum(map(len,batches[1]))))
    for i,(_,ids,f,y) in enumerate(rows):
     coef=.5*(m.train(batches[i])+common)
     score=(f-f.mean(0))@coef;score[:,2]+=.1
     out[i][j]=(ids,np.column_stack([score,f[:,[4,1,3]]]),last[mature[-1]]+21)
  for i,q in enumerate(rows):
   if q is None or q[0]!=j:continue
   _,ids,f,y=q
   good=np.isfinite(y)
   if good.sum()>=10:hist[i][months[j]].append((f[good],y[good]))
   rows[i]=next(stream[i],None)
 return out,pd.DataFrame(logs)
def propose(dates,names,op,cal,anchors,parents,masks,etf):
    # Si memorizzano solo dati di addestramento aggregati per piano.
    train_rows=[]
    hist=[[] for _ in masks]
    swaps={}
    log=[]
    previous=set()
    for i,j in enumerate(cal):
        anchor=anchors.get(j,())
        prev=previous
        previous=set(anchor)
        end=cal[i+1] if i+1<len(cal) else None
        if not anchor or j not in parents:
            continue
        row=m.pairs(dates[j],j,end,names,op,anchor,parents[j])
        if row is None:
            continue
        X,y,A,B,possible=row
        mature=[(S,T) for expiry,S,T in train_rows if expiry<j-1]
        ids=[np.arange(9),np.array([9,10,8,5])]
        if len(mature)>=12:
            s,t=map(lambda z:np.mean(z,axis=0),zip(*mature))
            donor=[(S,T) for expiry,S,T in etf if expiry<j-1]
            assert len(donor)>0
            es,et=map(lambda z:np.mean(z,axis=0),zip(*donor))
            pred=[]
            for k,cols in enumerate(ids):
                def solve(G,V):return np.linalg.solve(G[np.ix_(cols,cols)]+np.eye(len(cols))*m.LAMBDA,V[cols,k])
                b=.5*(solve(s,t)+solve(.5*(s+es),.5*(t+et)))
                pred.append(X[:,cols]@b)
            pr,dd=pred
            cost=m.COST*np.array([len({a,b}-prev)-len(set(anchor)-prev) for a,b in zip(A,B)])
            value=pr-cost
            candidates=np.flatnonzero(possible&(dd<=1e-12)&(value>1e-12))
            order=candidates[np.argsort(-value[candidates],kind='stable')]
            for replica,mask in enumerate(masks):
                if not mask[list(anchor)].all():
                    continue
                q=order[mask[A[order]]&mask[B[order]]]
                if not len(q):
                    continue
                k=q[0]
                z=[(v,u) for expiry,v,u in hist[replica] if expiry<j-1]
                adj=prob=np.nan
                if len(z)>=12:
                    v,u=np.array(z).T
                    adj=value[k]+(u-v).mean()
                    prob=(1+(u>0).sum())/(2+len(u))
                    if adj>0 and prob>.5:
                        keep=next(iter(set(anchor)&{A[k],B[k]}))
                        added=next(iter({A[k],B[k]}-{keep}))
                        swaps[replica,j]=tuple(x if x==keep else added for x in anchor)
                log.append(dict(replica=replica,date=dates[j],known=dates[j-1],m6_n=len(mature),m6_etf=len(donor),
                                last_m45=dates[parents[j][2]],
                                last_m6=dates[max(e for e,*_ in train_rows if e<j-1)],
                                f7_n=len(z),pred=value[k],mean=adj,prob=prob,passed=(replica,j) in swaps))
                if end is not None and np.isfinite(y[k,0]):
                    hist[replica].append((end,value[k],y[k,0]-cost[k]))
        valid=np.isfinite(y).all(1)
        if end is not None and valid.any():
            x=X[valid]
            train_rows.append((end,(x.T@x)/len(x),(x.T@y[valid])/len(x)))
    return swaps,log

def calc_C(end=None):
 d,n,s,A=source()
 if end is not None:
  d=d[:end];A=[[v[:end].copy() for v in x] for x in A]
  for x in A:
   for v in x:v[-1]*=np.random.default_rng(42).uniform(.55,1.55,size=v.shape[1])
 cal=np.flatnonzero(~d.to_period('M').duplicated())+1;cal=cal[cal<len(d)]
 ix=cal[d[cal].year>=2022]
 with np.errstate(divide='ignore',invalid='ignore'):
  R,anc,audit=joint_rank(d,n,cal,A)
  print('U94 congiunto',len(audit),flush=True)
  par,headslog=heads(d,n,cal,A)
  print('M4/M5',len(headslog),flush=True)
  etf=[]
  for j,h in zip(cal,cal[1:]):
   if j not in par[1] or not anc[1].get(j):continue
   row=m.pairs(d[j],j,h,n[1],A[1][0],anc[1][j],par[1][j])
   if row is None:continue
   X,y,*_=row;ok=np.isfinite(y).all(1);x=X[ok]
   if ok.any():etf.append((h,x.T@x/len(x),x.T@y[ok]/len(x)))
  masks=r.stratify(s)
  sw,log=propose(d,n[0],A[0][0],cal,anc[0],par[0],masks,etf)
  o,h,l,c,v=A[0]
  result=r.pack(d,ix,masks,R[0],anc[0],sw,np.log(c[:,:-1]),o,c)
 result.update(ix=ix,cut=ix-1,start=d.searchsorted('2022-01-01'),mask=masks,tickers=n[0].to_numpy(dtype='U'))
 assert np.all(result['D'][0,:,:2]<1000)
 if end is None:
  np.savez_compressed(T/'dev_C.npz',**result)
  audit.to_csv(O/'u94_C.csv',index=False)
  headslog.to_csv(O/'teste_C.csv',index=False)
  pd.DataFrame(log).to_csv(O/'f7_C.csv',index=False)
  print('C',len(ix),len(etf),flush=True)
 else:r.compare(dict(np.load(T/'dev_C.npz')),result,len(d))
if __name__=='__main__' and sys.argv[1]=='C':calc_C()
if __name__=='__main__' and sys.argv[1]=='test':calc_C(1382)
