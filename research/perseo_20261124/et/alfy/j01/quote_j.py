from common_j import *
from confirm_j import verified
def us_venue(prefix,venue,src):
 cols='slot msg seq stamp asset symseq ask aq bid bq cond flag'.split()
 out=[];counts=[]
 for name,s in pd.read_csv(R/(src+'_sources.csv'))[['file','sha256']].to_numpy():assert digest(C/name)==s
 d=daily('USA');hi=d['high'];lo=d['low']
 for day in ['20260701','20260702']:
  ref=pd.read_csv(C/f'EQY_US_ALL_REF_MASTER_{day}.gz',sep='|',encoding='latin-1',dtype=str,keep_default_na=False)
  assert ref.Symbol.is_unique
  ref=ref[ref.Security_Type.eq('ETF')&ref.Test_Symbol_Flag.eq('N')]
  files=sorted(C.glob(f'EQY_US_TAQ_{prefix}_*{day}.gz.csv'))
  assert len(files)==(2 if prefix=='ARCA' else 6)
  row=[pd.read_csv(path,names=cols,keep_default_na=False,dtype={'asset':str}) for path in files]
  q=pd.concat(row,ignore_index=True)
  assert not q.duplicated(['asset','slot']).any() and q.msg.eq(140).all()
  q['day']=pd.Timestamp(day).date().isoformat()
  q['lag']=(pd.to_timedelta(q.slot+':00')-pd.to_timedelta(q.stamp)).dt.total_seconds()
  assert q.lag.min()>=0
  q['venue']=venue
  q['master']=q.asset.isin(ref.Symbol)
  q['regular']=q.cond.eq('R')&(q.bid>0)&(q.ask>q.bid)&(q.bq>0)&(q.aq>0)
  counts.append(dict(day=day,ticks=len(q),matched=q.master.sum(),regular=q.regular.sum(),stale=(q.lag>300).sum(),locked_cross=(q.ask<=q.bid).sum(),zero_side=((q.bid<=0)|(q.ask<=0)|(q.bq<=0)|(q.aq<=0)).sum()))
  t=pd.DatetimeIndex(d['dates']).get_loc(pd.Timestamp(day))
  ix=pd.Index(d['names']).get_indexer(q.asset)
  mid=.5*(q.bid+q.ask)
  q['outside']=np.where((ix>=0)&np.isfinite(hi[t,ix])&np.isfinite(lo[t,ix]),((mid<lo[t,ix]*.995)|(mid>hi[t,ix]*1.005)).astype(float),np.nan)
  adjusted=mid/q.asset.map({'QUAL':4,'ITA':3}).fillna(1)
  q['adjusted']=np.where(q.outside.notna(),((adjusted<lo[t,ix]*.995)|(adjusted>hi[t,ix]*1.005)).astype(float),np.nan)
  out.append(q)
 pd.DataFrame(counts).to_csv(R/(src+'_parse.csv'),index=False)
 return pd.concat(out,ignore_index=True)
def join():
 verified()
 us=[us_venue('ARCA','ARCX-BBO','us'),pd.read_parquet(C/'closing.parquet')]
 us.append(us_venue('TEXAS','TEXAS-BBO','texas'))
 usa=pd.concat(us,ignore_index=True)
 eu=pd.read_parquet(C/'eu.parquet')
 eu['master']=True;eu['regular']=True
 out=[]
 for m in MARKETS:
  q=usa if m=='USA' else eu
  a=pd.read_parquet(P/(m+'.parquet'))
  for (venue,day,slot),v in q.groupby(['venue','day','slot']):
   assert not v.asset.duplicated().any()
   r=a[a.date<pd.Timestamp(day)]
   r=r[r.sid==r.groupby(KEY).sid.transform('max')]
   u=r[KEY+['date','entry','asset','flex','original','momentum','floor','am','pm','asof_ok']].merge(v[['asset','lag','master','regular','bid','ask','bq','aq']+(['outside','adjusted'] if m=='USA' else [])],on='asset',how='left',validate='m:1')
   u['venue']=venue;u['day']=day;u['slot']=slot
   u['days']=(pd.Timestamp(day)-u.date).dt.days
   assert u.days.min()>0
   u['present']=u.master.notna()
   u['ok']=u.present&u.master.eq(True)&u.regular.eq(True)&(u.lag.between(0,300)|(venue=='ARCX-CLOSE'))
   u['depth']=(u.ask*u.aq>=1000)&(u.bid*u.bq>=1000)
   u['observed']=(2.e4*(u.ask-u.bid)/(u.ask+u.bid)).where(u.ok)
   u['external']=m!='USA'
   out.append(u.drop(columns=['bid','ask','bq','aq']))
 z=pd.concat(out,ignore_index=True)
 assert not z.duplicated(KEY+['asset','day','venue','slot']).any()
 z.to_parquet(P/'matched.parquet',index=False,compression='zstd')
def summarize():
 verified()
 z=pd.read_parquet(P/'matched.parquet')
 rows=[];missing=[];coverage=[]
 for key,u in z.groupby(KEY+['venue']):
  f=dict(zip(KEY+['venue'],key))
  for day,q in [('ALL',u),*u.groupby('day')]:
   for slot,h in [('ALL',q),*q.groupby('slot')]:
    for sample,v in [('all',h),('top10',h[h.original<=10]),('momentum',h[h.momentum<=10])]:
     if sample!='all' and day!='ALL':continue
     a=v[v.ok].groupby('asset')[['flex','observed','am','pm']].median()
     x=a.flex;y=a.observed
     b=x-y
     rho=x.corr(y,method='spearman') if x.nunique()>1 and y.nunique()>1 else np.nan
     rows.append(dict(**f,day=day,slot=slot,sample=sample,forecast=v.date.max(),days_min=v.days.min(),days_max=v.days.max(),eligible=v.asset.nunique(),
      obs=len(a),observations=int(v.ok.sum()),available=int(v.present.sum()),possible=len(v),fresh_60=(v.ok&(v.lag<=60)).sum(),both_1000=(v.ok&v.depth).sum(),
      outside=v.loc[v.ok,'outside'].sum(min_count=1),proxy=x.median(),observed=y.median(),mean_proxy=x.mean(),mean_observed=y.mean(),bias=b.median(),mae=b.abs().mean(),
      medae=b.abs().median(),over=(b>0).mean(),zero=x.eq(0).mean(),zero_observed=y[x==0].median() if x.eq(0).any() else np.nan,rho=rho,am=a.am.dropna().median(),pm=a.pm.dropna().median()))
  coverage.append(dict(**f,rows=len(u),absent=(~u.present).sum(),bad_master=(u.present&u.master.eq(False)).sum(),bad_book=(u.present&u.regular.eq(False)).sum(),stale=(u.present&(u.lag>300)).sum(),valid=u.ok.sum(),missing_id=(u.ok&~u.asof_ok).sum(),outside=u.loc[u.ok,'outside'].sum(min_count=1),adjusted=u.loc[u.ok,'adjusted'].sum(min_count=1),unknown_range=u.loc[u.ok,'outside'].isna().sum() if key[0]=='USA' else np.nan))
 pd.DataFrame(coverage).to_csv(R/'quote_audit.csv',index=False)
 o=pd.DataFrame(rows)
 o.to_csv(R/'quotes.csv',index=False)
 print(o[(o.H==5)&o['view'].eq('RESEARCH')&o.day.eq('ALL')&o.slot.eq('ALL')&o['sample'].eq('all')].round(4).to_string(index=False))
if __name__=='__main__':join();summarize()
