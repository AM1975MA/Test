from fit import *
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from collections import Counter
import hashlib
for file in ['input','prior','locked']:
 for line in (root/(file+'.sha256')).read_text().splitlines():
  sha,path=line.split()
  assert sha==hashlib.sha256(Path(path).read_bytes()).hexdigest()
baskets=[];checks=[];baseline=[]
for area in areas:
 a=dict(np.load('pannelli/'+area+'.npz'));c,o,v=a['close'],a['open'],a['volume']
 dates=pd.DatetimeIndex(a['dates'])
 p=dict(np.load('priv2/'+area+'.npz'));nd=pd.to_datetime(p['dates']); rr=p['X']; bn=p['bits'][:-1]&1>0
 assert len(bn)==90 and set(a['names'])==set(p['names'])
 names={v:i for i,v in enumerate(p['names'])};mp=np.array([names[v] for v in a['names']])
 masks={}
 for i in np.unique(rr[:,-1]).astype(int):
  cols=np.flatnonzero(rr[:,-1]==i); lookup=np.zeros((len(mp),90));lookup[rr[cols,1].astype(int)]=bn[:,cols].T
  masks[i]=lookup[mp]
 s=pd.read_csv(root/(area+'_samples.csv.gz'));m=pd.read_csv(root/(area+'_market.csv.gz'))
 z=pd.read_csv(root/(area+'_locked.csv.gz'));zm=pd.read_csv(root/(area+'_market_locked.csv.gz'))
 audit=pd.read_csv(root/(area+'_audit.csv'))
 assert (audit.last_train_end<audit.first_test).all() and (audit.last_val_end.dropna()<audit.loc[audit.last_val_end.notna(),'first_test']).all()
 assert len(audit[audit.month>='2024'])==34*5*4*2
 assert (s.fit_end<s.t).all() and (m.fit_end<m.t).all()
 assert np.allclose(z.fM+z.fR,z.fS) and np.allclose(z.M+z.R,z.Y,equal_nan=True)
 ex={row.t:set(map(int,row.members.split(';'))) for row in m[m['index']=='ex'].itertuples()}
 sens={};verified=0;good=np.isfinite(c)&(c>0)&np.isfinite(v)&(v>0)
 for kind,df in [('M',m),('Y',s[s['index']=='all'])]:
  for row in df[df.date>='2024'].itertuples():
   ids=np.fromstring(row.members,sep=';',dtype=int);fam=np.fromstring(row.fam,sep=';',dtype=int)
   freq=Counter(fam);w=np.array([1/freq[f]/len(freq) for f in fam])
   assert row.t==dates.get_loc(row.date) and row.n==len(ids) and row.nf==len(freq)
   if kind=='Y':
    assert not set(ids)&ex[row.t] and len(freq)>=4
    i=nd.searchsorted(pd.Timestamp(row.date),side='right')-1
    assert i in masks and nd[i]<=pd.Timestamp(row.date)
    sens[row.t,row.cluster]=masks[i][ids].mean(0)
   t=row.t
   for h in H:
    y=getattr(row,kind+str(h));pred=np.nan
    if t+h<len(dates):
     ok=good[t+1:t+h+1,ids].all(0)&(o[t+1,ids]>0)&np.isfinite(o[t+1,ids])
     if (kind=='Y' and ok.all()) or (kind=='M' and w[ok].sum()>=.8-1e-12):
      pred=np.average(np.log(c[t+h,ids[ok]])-np.log(o[t+1,ids[ok]]),weights=w[ok])
    assert np.isclose(y,pred,equal_nan=True,atol=2e-13,rtol=0)
    verified+=int(np.isfinite(y))
 for h in H:
  sub=z[(z['index']=='all')&(z.h==h)&z.Y.notna()&(z.Y!=0)]
  W=np.stack([sens[r.t,r.cluster] for r in sub.itertuples()])
  for t in sub.t.unique():
   u=sub.t.values==t;W[u]/=W[u].sum(0).clip(1e-14)
  y=(sub.Y.values>0).astype(float);err=lambda k:(sub['p'+k].values-y)**2
  for k in ['D','onlyM','onlyR']:
   diff=W.T@(err(k)-err('S'))/np.where(W.sum(0)>0,W.sum(0),np.nan)
   for b,x in enumerate(diff):baskets.append([area,h,b,k+'-S',int(np.round(W[:,b].sum())),int((W[:,b]>0).sum()),x])
 # Independent refit of market, all folds and all penalties, including calibration
 refits=0
 for ix in ('all','ex'):
  d=m[m['index']==ix];months=d.date.str[:7].values;t=d.t.values;X=d[Mcols].values
  for h in H:
   y=d['M'+str(h)].values;sc=np.full((len(y),4),np.nan)
   locked=zm[(zm['index']==ix)&(zm.h==h)].set_index('t')
   for month in np.unique(months[months>='2022']):
    test=months==month;cut=t[test].min();tr=(t+h<cut)&np.isfinite(y)
    scale=StandardScaler().fit(X[tr]);xx=scale.transform(X[tr]);q=scale.transform(X[test])
    for j,pen in enumerate(P):
     sc[test,j]=Ridge(alpha=pen*tr.sum(),solver='svd').fit(xx,y[tr]).predict(q)
    if month<'2024':continue
    val=tr&np.isfinite(sc[:,0]);j=np.mean((sc[val]-y[val,None])**2,axis=0).argmin()
    f=sc[test,j];val=val&(y!=0)
    prob=((y[val]-sc[val,j])[:,None]+f>0).mean(0)
    assert np.allclose(locked.loc[t[test],'fM'],f,atol=1e-10,rtol=0) and np.allclose(locked.loc[t[test],'pM'],prob,atol=1e-10,rtol=0)
    refits+=len(f)
    for ti,freq in zip(t[test],prob):
     row=locked.loc[ti]
     if np.isfinite(row.M) and row.M!=0:
      b=int(row.M>0);p0=(y[tr&(y!=0)]>0).mean()
      baseline.append([area,ix,h,row.date,b,freq,p0,.25-(freq-b)**2,(p0-b)**2-(freq-b)**2])
 checks.append([area,len(audit),len(sens),verified,refits])
 print(area,checks[-1],flush=True)
pd.DataFrame(baskets,columns='area h basket comparison weeks observations gain'.split()).to_csv(root/'basket.csv',index=False)
pd.DataFrame(checks,columns='area folds external_groups checked_returns market_refits'.split()).to_csv(root/'checks.csv',index=False)
pd.DataFrame(baseline,columns='area index h date up prob freq flat_gain freq_gain'.split()).to_csv(root/'baseline.csv',index=False)
