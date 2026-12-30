from common_k import *
from confirm_k import confirm
from extension_k import trailing,archive
from spread_k import estimate
def usa():
 cols='slot msg seq stamp asset symseq ask aq bid bq cond flag'.split()
 rows=[];log=[]
 for src,venue,channels in [('us','ARCA',2),('texas','TEXAS',6)]:
  files=pd.read_csv(J/'results'/(src+'_sources.csv'))
  for name,sha in files[['file','sha256']].to_numpy():
   assert digest(J/'cache'/name)==sha
  for day in ['20260701','20260702']:
   master=pd.read_csv(J/'cache'/f'EQY_US_ALL_REF_MASTER_{day}.gz',sep='|',encoding='latin-1',dtype=str,keep_default_na=False)
   sym=master.loc[master.Security_Type.eq('ETF')&master.Test_Symbol_Flag.eq('N'),'Symbol']
   paths=sorted(C.glob(f'EQY_US_TAQ_{venue}_BBO_*{day}.gz.csv'))
   assert len(paths)==channels
   q=pd.concat([pd.read_csv(x,names=cols,keep_default_na=False,dtype={'asset':str}) for x in paths],ignore_index=True)
   assert q.msg.eq(140).all() and not q.duplicated(['slot','asset']).any()
   q['day']=pd.Timestamp(day).date().isoformat()
   q['venue']=venue;q['lag']=(pd.to_timedelta(q.slot)-pd.to_timedelta(q.stamp)).dt.total_seconds()
   assert q.lag.min()>=0
   q['master']=q.asset.isin(sym)
   q['pre']=q.stamp.str[:8]<'09:30:00'
   q['book']=q.cond.eq('R')&(q.bid>0)&(q.ask>q.bid)&(q.bq>0)&(q.aq>0)
   q['ok']=q.master&~q.pre&q.book&q.lag.le(60)
   for time,v in q.groupby('slot'):
    log.append(dict(venue=venue,day=day,slot=time,messages=len(v),master=v.master.sum(),preopen=(v.master&v.pre).sum(),stale=(v.master&(v.lag>60)).sum(),bad_sides=(v.master&~v.book).sum(),valid=v.ok.sum()))
   rows.append(q[q.ok].copy())
 pd.DataFrame(log).to_csv(R/'us_books.csv',index=False)
 return pd.concat(rows,ignore_index=True)
def targets(m,p,day):
 d=pd.DatetimeIndex(p['dates']);t=d.searchsorted(pd.Timestamp(day))-1
 assert d[t]<pd.Timestamp(day) and (pd.Timestamp(day)-d[t]).days<=4
 # Cohort before clone removal is used to measure execution costs by instrument.
 mask=p['ready'][t]&(p['adv'][t]>=1e6)
 if m=='TR':mask&=p['tr']
 if m=='USA':
  drop=json.load(open(J/'results/gate01J.json'))['additional_quarantine_USA']
  mask&=~np.isin(p['names'],drop+['BTF','FRAK','FFR','WBND'])
 k=np.flatnonzero(mask)
 s=trailing(p,t,k)
 assert np.isfinite(s).all()
 sd=np.std(p['ret'][t-20:t+1,k],axis=0,ddof=1)
 r=np.mean(np.log(p['high'][t-20:t+1,k]/p['low'][t-20:t+1,k]),axis=0)
 return pd.DataFrame(dict(asset=p['names'][k],date=d[t],day=day,market=m,ar=s,adv=p['adv'][t,k],sd=sd,price=p['close'][t,k],daily_range=r))
def match(m,books,variant='repaired'):
 if m=='USA':
  old=archive(m);p={k:old[k] for k in ['dates','names','high','low','close','div','ret','adv','ready','clean','valid']}
  venues=['ARCA','TEXAS'];days=['2026-07-01','2026-07-02']
  slots=['09:30:00','09:30:10','09:30:30','09:31:00','09:32:00','09:35:00']
 else:
  p=dict(np.load(C/('EU_repaired.npz' if variant=='repaired' else 'EU_ext.npz')));venues=['XETA-CLOB','XETA-RETL','XGAT-OTHR'];days=['2026-12-29','2026-12-30']
  slots=[f'09:0{i}' for i in range(6)]
 # No pooling venues or mapping a missing side to zero.
 data=[];coverage=[]
 for day in days:
  a=targets(m,p,day if variant!='fixed' else '2026-12-17')
  a['day']=day
  for venue in venues:
   v=books[books.venue.eq(venue)&books.day.eq(day)].copy()
   assert not v.duplicated(['asset','slot']).any() and v.lag.between(0,60).all()
   v['spread']=20000*(v.ask-v.bid)/(v.ask+v.bid)
   v['depth']=(v.bid*v.bq>=1000)&(v.ask*v.aq>=1000)
   assert v.spread.gt(0).all()
   w=a.merge(v,on='asset',suffixes=('','_q'),validate='1:m')
   for slot in slots:
    h=w[w.slot==slot]
    coverage.append(dict(market=m,venue=venue,day=day,slot=slot,eligible=len(a),observed=len(h),depth=h.depth.sum(),median=h.spread.median(),age=h.lag.median()))
   g=w.groupby('asset').agg(measured=('spread','median'),ticks=('slot','size'),depth=('depth','sum'))
   z=a.merge(g,on='asset',how='left',validate='1:1');z['venue']=venue
   data.append(z)
 return pd.concat(data,ignore_index=True),pd.DataFrame(coverage)
def run(markets):
 confirm()
 if 'USA' in markets:
  b=usa();z,u=match('USA',b);z.to_parquet(P/'USA_match.parquet',index=False);u.to_csv(R/'USA_coverage.csv',index=False)
 if 'EU' in markets:
  b=pd.read_parquet(C/'eu.parquet')
  for m in ['TR','EU']:
   for variant,prefix in [('raw','raw_'),('fixed','fixed_'),('repaired','')]:
    z,u=match(m,b,variant);z.to_parquet(P/(prefix+m+'_match.parquet'),index=False);u.to_csv(R/(prefix+m+'_coverage.csv'),index=False)
  estimate(pd.concat([pd.read_parquet(P/('fixed_'+m+'_match.parquet')) for m in ['TR','EU']],ignore_index=True),'fixed_')
 if 'fit' in markets:estimate(pd.concat([pd.read_parquet(P/(m+'_match.parquet')) for m in MARKETS],ignore_index=True))
if __name__=='__main__':
 import sys
 run(sys.argv[1:])
