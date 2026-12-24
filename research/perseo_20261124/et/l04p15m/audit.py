from fit import *
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from collections import Counter
import hashlib
for f in ['locked','input']:
 for line in (root/(f+'.sha256')).read_text().splitlines():
  sha,path=line.split()
  assert sha==hashlib.sha256(Path(path).read_bytes()).hexdigest()
output=[];checks=[]
for ar in areas:
 a,dates,c,o,good,r=get(ar)
 b=dict(np.load('priv2/'+ar+'.npz'));nd=pd.to_datetime(b['dates']); rr=b['X']; bn=b['bits'][:-1]&1>0
 assert len(bn)==90 and set(a['names'])==set(b['names']) and nd.is_monotonic_increasing
 names={v:i for i,v in enumerate(b['names'])};mp=np.array([names[v] for v in a['names']])
 masks={}
 for i in np.unique(rr[:,-1]).astype(int):
  cols=np.flatnonzero(rr[:,-1]==i); lookup=np.zeros((len(mp),90));lookup[rr[cols,1].astype(int)]=bn[:,cols].T
  masks[i]=lookup[mp]
 m=pd.read_csv(root/(ar+'_data.csv.gz'),float_precision='round_trip')
 l=pd.read_csv(root/(ar+'_locked.csv.gz'),float_precision='round_trip')
 audit=pd.read_csv(root/(ar+'_audit.csv'))
 assert (audit.train_end<audit.cut).all() and (audit.val_end.dropna()<audit.loc[audit.val_end.notna(),'cut']).all()
 assert (m.fit_end<m.t).all() and len(audit[audit.month>='2024'])==34*11*2
 n=0;refit=0;nb=0
 for ix in ['all','ex']:
  d=m[m['index']==ix];months=d.date.str[:7].values;t=d.t.values;y=d.M2.values
  preds=l[(l['index']==ix)&(l['mode']=='daily')].set_index('t')
  for k,X in design(d).items():
   Y=y if k!='C' else (y>0).astype(float);sc=np.full((len(y),4),np.nan)
   for month in np.unique(months[months>='2022']):
    test=months==month;cut=t[test].min();tr=(t+2<cut)&np.isfinite(y)&(y!=0)
    scale=StandardScaler().fit(X[tr]);xx=scale.transform(X[tr]);q=scale.transform(X[test])
    for j,pen in enumerate(pens):
     sc[test,j]=Ridge(alpha=pen*tr.sum(),solver='svd').fit(xx,Y[tr]).predict(q)
    if k=='C':sc[test]=sc[test].clip(0,1)
    if month<'2024':continue
    val=tr&np.isfinite(sc[:,0]);j=np.mean((sc[val]-Y[val,None])**2,axis=0).argmin()
    f=sc[test,j];prob=f if k=='C' else ((Y[val]-sc[val,j])[:,None]+f>0).mean(0)
    assert np.allclose(preds.loc[t[test],k],prob,rtol=0,atol=1e-10)
    refit+=len(f)
  for row in d[d.date>='2024'].itertuples():
   ids=np.fromstring(row.members,sep=';',dtype=int);fam=np.fromstring(row.fam,sep=';',dtype=int)
   freq=Counter(fam);w=np.array([1/freq[f]/len(freq) for f in fam]);t=row.t
   assert dates.get_loc(row.date)==t and len(ids)==row.n and len(freq)==row.nf
   if t+2>=len(dates):assert np.isnan(row.M2);continue
   ok=good[t+1:t+3,ids].all(0)&(o[t+1,ids]>0)&np.isfinite(o[t+1,ids])
   returns=np.zeros(len(ids));returns[ok]=np.log(c[t+2,ids[ok]])-np.log(o[t+1,ids[ok]])
   assert np.isclose(row.M2,(returns@w)/w[ok].sum() if w[ok].sum()>=.8-1e-12 else np.nan,equal_nan=True,atol=2e-13,rtol=0)
   n+=1
   if ix!='all':continue
   i=nd.searchsorted(dates[t],side='right')-1
   if i<0:continue
   assert nd[i]<=dates[t]
   B=masks[i][ids];inv=np.unique(fam,return_inverse=True)[1]
   count=np.zeros((inv.max()+1,90));np.add.at(count,inv,B)
   W=B/count[inv].clip(1);total=W.sum(0);used=ok@W
   M=np.where((used>=.8*total-1e-12)&(used>0),returns@W/used.clip(1e-12),np.nan)
   output.append([ar,row.date,str(nd[i].date()),*M]);nb+=1
 checks.append([ar,len(audit),refit,n,nb])
 print(checks[-1],flush=True)
write(pd.DataFrame(output,columns=['area','date','asof']+['B'+str(i) for i in range(90)]),'roses')
pd.DataFrame(checks,columns='area folds refits checked_returns basket_dates'.split()).to_csv(root/'checks.csv',index=False)
