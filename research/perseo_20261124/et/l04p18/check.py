"""Independent joins, cash ledgers, trajectory subgroups and negative control."""
import model as md
from model import pd,np,areas,K,save,source
from scipy.stats import rankdata
read=lambda x:pd.read_csv("p18/"+x+".csv")
aud=read("audit"); s=read('signals');cost=read('cost')
assert (aud.latest_outcome<aud.cut).all() and (aud.latest_validation<aud.cut).all() and (aud.last_feature==aud.cut+aud.k-1).all()
assert aud[aud.j>=12].active.all() and aud.groupby(['m','target','j']).ntrain.nunique().max()==1
bands=[];sub=[];control=[];test=[];rows=[]
def avg(v):return pd.Series(v).groupby(j[ix]).mean().mean()
for m in areas:
 r,a,q,S,prev,d,i,j,fam,A=source(m)
 Y=q['c'][d+19,i]/q['o'][d,i]-1
 Y[~(q['v'][d[:,None]+np.arange(20),i[:,None]]>0).all(1)]=np.nan
 np.testing.assert_allclose(Y,np.load('priv3/y'+m+'.npy'),atol=1e-12)
 key={(int(u),int(v)):n for n,(u,v) in enumerate(zip(j,i))};assert len(key)==len(j)
 b=np.array([key.get((u-1,v),-1) for u,v in zip(j,i)])
 assert (prev==b).all()
 pair=(j>=12)&(b>=0);fire=pair&(d[b]+19<d)&(Y[b]*S[b]>=.03)&(S[b]!=S)
 lock=pd.read_csv('private18/'+m+'_locked.csv')
 assert (lock['asof']==lock.d+lock.k-1).all()
 # Mask the future for one held-out renewal in each area at each horizon.
 Z,cols,_=md.build(m);last=Z.j.max();cut=q['cut'][21+last]
 for k in K:
  Q=dict(q)
  for col in ['c','o','v']:
   Q[col]=q[col].copy();Q[col][cut+k:]=0 if col=='v' else 1.0
  md.source=lambda _: (r,a,Q,S,prev,d,i,j,fam,A)
  R,_,_=md.build(m);md.source=source
  keep=cols[k][-1]+['available','row','pairA','asof']
  pd.testing.assert_frame_equal(Z.loc[(Z.j==last)&(Z.k==k),keep].reset_index(drop=True),R.loc[(R.j==last)&(R.k==k),keep].reset_index(drop=True))
  p=lock[(lock.target=='turn')&(lock.k==k)].set_index('row').sort_index()
  np.testing.assert_array_equal(p.index,np.flatnonzero(fire))
  X=S.copy();X[p.index[(p.pred<.2)|~p.available]]*=-1
  for scope,sel in [('A2',A[-1]),('catalog',np.ones(len(j),bool))]:
   take=pair&sel&sel[b];eligible=fire&take;ext=take&(abs(Y)>=.03)&(abs(Y[b])>=.03)
   exact=lambda x:set(np.flatnonzero(ext&(Y*Y[b]<0)&(Y*x>0)&(Y[b]*x[b]>0)))
   g=s.query("m==@m and scope==@scope and k==@k and policy=='filter'").iloc[0]
   assert (len(exact(S)-exact(X)),len(exact(X)-exact(S)),len(exact(X)))==(g.lost,g.added,g.exact)
   ix=np.flatnonzero(eligible&np.isfinite(Y));side=S[ix];sell=side<0
   op=q['o'][d[ix],i[ix]];late=q['o'][d[ix]+k,i[ix]];end=q['c'][d[ix]+19,i[ix]]
   assert p.loc[ix].available.all()
   def cash(o):
    v=(9999/(o*1.0015))*end
    v[sell]=10000/op[sell]*o[sell]*.9985-1
    return v
   now=cash(op);wait=cash(late);final=np.where(X[ix]==side,wait,np.where(sell,10000/op*end,10000))
   c=cost.query("m==@m and scope==@scope and k==@k and policy=='filter' and stress=='base'").iloc[0]
   np.testing.assert_allclose([avg(now-wait),avg(final-wait),avg(final-now)],[c.wait,c.benefit,c.net],atol=1.e-8)
   w=Y[ix]*side; veto=X[ix]!=side; pp=p.loc[ix].pred.values;ff=p.loc[ix].freq.values
   trace=side[:,None]*(q['c'][d[ix,None]+np.arange(20),i[ix,None]]/op[:,None]-1)
   peak=trace.max(1);touch=trace[:,:k].max(1)>0 if k else np.zeros(len(ix),bool)
   for kind,v in [('delay',wait-now),('veto',final-wait)]:
    seq=pd.Series(v).groupby(j[ix]).mean().reindex(range(12,34)).values
    info=dict(m=m,scope=scope,k=k,component=kind,mean=np.nanmean(seq),dates=np.isfinite(seq).sum(),plus=sum(seq>0),minus=sum(seq<0),omit_best=np.nanmean(np.delete(seq,np.nanargmax(seq))),omit_worst=np.nanmean(np.delete(seq,np.nanargmin(seq))))
    for L in [3,6]:
     sims=(np.random.default_rng(18000+L).integers(0,22,(10000,(22+L-1)//L,1))+np.arange(L)).reshape(10000,-1)[:,:22]%22
     x=seq[sims];n=np.isfinite(x).sum(1);lo,hi=np.quantile(np.nansum(x,1)[n>0]/n[n>0],[.0025,.9975])
     info['lo'+str(L)]=lo;info['hi'+str(L)]=hi
    bands.append(info)
   for label,mask in [('real',w>=.03),('pullback',(w<=-.03)&(peak>0)),('never',(w<=-.03)&(peak<=0)),('small',abs(w)<.03)]:
    sub.append(dict(m=m,scope=scope,k=k,kind=label,n=mask.sum(),veto=sum(mask&veto),visible=sum(mask&touch),blocked_visible=sum(mask&touch&veto),dates=len(set(j[ix][mask])),future_positive=sum(mask&((end/late-1)*side>0)),veto_pb=avg(mask*(final-wait)),delay_pb=avg(mask*(wait-now)),net_pb=avg(mask*(final-now))))
   for name,h in [('real_vs_pullback',(w>=.03)|((w<=-.03)&(peak>0))),('touched',touch&(abs(w)>=.03))]:
    v=pd.DataFrame(dict(j=j[ix],y=w>0,p=pp,ref=ff))[h]
    a1=[]
    for _,l in v.groupby('j'):
     n=l.y.sum();l0=len(l)-n
     if n*l0:a1.append((rankdata(l.p)[l.y].sum()-n*(n+1)/2)/(n*l0))
    br=lambda a:((a-v.y)**2).groupby(v.j).mean().mean()
    test.append(dict(m=m,scope=scope,k=k,kind=name,n=len(v),dates=v.j.nunique(),real=v.y.sum(),brier=br(v.p),ref=br(v.ref),auc=np.mean(a1) if a1 else np.nan,mixed=len(a1)))
   rows.append(c.to_dict())
   if k==0:continue
   ix=np.flatnonzero(take&np.isfinite(Y)&(fire|(S==S[b])))
   side=S[ix];C=q['c'][d[ix]+k-1,i[ix]];o=q['o'][d[ix],i[ix]]
   u=pd.DataFrame(dict(j=j[ix],side=side,alarm=fire[ix],conf=side*(C/o-1)>0,gain=100*side*(q['c'][d[ix]+19,i[ix]]/q['o'][d[ix]+k,i[ix]]-1)))
   a0=u.groupby(['j','side','alarm','conf']).gain.mean().unstack().reindex(columns=[False,True])
   diff=(a0[True]-a0[False]).unstack().reindex(columns=[False,True]).dropna().groupby(level=0).mean()
   control.append(dict(m=m,scope=scope,k=k,n=len(diff),alarm=diff[True].mean(),steady=diff[False].mean(),extra=(diff[True]-diff[False]).mean(),positive=sum(diff[True]>diff[False])))
for name,z in [('mechanism',sub),('subgroups',test),('placebo',control),('main',rows),('components',bands)]:save(z,'p18/'+name)
print('Independent audit OK')
