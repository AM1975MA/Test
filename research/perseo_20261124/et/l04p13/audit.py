from run import *
import hashlib
from scipy.stats import rankdata
PRIOR=Path(os.environ.get('PERSEO_PRIOR','priv2'))
allcov=[]; allbasket=[]; leadstat=[]
for area in ['TR','USA','EU']:
 d=pd.read_csv(root/(area+'_samples.csv.gz'))
 cov=pd.read_csv(root/(area+'_coverage.csv')); co=cov[cov.date>='2024-01-01']; a=dict(np.load('pannelli/'+area+'.npz'))
 assert (d.fit_end<d.t).all() and (d.forward1>0).all() and (d.forward2>0).all() and (d.forward1>d.inverse1).all() and (d.forward2>d.inverse2).all()
 assert (d.nleaders<d.n).all() and (d.target_families>=3).all()
 for row in d.itertuples():
  li=row.lead_ids.split(';');ti=row.target_ids.split(';')
  assert not set(li)&set(ti) and len(li)==row.nleaders and len(li)+len(ti)==row.n
 allcov.append([area,len(a['names']),len(d),len(co),co.eligible.mean(),co.covered.mean(),co.groups.sum(),co.qualified.sum(),co.selected.sum(),(co.selected>0).sum(),len(set(';'.join(d.target_ids).split(';'))|set(';'.join(d.lead_ids).split(';')))])
 z=pd.read_csv(root/(area+'_locked.csv.gz')); au=pd.read_csv(root/(area+'_audit.csv'))
 assert (au.last_train_end<au.first_test).all() and (au.last_val_end<au.first_test).all()
 # Recompute outcomes from input with family weights at cluster date for sampled cases.
 names={v:i for i,v in enumerate(a['names'])}; c=a['close'];o=a['open'];v=a['volume'];dates=pd.DatetimeIndex(a['dates'])
 rg=np.random.default_rng(42);chosen=d.sample(min(30,len(d)),random_state=42)
 for row in chosen.itertuples():
  ids=np.array([names[x] for x in row.target_ids.split(';')]);t=row.t
  for h in H:
   y=getattr(row,'y'+str(h))
   if not np.isfinite(y):continue
   ret=np.log(c[t+h,ids]/o[t+1,ids])
   assert ret.min()-1e-12<=y<=ret.max()+1e-12
   assert np.all(v[t+1:t+h+1,ids]>0)
 # Historical membership sensitivity: date-matched 90 basket masks; catalog forecast and target unchanged.
 p=dict(np.load(PRIOR/(area+'.npz'))); assert set(p['names'])==set(a['names'])
 nd=pd.to_datetime(p['dates']); rr=p['X']; bn=p['bits'][:-1]&1>0; nmap={v:i for i,v in enumerate(p['names'])}
 z=z[(z.target=='y')&z.valid].copy()
 assert len(bn)==90
 for h,x in z.groupby('h'):
  ww=[]; selected=[]
  for row in x.itertuples():
   m=nd.searchsorted(pd.Timestamp(row.date),side='right')-1
   if m<0:continue
   cols=np.flatnonzero(rr[:,-1]==m); lookup=dict(zip(rr[cols,1].astype(int),cols))
   lead=[lookup[nmap[v]] for v in row.lead_ids.split(';') if nmap[v] in lookup]
   target=[lookup[nmap[v]] for v in row.target_ids.split(';') if nmap[v] in lookup]
   if not lead or not target:weight=np.zeros(len(bn))
   else:weight=bn[:,target].sum(1)/len(row.target_ids.split(';'))*bn[:,lead].any(1)
   ww.append(weight);selected.append(row)
  W=np.asarray(ww); t=np.array([r.t for r in selected]);y=np.array([r.outcome>0 for r in selected])
  raw=np.array([r.raw for r in selected]);temporal=np.array([r.temporal for r in selected]);gain=(raw-y)**2-(temporal-y)**2
  for ti in np.unique(t):
   mask=t==ti;W[mask]/=W[mask].sum(0).clip(1e-12)
  values=(W.T@gain)/W.sum(0).clip(1e-12)
  for b in range(len(bn)):allbasket.append([area,h,b,int((W[:,b]>0).sum()),float(values[b]) if W[:,b].sum()>0 else np.nan])
 # Counts of leaders vs all eligible cluster appearances, per ticker, no inference about persistence.
 l={};tot={}
 for row in d[d.date>='2024-01-01'].itertuples():
  for x in row.lead_ids.split(';'): l[x]=l.get(x,0)+1;tot[x]=tot.get(x,0)+1
  for x in row.target_ids.split(';'):tot[x]=tot.get(x,0)+1
 for x,n in tot.items():leadstat.append([area,x,n,l.get(x,0),l.get(x,0)/n])
 print(area,'audit ok',flush=True)
pd.DataFrame(allcov,columns='area catalog_series observations weeks_test mean_eligible mean_covered clusters qualified selected activeweeks unique_participants'.split()).to_csv(root/'coverage.csv',index=False)
pd.DataFrame(allbasket,columns='area h basket observations delta_brier'.split()).to_csv(root/'basket_sensitivity.csv',index=False)
pd.DataFrame(leadstat,columns='area ticker appearances leader fraction'.split()).to_csv(root/'leader_frequency.csv',index=False)
