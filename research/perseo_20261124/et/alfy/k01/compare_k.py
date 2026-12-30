from common_k import *
from confirm_k import confirm
def reader(stem):
 return pd.concat([pd.DataFrame(json.loads(f.read_bytes())['rows']) for f in sorted(C.glob(stem+'*.json'))],ignore_index=True).rename(columns={'act_symbol':'asset','ex_date':'date'})
def main():
 confirm()
 z=np.load(P/'USA_append.npz')
 d=pd.DatetimeIndex(z['dates']);a=z['names']
 prices=reader('px')
 ix=pd.MultiIndex.from_product([d,a],names=['date','asset'])
 w=pd.DataFrame({k:z[k].ravel() for k in ['open','div','volume','clean']},index=ix).reset_index()
 x=reader('pay')
 for f in [prices,x]:f['date']=pd.to_datetime(f.date)
 x['amount']=pd.to_numeric(x.amount)
 x=x.groupby(['date','asset'],as_index=False).amount.sum()
 prices=prices[['asset','date','open','volume']].rename(columns={'open':'reference','volume':'size_ref'})
 prices['reference']=pd.to_numeric(prices.reference);prices['size_ref']=pd.to_numeric(prices.size_ref)
 accepted=pd.read_parquet(P/'USA_source.parquet').query("state=='ok'").asset
 q=w[w.asset.isin(accepted)].merge(prices,on=['date','asset'],how='left',validate='1:1').merge(x,on=['date','asset'],how='left',validate='1:1')
 q['error']=(q.open/q.reference-1).abs()
 q['vol_err']=(q.volume/q.size_ref-1).abs()
 q['payment']=q['div'].gt(0)|q.amount.notna()
 q['pay_err']=q['div'].fillna(0).sub(q.amount.fillna(0)).abs().where(q.payment)
 q['event_alert']=q.payment&(q.pay_err>.001)
 q.to_parquet(P/'secondary.parquet',index=False)
 dates=pd.read_parquet(P/'USA_new.parquet')
 ds=pd.Index(pd.concat([dates.entry,dates.exit]).unique())
 u=q[q.date.isin(ds)]
 log=[dict(sample='universe',expected=len(u),n=u.error.count(),median_bps=u.error.median()*1e4,over_50bp=u.error.gt(.005).sum(),over_100bp=u.error.gt(.01).sum(),volume_25pct=u.vol_err.gt(.25).sum(),pay=q.payment.sum(),cash_alert=q.event_alert.sum())]
 t=pd.read_parquet(P/'new_tickets.parquet').query("market=='USA'")
 for (v,h,k),s in t.groupby(['view','H','method']):
  y=pd.concat([s[['asset',n]].rename(columns={n:'date'}) for n in ['entry','exit']]).drop_duplicates().merge(u,on=['asset','date'],how='left',validate='1:1')
  r=s[['asset','entry','exit']].merge(q[q.payment],on='asset');r=r[(r.date>r.entry)&(r.date<=r.exit)]
  log.append(dict(sample=f'{v}_{h}_{k}',expected=len(y),n=y.error.count(),median_bps=y.error.median()*1.e4,over_50bp=y.error.gt(.005).sum(),over_100bp=y.error.gt(.01).sum(),volume_25pct=y.vol_err.gt(.25).sum(),pay=len(r),cash_alert=r.event_alert.sum()))
 out=pd.DataFrame(log)
 out.to_csv(R/'second_source.csv',index=False)
 print(out.head(7).to_string(index=False))
 print(q[q.event_alert].iloc[:10][['asset','date','div','amount']].to_string(index=False))
 print('bad opens',u[u.error.gt(.005)][['asset','date','open','reference']].head().to_string(index=False))
if __name__=='__main__':main()
