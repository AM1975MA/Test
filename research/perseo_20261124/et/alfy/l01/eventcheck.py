from checks import *
def archive():
 q=pd.read_parquet('../k01/private/secondary.parquet')
 q=q.loc[q.event_alert.eq(True),['asset','date','div','amount','payment']]
 q.to_parquet(P/'extra_alerts.parquet',index=False)
def run():
 green()
 q=pd.read_parquet(P/'extra_alerts.parquet')
 t=pd.read_parquet(P/'choices.parquet')
 w=t[(t.market=='USA')&(t.period=='extra')].copy()
 names=['policy','view','H','sid','entry','maturity']
 hits=[]
 for k in ['asset','asset0']:
  v=w[names+[k]].rename(columns={k:'asset'}).merge(q,on='asset')
  hits.append(v[(v.date>v.entry)&(v.date<=v.maturity)].assign(side=k))
 events=pd.concat(hits,ignore_index=True)
 events.to_parquet(P/'event_hits.parquet',index=False)
 f=pd.read_parquet(P/'labels.parquet').merge(pd.read_parquet(P/'payments.parquet'),on=E,how='left',validate='1:1',suffixes=('','_hist'))
 f['paid']=f.cash_hist.where(f.period=='history',f.cash)
 u=t.merge(f[E+['paid']],on=E,validate='m:1').merge(f[E+['paid']].rename(columns={'asset':'asset0','paid':'paid0'}),on=D+['asset0'],validate='m:1')
 u['with_cash']=u.paid.abs().gt(1e-10)|u.paid0.abs().gt(1e-10)
 u['either_flag']=u.flag|u.flag0
 v=u.groupby(KEY+['period']).agg(rows=('net','size'),known=('net','count'),with_cash=('with_cash','sum'),flagged=('either_flag','sum'),early=('early','sum'))
 v.loc[v.index.get_level_values('period')=='extra','flagged']=np.nan
 v.to_csv(R/'events.csv')
 print(len(events),len(q),v.sum(),events.asset.unique()[:10])
if __name__=='__main__':
 import sys
 if '--archive' in sys.argv:archive()
 run()
