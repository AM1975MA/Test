"""Separate sensitivity only. No revisions of predictions or entry and exit prices."""
from extension_k import roll
from evaluate_k import *
GAP=pd.Timestamp('2026-12-18')
def aggregate(p):
 d=pd.DatetimeIndex(p['dates']);t=d.get_loc(GAP)
 table=pd.read_parquet(P/'EU_source.parquet')
 files=pd.read_csv(P/'quarter_manifest.csv').set_index('symbol')
 records=[]
 for asset,symbol in table[table.state=='ok'][['asset','symbol']].to_numpy():
  j=pd.Index(p['names']).get_loc(asset)
  path=C/'quarter'/(symbol+'.json')
  assert files.loc[symbol,'sha256']==digest(path)
  q=json.loads(path.read_bytes())['chart']['result'][0]
  meta=q['meta']
  assert meta['instrumentType']=='ETF' and meta['exchangeTimezoneName']=='Europe/Berlin' and meta['currency']=='EUR' and meta['symbol']==symbol and meta['exchangeName']=='GER'
  dates=pd.to_datetime(q['timestamp'],unit='s',utc=True).tz_convert('Europe/Berlin').tz_localize(None)
  bars=pd.DataFrame(q['indicators']['quote'][0],index=dates)
  assert bars.index.is_unique and bars.index.is_monotonic_increasing
  x=bars[dates.normalize()==GAP]
  exact=x.index.equals(pd.date_range(GAP+pd.Timedelta(hours=9),periods=34,freq='15min'))
  h,l,o,c,v=(x[k].to_numpy() for k in ['high','low','open','close','volume'])
  quality=bool(exact and (np.isfinite(h+l+o+c+v)&(l>0)&(l<=np.minimum(o,c))&(h>=np.maximum(o,c))&(v>=0)).all() and v.sum()>0)
  event=False
  for kind,events in q.get('events',{}).items():
   for e in events.values():
    dt=pd.Timestamp(e['date'],unit='s',tz='UTC').tz_convert('Europe/Berlin').tz_localize(None).normalize()
    event|=kind=='splits' or kind not in ['dividends','capitalGains'] or (dt==GAP and abs(e.get('amount',0)-p['div'][t,j])>1.e-6)
  ix=np.arange(t-3,t)
  u=bars.open.reindex(d[ix]+pd.Timedelta(hours=9)).to_numpy()
  w=bars.close.reindex(d[ix]+pd.Timedelta(hours=17,minutes=15)).to_numpy()
  err=np.maximum(abs(u/p['open'][ix,j]-1),abs(w/p['close'][ix,j]-1))
  count=int((err<=.01).sum())
  missing=not np.isfinite(p['open'][t,j])
  valid=missing and quality and not event and count>=2 and np.isfinite(p['div'][t,j])
  records.append(dict(asset=asset,j=j,symbol=symbol,original_missing=missing,slots=len(x),quality=quality,events=event,prior=count,e15=err[0],e16=err[1],e17=err[2],accepted=valid,open=o[0] if exact else None,high=h.max() if exact else None,low=l.min() if exact else None,close=c[-1] if exact else None,volume=v.sum()))
 q=pd.DataFrame(records)
 q.to_parquet(P/'intraday18.parquet',index=False)
 print(q.groupby(['original_missing','quality','events','prior','accepted']).size())
def patch(p):
 d=pd.DatetimeIndex(p['dates']);t=d.get_loc(GAP)
 z=pd.read_parquet(P/'intraday18.parquet');x=z[z.accepted];j=x.j.to_numpy()
 assert np.array_equal(p['names'][j],x.asset) and np.isnan(p['open'][t,j]).all()
 for k in ['open','high','low','close','volume']:p[k][t,j]=x[k]
 p['valid'][t,j]=True
 for s in [t,t+1]:
  v=(p['close'][s,j]+p['div'][s,j])/p['close'][s-1,j]-1
  assert p['valid'][s,j].all() or s==t+1
  assert pd.read_csv(R/'EU_bridge.csv').set_index('date').loc[str(d[s].date()),'split']==0
  ok=np.isfinite(v)&(np.abs(v)<.25)&p['valid'][s,j]
  p['ret'][s,j]=np.where(ok,v,np.nan);p['clean'][s,j]=ok
 a=roll(np.where(p['valid'],p['close']*p['volume'],np.nan),21)
 ok=(a>=1e6)&np.isfinite(roll(p['ret'],252))&(roll(p['ret'],21,'std')>0)
 p['ready'][t:,j]=ok[t:,j];p['adv'][t:,j]=a[t:,j]
 tab=pd.read_parquet(P/'EU_source.parquet').set_index('asset')
 p['stress'][t:,j]=ok[t:,j]&p['stress'][int(p['base'])-1,j]&tab.loc[x.asset,'strict'].to_numpy(bool)
 np.savez_compressed(C/'EU_repaired.npz',**p)
def sensitivity(p):
 blocks=[pd.read_parquet(P/'USA_new.parquet')]
 for m in ['EU','TR']:
  w=pd.read_parquet(P/f'{m}_new.parquet')
  assert w.date.max()<GAP and not ((w.entry==GAP)|(w.exit==GAP)).any()
  j=pd.Index(p['names']).get_indexer(w.asset)
  u=w.sid.to_numpy()+1;b=u+w.H.to_numpy()
  bad=np.vstack([np.zeros((1,len(p['names']))),(~p['clean']).cumsum(0)])
  ok=(bad[b+1,j]-bad[u,j])==0
  add=ok&w.gross.isna()
  assert (w.loc[add,'entry']<GAP).all() and (w.loc[add,'exit']>GAP).all()
  w.loc[add,'gross']=((w.open_end+w.cash)/w.open_t1-1).loc[add]*10000.
  w['used']=(w.groupby(I).gross.transform('count')>=10)&(w.gross.notna().groupby([w[k] for k in I]).transform('mean')>=.8)
  w.to_parquet(P/f'{m}_repaired.parquet',index=False)
  print(m,int(add.sum()))
  blocks.append(w)
 evaluate(pd.concat(blocks,ignore_index=True),'repaired')
if __name__=='__main__':
 confirm()
 p=dict(np.load(C/'EU_ext.npz'))
 aggregate(p);patch(p);sensitivity(p)
