from data163 import *
import sys
dest=Path('et163/all' if 'all' in sys.argv else 'et163');dest.mkdir(exist_ok=True)
def save(x,k,m):pd.DataFrame(x).to_csv(dest/(k+'_'+m+'.csv'),index=False,float_format='%.11g')
def metrics(r,y):
 v=np.vstack([np.ones((1,r.shape[1])),np.cumprod(1+r,axis=0)])
 return (v[-1]**(1/y)-1)*100,100*(v/np.maximum.accumulate(v,axis=0)-1).min(0)
def run(m):
 d,O,g,fam,W,fee,stop,ret,err=data(m)
 assert err.abs().max()<1e-10
 X=O.pct_change(fill_method=None)
 dates=sorted(g.date.unique());n=len(d)-1
 y=(pd.Timestamp(d.index[-1])-pd.Timestamp(d.index[0])).days/365.2425
 actual=d.nav.pct_change().values[1:]
 J=pd.DataFrame(dict(date=d.index[:-1],plan='initial',net=actual,fee=fee.values[:-1],stop=stop.values[:-1],weight=W.sum(axis=1).values[:-1]))
 J['unassigned']=actual-J.fee-J.stop
 modes=['risk','group']
 if 'catalog' in sys.argv:
  from categories import classify
  mapping=pd.Series(classify(m,O.columns),index=O.columns);modes.append('catalog')
 rng=np.random.default_rng(163);catrng=np.random.default_rng(1631)
 paths={k:np.tile(actual[:,None],(1,1000)) for k in modes}
 audit=[];legs=[];passive=actual.copy();wealth=d.nav.iloc[0];prev=None
 for z,dt in enumerate(dates):
  i=d.index.get_loc(dt);j=d.index.get_loc(dates[z+1]) if z<57 else n
  ids=list(g[g.date==dt].ticker)
  w=W.iloc[i:j];held=list(w.columns[w.sum()>1e-9])
  names=pd.Index(ids+sorted(set(held)-set(ids)));N=len(ids)
  if "catalog" in modes:tags=mapping.loc[names].to_numpy();assert len(tags)==len(names)
  a=X.loc[X.index<pd.Timestamp(dt),names].to_numpy()
  h=np.isfinite(a);a=np.nan_to_num(a)
  assert len(a)>=63
  base=a[:,:N].sum(1);cnt=h[:,:N].sum(1)
  b=base/np.maximum(cnt,1)
  J.loc[i:j-1,'plan']=dt;J.loc[i:j-1,'regime']=int(np.prod(1+b[-63:])>1)
  J.loc[i:j-1,'unassigned']=0.
  r=ret.loc[w.index,names].to_numpy()
  # Replica passiva con gli stessi pesi di apertura iniziali e turnover effettivo.
  weights=w.iloc[0].to_numpy()
  dollars=wealth*weights
  if prev is None:
   if i:wealth=d.nav.iloc[i];dollars=wealth*weights
   prev=weights*wealth
   trades=fills.query("market==@m and date==@dt and kind=='REBALANCE'")
   for row in trades.itertuples():prev[O.columns.get_loc(row.ticker)]-=row.notional
  for _ in range(10):
   dif=abs(dollars-prev);cost=.0015*dif.sum()+(dif>1e-6).sum()
   dollars=weights*min(wealth,(wealth-cost)/max(weights.sum(),1e-12))
  cash=wealth-cost-dollars.sum()
  for l in range(i,j):
   dollars*=1+ret.iloc[l].fillna(0).to_numpy()
   value=cash+dollars.sum();passive[l]=value/wealth-1;wealth=value
  prev=dollars.copy()
  family=fam.loc[dt].reindex(names).to_numpy()
  assert pd.notna(family).all()
  for typ in modes:
   paths.setdefault('hold_'+typ,np.tile(actual[:,None],(1,1000)))
   paths['hold_'+typ][i:j]=np.cumprod(1+passive[i:j,None],axis=0)

  deployed=(1+passive[i]-cash/(wealth/np.prod(1+passive[i:j])))/(1+np.nansum(weights*ret.iloc[i].values)/max(weights.sum(),1e-12))

  for ticker in held:
   k=names.get_loc(ticker);wt=w[ticker].values
   eligible=np.arange(N)[family[:N]!=family[k]]
   l=np.flatnonzero(family[:N]==family[k])
   market=(base-a[:,l].sum(1))/np.maximum(cnt-h[:,l].sum(1),1)
   future=np.nanmean(r[:,eligible],axis=1)
   valid=h&((cnt>2)[:,None])
   counts=valid.sum(0).clip(1)
   ma=market[:,None]
   mu=(valid*ma).sum(0)/counts;u=(valid*a).sum(0)/counts
   dx=(ma-mu)*valid;dy=(a-u)*valid
   beta=(dx*dy).sum(0)/np.maximum((dx**2).sum(0),1e-14)
   vol=np.sqrt((dy**2).sum(0)/counts)
   resid=dy-dx*beta
   corr=resid[:,k]@resid/np.maximum(np.linalg.norm(resid[:,k])*np.linalg.norm(resid,axis=0),1e-14)
   ok=eligible[(counts[eligible]>=60)&(valid[:,k]@valid[:,eligible].astype(float)>=60)]
   peers=ok[np.argsort(-corr[ok])[:5]];peers=peers[corr[peers]>0]
   assert counts[k]>=60 and np.isfinite(r[:,k][wt>0]).all()
   target=np.nan_to_num(r[:,k]);M=beta[k]*future
   record=dict(plan=dt,ticker=ticker,idonei=N,held_P01=k<N,history=counts[k],beta=beta[k],vol=vol[k]*np.sqrt(252),days=wt.sum())
   def add(key,x):
    if key not in J:J[key]=0.
    J.loc[i:j-1,key]+=wt*x
   add('market',future);add('beta_extra',M-future)
   for typ in modes:
    pool=ok[(abs(beta[ok]-beta[k])<=.25)&(vol[ok]>=.8*vol[k])&(vol[ok]<=1.25*vol[k])]
    if typ!='risk':
     if typ=='catalog':
      record['sector']=tags[k];assert tags[k]==mapping[ticker]
      peers=ok[(tags[ok]==tags[k])&(tags[k]!='-')]
     pool=np.intersect1d(pool,peers)
     support=len(peers)>=2
     if support:
      den=h[:,peers].sum(1);ix=valid[:,k]&(den>=2)
      grp=a[:,peers].sum(1)/den.clip(1)
      support=ix.sum()>=60
     if support:
      des=np.column_stack([np.ones(ix.sum()),market[ix],grp[ix]])
      coef=np.linalg.lstsq(des,a[ix,k],rcond=None)[0]
      gamma=np.linalg.lstsq(des[:,:2],grp[ix],rcond=None)[0][1]
      G=coef[2]*(np.nanmean(r[:,peers],axis=1)-gamma*future)
      G=np.where(np.isfinite(r[:,peers]).sum(1)>=2,G,np.nan)
     else:G=np.full(len(wt),np.nan)
     add(typ,np.nan_to_num(G));add(typ+'_known',np.isfinite(G))
     add(typ+'_res',np.where(np.isfinite(G),target-M-G,0))
     add(typ+'_unknown',np.where(np.isfinite(G),0,target-M))
     record[typ+'_n']=len(peers)
    record[typ+'_choices']=len(pool)
    if len(pool):
     picks=(catrng if typ=='catalog' else rng).choice(pool,1000)
     rr=r[:,picks]
     paths['hold_'+typ][i:j]+=deployed*wt[0]/max(weights.sum(),1e-12)*(np.cumprod(1+np.nan_to_num(rr),axis=0)-np.cumprod(1+target[:,None],axis=0))
     paths[typ][i:j]+=wt[:,None]*np.where(np.isfinite(rr),rr-target[:,None],0)
     add(typ+'_coverage',np.isfinite(rr).mean(1))
     add(typ+'_absbeta',np.abs(beta[picks]-beta[k]).mean())
     add(typ+'_absvol',np.abs(vol[picks]/vol[k]-1).mean())
    else:
     for field in ['_coverage','_absbeta','_absvol']:add(typ+field,0)
   legs.append(record)
  for typ in modes:
   tmp=paths['hold_'+typ][i:j].copy()
   paths['hold_'+typ][i:j]=tmp/np.vstack([np.ones((1,1000)),tmp[:-1]])-1
 assert sum(g.groupby('date').size())==len(g)
 J['passive']=passive
 J['regime']=J.regime.fillna(-1)
 for typ in modes[1:]:
  assert np.max(abs(J.net-J[['fee','stop','unassigned','market','beta_extra',typ,typ+'_res',typ+'_unknown']].sum(axis=1)))<1e-9
 scale=np.log1p(actual)/np.where(actual==0,1,actual);scale[actual==0]=1
 for key in ['fee','stop','unassigned','market','beta_extra','group','group_res','group_unknown','catalog','catalog_res','catalog_unknown']:
  if key in J:J[key+'_log']=J[key]*scale
 stats=[];allpaths=[]
 for name,r in dict(UNICA=actual[:,None],hold=passive[:,None],**paths).items():
  cg,dd=metrics(r,y)
  allpaths.extend(dict(model=name,path=k,cagr=x,dd=v) for k,(x,v) in enumerate(zip(cg,dd)))
  dl=np.log1p(passive if name.startswith('hold_') else actual)-np.log1p(r).mean(1)
  months=pd.Series(dl).groupby(J.plan).sum().drop('initial',errors='ignore').values
  starts=rng.integers(0,58,(2000,20))
  boot=months[((starts[:,:,None]+np.arange(3))%58).reshape(2000,-1)[:,:58]].sum(1)/y
  row=dict(model=name,cagr=np.median(cg),dd=np.median(dd),p05=np.percentile(cg,5),p95=np.percentile(cg,95),beat=np.mean(cg>=allpaths[int(name.startswith('hold_'))]['cagr']),diff_log=dl.sum()/y,lo=np.percentile(boot,2.5),hi=np.percentile(boot,97.5))
  if name in modes:
   cov=J[name+'_coverage'].sum()
   row.update(coverage=cov/J.weight.sum(),absbeta=J[name+'_absbeta'].sum()/max(cov,1),absvol=J[name+'_absvol'].sum()/max(cov,1))
  stats.append(row)
 save(stats,'summary',m);save(allpaths,'paths',m);save(legs,'legs',m);save(J,'daily',m)
for m in ['USA','EU','TR']:run(m)
