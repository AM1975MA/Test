from build import *
P=np.array([.01,.1,1.,10.])
Mcols='m1 m5 m10 m20 mvol mb5 mb20'.split()
Rcols='r1 r5 r10 r20 rvol disp size rb5 rb20'.split()
def weights(t):
 _,i,k=np.unique(t,return_inverse=True,return_counts=True)
 return 1/k[i]/len(k)
def fit(X,y,w,Q):
 mu=w@X;sd=np.sqrt(w@((X-mu)**2)).clip(1e-8)
 Z=(X-mu)/sd;A=(Z.T*w)@Z;b=Z.T@(w*(y-w@y))
 B=np.stack([np.linalg.solve(A+p*np.eye(len(A)),b) for p in P],axis=1)
 return np.column_stack([w@y+((Q-mu)/sd)@B,np.full(len(Q),w@y)])
def calibrate(y,p,w,test):
 e=y-p;order=np.argsort(e)
 return np.clip(1-np.r_[0,np.cumsum(w[order])][np.searchsorted(e[order],-test,side='right')],0,1)
def run(area):
 markets=pd.read_csv(root/(area+'_market.csv.gz'));samples=pd.read_csv(root/(area+'_samples.csv.gz'))
 audit=[]; outputs=[];moutputs=[]
 for ix in ('all','ex'):
  m=markets[markets['index']==ix].reset_index(drop=True)
  d=samples[samples['index']==ix].merge(m[['t']+Mcols],on='t',validate='many_to_one')
  mt=m.t.to_numpy();t=d.t.to_numpy();mi=np.searchsorted(mt,t)
  assert np.array_equal(mt[mi],t)
  months=m.date.str[:7].to_numpy()
  X={'M':m[Mcols].to_numpy(),'R':d[Rcols].to_numpy(),'D':d[Mcols+Rcols].to_numpy()}
  X['C']=X['D']
  assert all(np.isfinite(v).all() for v in X.values())
  for h in H:
   y=d['Y'+str(h)].to_numpy();market=m['M'+str(h)].to_numpy()
   target=dict(M=market,R=y-market[mi],D=y,C=(y>0).astype(float))
   target['C'][~np.isfinite(y)]=np.nan
   scores={k:np.full((len(v),5),np.nan) for k,v in target.items()}
   for month in np.unique(months[months>='2022-01']):
    u=months==month;cut=mt[u].min();v=u[mi];chosen={};base={}
    for k,out in target.items():
     tt,test=(mt,u) if k=='M' else (t,v)
     ok=np.isfinite(out)
     if k=='C':ok=ok&(y!=0)
     tr=ok&(tt+h<cut)
     assert tr.sum()>=30
     s=scores[k];s[test]=fit(X[k][tr],out[tr],weights(tt[tr]),X[k][test])
     if k=='C':s[test]=s[test].clip(0,1)
     val=tr&np.isfinite(s[:,0]);j=None
     if month>='2024-01':
      assert val.any() and (tt[val]+h).max()<cut
      losses=weights(tt[val])@((s[val,:4]-out[val,None])**2)
      j=np.argmin(losses);chosen[k]=s[:,j];base[k]=s[:,-1]
     audit.append([area,ix,month,h,k,cut,tr.sum(),(tt[tr]+h).max(),val.sum(),(tt[val]+h).max() if val.any() else None,P[j] if j is not None else None])
    if month<'2024-01':continue
    M,R,D,C=[chosen[k] for k in 'MRDC'];M0,R0=base['M'],base['R']
    z=d.loc[v,['date','t','cluster','n','nf','r20']].copy();zm=m.loc[u,['date','t']].copy()
    for obj in [z,zm]:obj['h']=h;obj['area']=area;obj['index']=ix
    z['Y']=y[v];z['R']=target['R'][v];z['M']=market[mi[v]];zm['M']=market[u]
    z['pC']=C[v]
    for k,p in dict(M=M,M0=M0,R=R,R0=R0,D=D,S=M[mi]+R,onlyM=M[mi]+R0,onlyR=M0[mi]+R,mean=M0[mi]+R0).items():
     tt,test,yy,obj=(mt,u,market,zm) if k in ['M','M0'] else (t,v,target['R'] if k in ['R','R0'] else y,z)
     val=(tt+h<cut)&np.isfinite(yy)&np.isfinite(p)&(yy!=0)
     assert np.isfinite(p[test]).all() and (tt[val]+h).max()<cut
     obj['f'+k]=p[test];obj['p'+k]=calibrate(yy[val],p[val],weights(tt[val]),p[test])
    z['fM']=M[mi[v]];z['fM0']=M0[mi[v]]
    outputs.append(z);moutputs.append(zm)
 write(pd.concat(outputs),area+'_locked');write(pd.concat(moutputs),area+'_market_locked')
 pd.DataFrame(audit,columns='area index month h target first_test train_n last_train_end val_n last_val_end penalty'.split()).to_csv(root/(area+'_audit.csv'),index=False)
 print(area,'locked')
if __name__=='__main__':run(sys.argv[1])
