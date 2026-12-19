import numpy as np,pandas as pd
from pathlib import Path
D=Path('et171')
brier=[];alerts=[];directions=[];plans=[];econ=[];shock=[];strata=[];joint=[];years=[]
def div(x,y):return x/y if y else np.nan
for m in ['USA','EU','TR']:
 rng=np.random.default_rng(171);a=np.load(D/f'pred_{m}.npz')['a']
 j,d,i,w,y,r,eff,gap,night,intra,area,s=a[:,:12].T
 old=np.load(f'et168/pred_{m}.npz')['a']
 assert np.allclose(old[:,:5],a[:,:5],equal_nan=True)
 del old
 ok=np.isfinite(r);base=(r>=1.5)&(eff>=.7);hot=base&(abs(y)>=.03);up=y>0
 edges=np.r_[0,np.where(np.diff(d))[0]+1,len(d)]
 N=np.repeat(np.diff(edges),np.diff(edges));rank=np.zeros((len(a),12),int)
 high=np.zeros(len(a),bool);group=np.zeros(len(a),int)
 for b,(l,h) in enumerate(zip(edges,edges[1:])):
  rank[l:h]=np.argsort(np.argsort(-a[l:h,18:30],axis=0,kind='stable'),axis=0)
  high[l:h]=s[l:h]>np.nanmedian(s[l:h])
  group[l:h]=10*b+np.argsort(np.argsort(s[l:h]))*10//(h-l)
 boot=((rng.integers(34,size=(2000,12,1))+np.arange(3))%34).reshape(2000,-1)[:,:34]
 def sums(x):return np.bincount(j.astype(int)-24,weights=x,minlength=34)
 def band(x):return np.quantile(x,[.025/3,1-.025/3])
 def comp(x,y):
  X=sums(x);Y=sums(y);return X[boot].sum(1)/Y[boot].sum(1).clip(1)
 assert a.shape[1]==41 and (eff[ok]<=1.000001).all()
 valid=ok&np.isfinite(night+intra)
 assert np.allclose((night+intra)[valid],np.log1p(y[valid]))
 for t,(name,event) in enumerate(zip(['one','two','three','five','up','down'],[base&(abs(y)>=k) for k in (.01,.02,.03,.05)]+[hot&up,hot&~up])):
  masks=[('all',ok)]
  for scope,mask in masks:
   losses=np.array([sums(mask*(np.clip(a[:,12+6*k+t],0,1)-event)**2) for k in range(3)])
   gain=100*(1-losses[2][boot].sum(1)/losses[1][boot].sum(1))
   brier.append([m,name,scope,mask.sum(),event[mask].sum(),event[mask].mean(),*(losses.sum(1)/mask.sum()),100*(1-losses[2].sum()/losses[1].sum()),*band(gain)])
   for k,model in enumerate(['vol','full']):
    for pct in ([5,10,20] if t==2 else [10]):
     alarm=rank[:,6*k+t]<np.ceil(N*pct/100)
     frac=np.bincount(group,weights=alarm)/np.bincount(group).clip(1)
     ref=frac[group]
     cases=[('standard',mask,event)]
     for key,u,e in cases:
      z=u&alarm;hit=z&e
      alerts.append([m,name,scope,key,model,pct,u.sum(),e[u].sum(),e[u].mean(),z.sum(),hit.sum(),e[z].mean(),div(hit.sum(),e[u].sum()),div(ref[u&e].sum(),ref[u].sum()),(alarm&~ok).sum()])
 alarm=rank[:,8]<np.ceil(N*.1)
 for year in range(3):
  u=ok&(j>=24+12*year)&(j<36+12*year)
  years.append([m,2024+year,u.sum(),hot[u].sum(),hot[u].mean(),(u&alarm).sum(),hot[u&alarm].sum(),hot[u&alarm].mean()])
 import sys
 sys.path.insert(0,'et166')
 from data import prices
 names=prices(m)[1]
 ids=i.astype(int)
 assert np.allclose(a[:,26],a[:,28]+a[:,29])
 cnt=np.bincount(ids[alarm&hot],minlength=len(names))
 top=np.argsort(-cnt,kind='stable')[:3]
 print(m,names[top].tolist(),cnt[top])
 for k in top:shock.append([m,names[k],cnt[k],(alarm&(ids==k)).sum()])
 def test(key,sel,buy):
  u=sel&ok&(y!=0);pos=u&up;neg=u&~up
  ba=(buy[pos].mean()+(~buy[neg]).mean())/2 if pos.any() and neg.any() else np.nan
  ci=band((comp(buy&pos,pos)+comp(~buy&neg,neg))/2) if min(pos.sum(),neg.sum())>50 else [np.nan]*2
  directions.append([m,key,u.sum(),hot[u].sum(),up[u].mean(),(y[u]>=.03).sum(),(y[u]<=-.03).sum(),ba,*ci,(u&buy).sum(),div((buy&pos).sum(),(buy&u).sum()),div((~buy&pos).sum(),(~buy&u).sum()),div(y[u&buy].sum(),(u&buy).sum()),div(y[u&~buy].sum(),(u&~buy).sum())])
 buy=a[:,31]>=a[:,30]
 for key,sel in [('true',hot),('alerts',alarm),('hits',alarm&hot),('open',w>0),('all',ok),('ex3',alarm&~np.isin(ids,top)),('strong',alarm&(abs(y)>=.03))]:
  test(key,sel,buy)
 if m=='USA':test('ex_BIL_SHV',alarm&~names[ids].isin(['BIL','SHV']),buy)
 for b in range(3):test(str(b+2024),alarm&(j>=24+12*b)&(j<36+12*b),buy)
 for b,row in pd.read_csv(D/f'omit_{m}.csv').iterrows():
  col=32+3*b;selected=np.zeros(len(y),bool)
  for l,h in zip(edges,edges[1:]):
   selected[l+np.argsort(-a[l:h,col],kind='stable')[:int(np.ceil((h-l)*.1))]]=True
  for key,sub in [('held',ids==row.id),('rest',ids!=row.id)]:
   test(key+'_'+row.ticker,selected&sub,a[:,col+2]>=a[:,col+1])
 for k in range(10):
  sub=ok&(group%10==k)
  strata.append([m,k,sub.sum(),hot[sub].sum(),(sub&alarm).sum(),(sub&alarm&hot).sum()])
 u=rank[:,10]<np.ceil(N*.1);v=rank[:,11]<np.ceil(N*.1)
 for key,z in [('up',u),('down',v),('common',u&v),('up_only',u&~v),('down_only',v&~u)]:
  b=z&ok
  joint.append([m,key,b.sum(),(b&hot&up).sum(),(b&hot&~up).sum(),up[b].mean(),y[b].mean()])
 veto=alarm&~buy
 paths=[];arr=[]
 for b in range(24,58):
  ix=(j==b)&(w>0);W=w[ix];Y=y[ix];Z=veto[ix];cash=W@Z
  row=[m,b,len(W),ok[ix].sum(),hot[ix].sum(),alarm[ix].sum(),(hot&alarm&ix).sum(),Z.sum(),cash]
  if not np.isfinite(Y).all():plans.append(row+[np.nan]*6);continue
  delta=-(W*Z)@Y
  order=rng.random((1000,len(W))).argsort(1)
  ww=W[order];cut=np.minimum(ww,(cash-(ww.cumsum(1)-ww)).clip(0))
  assert np.allclose(cut.sum(1),cash)
  ctrl=-(cut*Y[order]).sum(1);paths.append(ctrl)
  row.extend([W@Y,delta,ctrl.mean(),(Y>=.03).sum(),((Y>=.03)&Z).sum(),((Y<=-.03)&Z).sum()])
  plans.append(row);arr.append(row)
 t=np.array([r[2:] for r in arr],float)
 paths=np.array(paths);np.save(D/f'paths_{m}.npy',paths)
 delta=t[:,8];cash=t[:,6]
 econ.append([m,len(t),*t[:,:6].sum(0),cash.mean(),*t[:,10:].sum(0),t[:,7].mean()*1e4,delta.mean()*1e4,(delta*1e4+30*cash).mean(),paths.mean()*1e4,(paths.mean(0)<delta.mean()-1e-12).mean(),(np.ptp(paths,axis=1)>1e-10).sum()])
def save(name,data,cols):pd.DataFrame(data,columns=cols.split()).to_csv(D/(name+'.csv'),index=False,float_format='%.9g')
save('brier',brier,'m target scope n events base freq vol full gain_pct lo hi')
save('alerts',alerts,'m target scope key model pct n events base alerts hits precision recall matched missing')
save('years',years,'m year n events base alerts hits precision')
save('leaders',shock,'m ticker hits alarms')
save('bands',strata,'m decile n events alarms hits')
save('joint',joint,'m model n rise fall positive ret')
save('direction',directions,'m key n hits positive up3 down3 ba lo hi buy up_buy up_sell ret_buy ret_sell')
save('plans',plans,'m j openings valid events alarms hits cut cash unica delta random strong lost avoided')
save('economic',econ,'m plans openings valid events alarms hits cut cash strong lost avoided unica_bp delta0 delta30 random0 beat flexible')
