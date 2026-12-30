from core_i import *
def bar_matrix(us,names,d,prices):
 out=np.full((len(d),len(names)),np.nan)
 if not us:return out
 z=pd.read_parquet(P/'usa_minute.parquet')
 assert not z.duplicated(['ticker','date','time']).any()
 local=z.timestamp.dt.tz_convert('America/New_York')
 assert (local.dt.hour*100+local.dt.minute==z.time).all()
 assert (local.dt.tz_localize(None).dt.normalize()==z.date).all()
 q=z.pivot(index=['ticker','date'],columns='time',values=['open','close','volume'])
 a=pd.DataFrame(dict(begin=q['open',930],last=q['close',1559],mid=q['open',1530],vol=q['volume',1530])).reset_index()
 i=d.get_indexer(a.date);j=names.get_indexer(a.ticker)
 assert (i>=0).all() and (j>=0).all()
 a['open_day']=prices['open'][i,j];a['close_day']=prices['close'][i,j]
 with np.errstate(divide='ignore',invalid='ignore'):
  a['verify_open']=np.abs(a.begin/a.open_day-1)<=.005
  a['verify_close']=np.abs(a['last']/a.close_day-1)<=.005
 a['within']=a.mid.between(prices['low'][i,j]*.9999,prices['high'][i,j]*1.0001)
 a['verified']=a.verify_open&a.verify_close&a.within&(a.vol>0)&prices['valid'][i,j]
 a.to_parquet(P/'bar_audit.parquet',index=False)
 a.groupby('ticker').agg(days=('date','size'),at_1530=('mid','count'),verified=('verified','sum'),first=('date','min'),last=('date','max')).to_csv(R/'minute_coverage.csv')
 out[i,j]=a.mid.where(a.verified)
 return out
def process(m,screen=False):
 ready()
 us=m=='USA'
 z=pd.read_parquet(P/(('screen' if screen else m)+'_named.parquet'))
 base=Path('cache/rebuild')
 data=np.load(base/(('USA' if us else 'EU')+'_daily.npz'))
 d=pd.DatetimeIndex(data['dates']);names=pd.Index(data['names'])
 price={k:data[k] for k in ['open','high','low','close','adv','ret','div','valid','volume','clean','bad','ready','stress']}
 # G2 restored only the open for labels. Restore the matching archived OHLC
 # units for *exit and gap diagnostics only*. Do not touch selection inputs.
 if us:
  b=pd.read_csv(base/'price_basis.csv',parse_dates=['date'])
  b=b[b.unit>1]
  assert len(b)==6
  ix=d.get_indexer(b.date);jx=names.get_indexer(b.ticker)
  assert (ix>=0).all() and (jx>=0).all()
  np.testing.assert_allclose(price['open'][ix,jx],b.open)
  assert not price['ready'][ix,jx].any()
  for k in ['high','low','close']:
   np.testing.assert_allclose(price[k][ix,jx],b[k]*b.unit,rtol=.002)
   price[k][ix,jx]=b[k]
  b.to_csv(R/'units_exit.csv',index=False)
 mi=bar_matrix(us,names,d,price)
 a=pd.read_parquet((Path('cache/screen') if screen else G/'private/1000000')/(m+'_outcomes.parquet'))
 a.asset=a.asset.astype(str)
 assert not a.approved_for_model.any()
 z=z.merge(a[['sid','asset','view','H','entry','exit','early','maturity','fwd']],on=['sid','asset','view','H'],how='left',validate='1:1',suffixes=['','_y'])
 assert np.allclose(z.fwd,z.fwd_y,equal_nan=True)
 i=z.sid.to_numpy();j=names.get_indexer(z.asset);h=z.H.to_numpy();start=i+1;end=start+h
 assert (j>=0).all() and (d[i]==z.date).all() and (d[start]==z.entry).all() and (d[end]==z.maturity).all()
 assert (z.entry>z.date).all() and (z.exit<=z.maturity).all()
 assert price['ready'][i,j].all() and price['stress'][i[z['view']=='STRESS'],j[z['view']=='STRESS']].all()
 assert np.allclose(price['adv'][i,j],z.adv21) and z.adv21.ge(1e6).all()
 # Recalculate ADV from exactly 21 consecutive raw daily observations. No forward backfill.
 adv=np.zeros(len(z))
 for lag in range(21):
  adv+=price['volume'][i-lag,j]*price['close'][i-lag,j]/21
 assert np.allclose(adv,z.adv21,rtol=1.e-7) and adv.min()>=1.e6
 z['adv_diff']=abs(adv/z.adv21-1)
 z['open_t1']=price['open'][start,j];z['open_end']=price['open'][end,j]
 z['close_t1']=price['close'][start,j];z['close_end']=price['close'][end,j]
 z['mid_t1']=mi[start,j];z['mid_end']=mi[end,j]
 z['gross']=z.fwd*1e4
 obs=z.fwd.notna()&~z.early
 cash=np.zeros(len(z));gaps=np.zeros(len(z));bad=np.zeros(len(z),bool)
 for l in range(22):
  t=start+l;use=(l<=h)&(t<len(d))
  q=t[use];k=j[use]
  if l:cash[use]+=price['div'][q,k]
  gaps[use]=np.maximum(gaps[use],np.abs(price['open'][q,k]/price['close'][q-1,k]-1))
  bad[use]|=price['bad'][q,k]
 z['holding_alert']=bad
 z['gap_max']=gaps
 z['cash']=np.where(obs,cash,np.nan)
 assert np.allclose((z.open_end+z.cash)[obs]/z.open_t1[obs]-1,z.fwd[obs],atol=1e-10)
 red=z.loc[obs&~z.gap_max.le(.5),['asset','date','entry','exit','gap_max','gross','holding_alert','H','view']]
 print('gap anomalies',m,len(red),red.head(6).to_string(index=False),flush=True)
 assert red.empty
 z['close_bp']=((z.close_end+z.cash)/z.close_t1-1)*1e4
 z['mid_bp']=((z.mid_end+z.cash)/z.mid_t1-1)*1e4
 z['day_entry']=(z.close_t1/z.open_t1-1)*1e4
 z['day_exit']=(z.close_end/z.open_end-1)*1e4
 # The paired bar and coverage flags never enter the ranking.
 z['cost']=z.spread_bps+20
 z['paid']=z.gross-z.cost
 z['alert']=z.gap_max.gt(.18)&z.fwd.notna()
 z['asof_ok']=~z.stale & ~z.disagree & ~z.risk
 if not us:
  w=pd.read_parquet(H1/'private/ixlm.parquet')
  w['month']=w.period_end.dt.to_period('M').dt.to_timestamp('M')
  z['month']=z.origin
  z=z.merge(w[['asset','month','am','pm','explicit']],on=['month','asset'],how='left',validate='m:1')
  assert (z.date-z.month).dt.days.between(32,100).all()
 else:
  z['am']=z['pm']=np.nan;z['explicit']=False
 # Group on scheduled sections only. Use no future observations in clustering or ranking.
 o=[]
 for (v,t),q in z.groupby(['view','sid'],sort=True):
  a=q.drop_duplicates('asset')
  ix=names.get_indexer(a.asset)
  b=price['ret'][t-62:t+1,ix]
  assert np.isfinite(b).all()
  cl=clusters(b)
  a=a[['asset','sid','view']].copy()
  a['cluster_id']=cl
  if t%47==0:
   np.testing.assert_array_equal(cl,clusters(price['ret'][:t+1,ix][-63:]))
  o.append(a)
 z=z.merge(pd.concat(o),on=['asset','view','sid'],validate='m:1',how='left')
 out=[]
 for key,q in z.groupby(['view','H','sid'],sort=True):
  o=order(*[q[k].to_numpy() for k in ['mix_resid','sector','sd21','cluster_id','mom63']])
  score=scores(*[q[k].to_numpy() for k in ['mix_resid','sector','sd21','cluster_id']])
  score={'signal_'+k:r for k,r in score.items()}
  out.append(pd.DataFrame(dict(**o,**score),index=q.index))
 z=z.rename(columns={'sector':'theme'})
 z=pd.concat([z,pd.concat(out).sort_index()],axis=1)
 assert z.original.ge(1).all()
 g=z.groupby(['view','H','sid'])
 z['pool']=g.gross.transform('mean')
 z['pool_close']=g.close_bp.transform('mean')
 z['breadth']=g.asset.transform('size')
 z['vrank']=g.sd21.rank(pct=True)
 z['decile']=np.minimum(10,1+((z.original-1)*10//z.breadth))
 z['within_vol']=pd.cut(z.vrank,[0,.2,.4,.6,.8,1],labels=False)
 z['gross_edge']=z.gross-z.pool
 z['net_edge']=z.paid-z.pool
 z.drop(columns=['fwd_y','adv21_feature']).to_parquet(P/(('screen' if screen else m)+'_scores.parquet'),index=False,compression='zstd')
 if screen:return z
 # Independent comparison to original G2 ranking and H1 selected ten, including missing outcomes.
 b=pd.read_parquet(H1/'private/tickets.parquet')
 b=b[(b.market==m)&(b.adv==1000000)&b.model]
 y=z[z.original<=10]
 assert len(y)==len(b)
 c=y.drop(columns=['fwd_y']).merge(b,on=['view','H','sid','asset'],validate='1:1')
 assert len(c)==len(y)
 for field in ['fwd','spread_bps','mix_resid','sd21']:np.testing.assert_allclose(c[field+'_x'],c[field+'_y'],equal_nan=True)
 print(m,len(z),len(c),'closes',z.close_bp.count(),'minutes',z.mid_bp.count(),flush=True)
if __name__=='__main__':
 import sys
 for market in sys.argv[1:] or M:process(market)
