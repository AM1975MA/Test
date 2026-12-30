from confirm_j import verified
from common_j import *
def run():
 verified()
 rows=[]
 for m in MARKETS:
  a=fetch_panel(m)
  us=m=='USA'
  d=daily(m)
  dates=pd.DatetimeIndex(d['dates'])
  names=pd.Index(d['names'])
  ix=names.get_indexer(a.asset)
  assert (ix>=0).all() and (dates[a.sid]==a.date).all() and (dates[a.sid+1]==a.entry).all() and (dates[a.sid+1+a.H]==a.maturity).all()
  assert not a.asset.isin('BTF WBND FFR FRAK'.split()).any()
  if us:
   assert not a.asset.isin(pd.read_csv(ROOT/'results/review.csv').asset).any()
  data={k:d[k] for k in ['high','low','close','volume','clean','valid','div','ready','stress']}
  assert data['ready'][a.sid,ix].all()
  sub=a['view'].eq('STRESS')
  assert data['stress'][a.sid[sub],ix[sub.to_numpy()]].all()
  chunks=[]
  for start in range(0,len(a),20000):
   u=a.iloc[start:start+20000];i=u.sid.to_numpy()[:,None]-np.arange(43);j=ix[start:start+len(u),None]
   assert i.min()>=0 and np.all(i[:,0]==u.sid)
   def val(k):return data[k][i,j]
   c=val('close');g=val('valid')&val('clean');pay=val('div')!=0
   current=(c[:,:21]*val('volume')[:,:21]).mean(1)
   np.testing.assert_allclose(current,u.adv21,rtol=1.e-7)
   assert current.min()>=1.e6
   s,ok=raw_pairs(c,val('high'),val('low'),g,pay)
   orig=np.where(ok[:,:21].all(1),np.sqrt(np.maximum(0,s[:,:21].mean(1)))*1.e4,np.nan)
   np.testing.assert_allclose(orig,u.spread_bps,equal_nan=True,atol=.0001)
   cost,span,n,raw=spread(s,ok)
   known=np.isfinite(orig)
   np.testing.assert_allclose(orig[known],cost[known],atol=.0001)
   # Independent chronological check on all dates by summing the last 21 usable terms per asset.
   for r in range(0,len(u),137):
    q=i[r,0];k=j[r,0]
    hist={l:t[:q+1,k] for l,t in data.items()}
    plain=[]
    for day in range(q,q-42,-1):
     if hist['valid'][day] and hist['clean'][day] and hist['valid'][day-1] and hist['clean'][day-1] and hist['div'][day]==0:
      high,low,c1=hist['high'],hist['low'],hist['close']
      plain.append(4*np.log(c1[day-1]/np.sqrt(high[day-1]*low[day-1]))*np.log(c1[day-1]/np.sqrt(high[day]*low[day])))
      if len(plain)==21:break
    assert len(plain)==n[r]
    if n[r]==21:np.testing.assert_allclose(raw[r],np.mean(plain),atol=1.e-13)
   extra=pd.DataFrame(dict(flex=cost,span=span,pair_count=n,cash_flag=pay[:,:21].any(1),floor=raw<0))
   chunks.append(extra)
  a=pd.concat([a.reset_index(drop=True),pd.concat(chunks,ignore_index=True)],axis=1)
  a['prior_missing']=a.spread_bps.isna()
  if not us:
   x=pd.read_parquet('../h01/private/ixlm.parquet')
   x['release']=x.period_end.dt.to_period('M').dt.to_timestamp('M')+pd.Timedelta(days=32)
   z=pd.DataFrame(dict(date=np.sort(a.date.unique())))
   calendar=pd.read_csv('../h01/results/ixlm_source.csv')
   pub=pd.DataFrame(dict(release=pd.to_datetime(calendar.period_end.astype(str)).dt.to_period('M').dt.to_timestamp('M')+pd.Timedelta(days=32)))
   z=pd.merge_asof(z,pub.sort_values('release'),on=None,left_on='date',right_on='release',direction='backward')
   a=a.merge(z,on='date',how='left',validate='m:1').merge(x[['release','asset','am','pm','explicit']],on=['release','asset'],how='left',validate='m:1')
   assert (a.date-a.release).dt.days.between(0,68).all()
  else:a['am']=a['pm']=np.nan;a['explicit']=False
  for key,w in a.groupby(KEY):
   for sample,mask in [('universe',np.ones(len(w),bool)),('top10',w.original<=10),('momentum',w.momentum<=10)]:
    q=w[mask]
    rows.append(dict(**dict(zip(KEY,key)),sample=sample,n=len(q),dates=q.sid.nunique(),assets=q.asset.nunique(),
      min_adv=q.adv21.min(),missing_return=q.gross.isna().sum(),missing21=q.prior_missing.sum(),cash21=q.cash_flag.sum(),
      lost_other=(q.prior_missing&~q.cash_flag).sum(),extended_missing=q.flex.isna().sum(),max_window=q.span.max(),
      mean_spread=q.flex.mean(),floor=q.floor.mean(),early=q.early.sum(),unverified_name=(~q.asof_ok).sum()))
  a.to_parquet(P/(m+'.parquet'),compression='zstd',index=False)
  print(m,len(a),a.prior_missing.sum(),a.flex.isna().sum(),flush=True)
 pd.DataFrame(rows).to_csv(R/'coverage.csv',index=False)
if __name__=='__main__':run()
