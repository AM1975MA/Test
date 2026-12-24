from model import *
from scipy.stats import rankdata
from functools import lru_cache
check('p18/locked');check('p6/test')
@lru_cache(None)
def draws(L):
 rng=np.random.default_rng(18000+L);n=22
 i=(rng.integers(0,n,(10000,(n+L-1)//L,1))+np.arange(L)).reshape(10000,-1)[:,:n]%n
 return np.stack([(i==j).sum(1) for j in range(n)],1).astype(float)
def band(t,x,label,k,contrasts=15):
 val=pd.Series(x).groupby(np.asarray(t)).mean().reindex(range(12,34))
 arr=val.to_numpy();u=np.isfinite(arr);ans=dict(m=m,scope=scope,k=k,metric=label,n=u.sum(),value=val.mean(),omit25=val.iloc[12:].mean(),omit26=val.iloc[:12].mean(),positive=sum(arr>0),K=contrasts)
 for L in [3,6]:
  d=draws(L);z=d@u;valid=z>0;r=(d@np.nan_to_num(arr))[valid]/z[valid];p=.025/contrasts
  lo,hi=np.quantile(r,[p,1-p]) if len(r) else [np.nan]*2
  ans.update({'lo'+str(L):lo,'hi'+str(L):hi,'nan'+str(L):sum(~valid)})
 intervals.append(ans)
def avg(t,x):
 return np.mean(pd.Series(np.asarray(x)).groupby(np.asarray(t)).mean()) if len(t) else np.nan
def ba(y,c,w):
 if len(set(y))<2:return np.nan
 return np.mean([np.average(c[y==v]==v,weights=w[y==v]) for v in [True,False]])
def score_signal(c,sel):
 sum=np.sum
 both=(b>=0)&sel&sel[b]&ext&ext[b]&(t>=12);rev=both&(y*y[b]<0);st=both&~rev;right=c*y>0
 chg=c!=c[b];ex=rev&right&right[b];orig=rev&good&good[b]
 u=sel&ext&(t>=12);gid=t[u]*(fam.max()+1)+fam[u];w=1/np.bincount(gid)[gid];w=w/np.bincount(t[u],w)[t[u]]
 return dict(stable=sum(st),turns=sum(rev),false=sum(st&chg),damage=sum(st&chg&~right),fixed=sum(st&chg&right),exact=sum(ex),lost=sum(orig&~ex),added=sum(ex&~orig),lost_first=sum(orig&~right[b]),lost_second=sum(orig&~right),BA=ba(y[u]>0,c[u]>0,w))
def performance(sel,group,k):
 u=sel[rows]&sel[b[rows]]
 for target,valid,labels in [('turn',ext[rows],sg*y[rows]>0),('rest',ok,sg*(close/op[:,k]-1)>0)]:
  h=G[k,target];mask=u&valid;Y=labels[mask];T=tt[mask];w=weights(T)
  p=h.pred.to_numpy()[mask];f=h.freq.to_numpy()[mask];v=h.simple.to_numpy()[mask]
  err=(p-Y)**2;ref=(f-Y)**2;mom=(v-Y)**2
  within=[]
  for j in np.unique(T):
   z=T==j;yy=Y[z];n=yy.sum();l=len(yy)-n
   if n*l:within.append((rankdata(p[z])[yy].sum()-n*(n+1)/2)/(n*l))
  prob.append(dict(m=m,scope=scope,target=target,k=k,eligible=sum(u),available=sum(h.available&u),n=sum(mask),dates=len(set(T)),true=sum(Y),negative=sum(~Y),prob=w@p,actual=w@Y,brier=w@err,freq=w@ref,simple=w@mom,BA=ba(Y,p>=.5,w),correct=sum((p>=.5)==Y),false_pass=sum((p>=.5)&~Y),lost=sum((p<.5)&Y),auc=np.mean(within) if within else np.nan,mixed=len(within)))
  band(T,ref-err,target,k);band(T,mom-err,target+'_over_mom',k,10)
  for yr in [2025,2026]:
   hyear=(T<24) if yr==2025 else (T>=24)
   annual.append(dict(m=m,scope=scope,target=target,k=k,year=yr,n=sum(hyear),brier=avg(T[hyear],err[hyear]),freq=avg(T[hyear],ref[hyear])))
def costs(delay,execute,fee=15,lag=0):
 # Indicator event with start capital 10,000. Prior holding for sell signals. No terminal liquidation.
 a=op[np.arange(len(sg)),np.broadcast_to(delay,len(sg))+lag];p0=op[:,0];factor=fee/10000
 switch=np.where(sg>0,(1-.0001)/(1+factor)*close/a,a/p0*(1-factor)-.0001)
 stay=np.where(sg>0,1,close/p0)
 return np.where(execute,switch,stay)
def economic(u,k,policy,delay,action):
 mask=u&ok;L=np.where(sg>0,'buy','sell');T=tt[mask]
 for stress,fee,lag in [('base',15,0),('gross',0,0),('30',30,0),('lag',15,1),('joint',30,1)]:
  now=costs(0,True,fee,lag);later=costs(delay,True,fee,lag);final=costs(delay,action,fee,lag)
  if stress=='gross':
   now=now+np.where(sg>0,close/op[:,0],1)*.0001
   later=later+np.where(sg>0,close/op[np.arange(len(sg)),np.broadcast_to(delay,len(sg))],1)*.0001
   final=np.where(action,later,final)
  wait=(now-later)*10000;benefit=(final-later)*10000;adv=(final-now)*10000
  assert np.allclose((benefit-wait)[mask],adv[mask],atol=1e-8)
  if stress=='base' and policy=='filter':band(T,adv[mask],'net',k)
  if stress=='base' and policy=='progressive':band(T,adv[mask],'progressive',k,1)
  mm=pd.Series(adv[mask]).groupby(T).mean()
  money.append(dict(m=m,scope=scope,policy=policy,k=k,stress=stress,n=sum(mask),dates=len(mm),orders=sum(mask&action),wait=avg(T,wait[mask]),benefit=avg(T,benefit[mask]),net=mm.mean(),raw=adv[mask].mean(),median=mm.median(),worst=mm.min(),best=mm.max(),without3=mm.sort_values().iloc[:-3].mean(),year25=mm[mm.index<24].mean(),year26=mm[mm.index>=24].mean(),win=sum(mm>0)))
  if stress!='base':continue
  for cat,h in [('true',ext[rows]&good[rows]),('false',ext[rows]&~good[rows]),('small',~ext[rows]),('buy',sg>0),('sell',sg<0)]:
   l=mask&h
   parts.append(dict(m=m,scope=scope,policy=policy,k=k,kind=cat,n=l.sum(),wait=avg(tt[l],wait[l]),meanWait=wait[l].mean() if l.any() else np.nan,net=avg(tt[l],adv[l])))
  for j in sorted(set(T)):
   l=mask&(tt==j)
   months.append(dict(m=m,scope=scope,policy=policy,k=k,date=r['dates'][j],n=l.sum(),wait=wait[l].mean(),benefit=benefit[l].mean(),net=adv[l].mean()))
  if policy=='filter':
   for basket,aa in enumerate(A[:-1]):
    if scope!='A2':break
    z=ok&aa[rows]&aa[b[rows]]
    v=score_signal(np.where(change,-S,S),aa);o=score_signal(S,aa)
    flag=v['damage']<o['damage'] and v['false']<o['false'] and v['lost']==0 and v['BA']>o['BA']-.02
    baskets.append(dict(m=m,k=k,basket=100*(basket//30)+71+basket%30,n=sum(z),net=avg(tt[z],adv[z]),wait=avg(tt[z],wait[z]),strict=flag,lost=v['lost'],dH=v['damage']-o['damage'],dF=v['false']-o['false'],dBA=v['BA']-o['BA']))
def evalrule(k,policy,delay,action):
 global change
 change=np.zeros(len(y),bool);change[rows]=~action
 c=np.where(change,-S,S);v=score_signal(c,sel)
 lost=(t>=12)&sel&sel[b]&(b>=0)&ext&ext[b]&(y*y[b]<0)&good&good[b]&((c*y<0)|(c[b]*y[b]<0))
 assert sum(lost)==v['lost'];u=sel[rows]&sel[b[rows]]
 for i in np.flatnonzero(lost):
  lostlog.append(dict(m=m,scope=scope,policy=policy,k=k,id=ix[i],code=r['names'][ix[i]],date=r['dates'][t[i]],first=r['dates'][t[b[i]]],side=S[i],first_changed=change[b[i]],second_changed=change[i]))
 stats.append(dict(m=m,scope=scope,k=k,policy=policy,eligible=sum(u),veto=sum(u&~action),saved=sum(u&~action&ext[rows]&~good[rows]),missed=sum(u&~action&ext[rows]&good[rows]),**v))
 if policy!='S':economic(u,k,policy,delay,action)
def matched(u,k):
 mask=u&ok;side=sg[mask];dd=tt[mask];g=G[k,'turn']
 f=pd.DataFrame(dict(j=dd,dir=side,confirmed=g.confirm.values[mask],gain=side*(close[mask]/op[mask,k]-1)*100,vol=vol[mask],family=fam[rows[mask]],start=side*(op[mask,k]/op[mask,0]-1)*100))
 f['hit']=f.gain>0;f['entire']=side*y[rows[mask]]>0
 for h in ['gain','hit','entire','start']:
  v=f.groupby(['j','dir','confirmed'])[h].mean().unstack().reindex(columns=[False,True]);a=(v[True]-v[False]).dropna().groupby(level=0).mean()
  band(a.index,a.values,'confirmed_'+h,k,4)
  matchedrows.append(dict(m=m,scope=scope,k=k,metric=h,n=len(a),delta=a.mean(),positive=sum(a>0),confirm=f.loc[f.confirmed,h].mean(),refuse=f.loc[~f.confirmed,h].mean()))
 # Direction and date exact. Nearest volatility among other families, max 25% ratio; average by date.
 gaps=[]
 for (j,sign),d0 in f.groupby(['j','dir']):
  xa=d0[d0.confirmed];xb=d0[~d0.confirmed]
  if not len(xa) or not len(xb):continue
  D=abs(np.log(xa.vol.values[:,None]/xb.vol.values[None,:]));D[xa.family.values[:,None]==xb.family.values[None,:]]=np.inf
  from scipy.optimize import linear_sum_assignment
  ia,ib=linear_sum_assignment(np.where(D<=np.log(1.25),D,1e4));use=D[ia,ib]<=np.log(1.25)
  if use.any():gaps.append((j,(xa.gain.values[ia[use]]-xb.gain.values[ib[use]]).mean(),sum(use)))
 if gaps:
  a=pd.DataFrame(gaps,columns=['j','delta','n']);v=a.groupby('j').delta.mean()
  matchedrows.append(dict(m=m,scope=scope,k=k,metric='volmatch',n=len(v),pairs=a.n.sum(),delta=v.mean(),positive=sum(v>0)))
  band(v.index,v.values,'matched_vol',k,4)
stats=[];prob=[];money=[];parts=[];months=[];intervals=[];annual=[];baskets=[];lostlog=[];evidence=[];matchedrows=[];flow=[]
for m in areas:
 r,a,q,S,b,d,ix,t,fam,A=source(m);y=np.load('priv3/y'+m+'.npy');ext=abs(y)>=.03;good=S*y>0
 data=pd.read_csv('private18/'+m+'_locked.csv')
 G={(k,target):g.sort_values('row').reset_index(drop=True) for (k,target),g in data.groupby(['k','target'])}
 rows=G[0,'turn'].row.values;sg=S[rows];tt=t[rows];D=d[rows];I=ix[rows]
 assert all(np.array_equal(rows,g.row) for g in G.values())
 close=q['c'][D+19,I];op=q['o'][D[:,None]+np.arange(7),I[:,None]]
 ok=np.isfinite(y[rows])&np.isfinite(op).all(1)&(op>0).all(1)&(close>0)&np.isfinite(close)
 assert np.array_equal(ok,np.isfinite(y[rows]))
 np.testing.assert_allclose((close/op[:,0]-1)[ok],y[rows][ok],atol=1e-12)
 peak=np.max((q['c'][D[:,None]+np.arange(20),I[:,None]]/op[:,0,None]-1)*sg[:,None],axis=1)
 hist=q['c'][D[:,None]+np.arange(-121,0),I[:,None]];vh=q['v'][D[:,None]+np.arange(-120,0),I[:,None]];lr=np.diff(np.log(hist),axis=1);valid=np.isfinite(lr)&(vh>0)
 vol=np.sqrt(ratio(np.where(valid,lr*lr,0).sum(1),valid.sum(1))).clip(.0005)
 # First decisive output; no fresh order if the trajectory is already missing.
 delay=np.full(len(rows),5);act=np.zeros(len(rows),bool);live=np.ones(len(rows),bool)
 for k in K:
  g=G[k,'turn'];stop=live&((g.pred>=.80)|(g.pred<.20)|~g.available|(k==5))
  delay[stop]=k;act[stop]=g.available[stop]&(g.pred[stop]>=.20);live[stop]=False
 assert not live.any()
 record=pd.DataFrame(dict(m=m,row=rows,code=r['names'][I],date=r['dates'][tt],S=sg,pairA=G[0,'turn'].pairA,realized=y[rows],peak=peak,step=delay,accept=act))
 for k in K:
  for target in ['turn','rest']:record[target+str(k)]=G[k,target].pred
  record['future'+str(k)]=np.where(ok,sg*(close/op[:,k]-1),np.nan)
 save(record,'private18/'+m+'_events')
 for scope,sel in [('A2',A[-1]),('catalog',np.ones(len(t),bool))]:
  u=sel[rows]&sel[b[rows]];wrong=u&ext[rows]&~good[rows]
  evidence.append(dict(m=m,scope=scope,n=sum(u),observed=sum(ok&u),extreme=sum(ext[rows]&u),true=sum(ext[rows]&u&good[rows]),false=sum(wrong),pullback=sum(wrong&(peak>0)),noStart=sum(wrong&(peak<=0)),small=sum(ok&u&~ext[rows]),missing=sum(~ok&u)))
  evalrule(0,'S',0,np.ones(len(rows),bool))
  for k in K:
   h=G[k,'turn'];s=G[k,'rest'];performance(sel,scope,k)
   evalrule(k,'filter',k,(h.available&(~h.active|(h.pred>=.20))).values)
   evalrule(k,'balanced',k,(h.available&(~h.active|(h.pred>=.50))).values)
   evalrule(k,'residual',k,(s.available&(~s.active|(s.pred>=.50))).values)
   evalrule(k,'confirm',k,(h.available&h.confirm).values)
   if k:matched(u,k)
   flow.append(dict(m=m,scope=scope,k=k,n=sum(u&(delay==k)),accepted=sum(u&(delay==k)&act),declined=sum(u&(delay==k)&~act)))
  evalrule(-1,'progressive',delay,act)
for k,x in [('signals',stats),('quality',prob),('cost',money),('attribution',parts),('monthly',months),('bands',intervals),('years',annual),('baskets',baskets),('coverage',evidence),('matched',matchedrows),('flow',flow),('lost',lostlog)]:save(x,('private18/' if k=='lost' else 'p18/')+k)
print('SCORED')
