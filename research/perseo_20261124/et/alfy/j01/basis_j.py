from common_j import *
from confirm_j import verified
def check():
 verified()
 d=daily('USA');ix=pd.Index(d['names']);dt=pd.DatetimeIndex(d['dates'])
 daily_data={k:d[k] for k in ['high','low','close','open','volume']}
 us=pd.read_parquet(P/'USA.parquet')
 rows=[];items=[];closing=[]
 for name,s in pd.read_csv(R/'daily_sources.csv')[['file','sha256']].to_numpy():assert digest(C/name)==s
 for day in ['20260701','20260702']:
  ref=pd.read_csv(C/f'EQY_US_ALL_REF_MASTER_{day}.gz',sep='|',dtype=str,encoding='latin-1',keep_default_na=False)
  ref=ref[ref.Security_Type.eq('ETF')&ref.Test_Symbol_Flag.eq('N')]
  c=pd.read_csv(C/f'EQY_US_ARCA_SUM_CLOSE_{day}.txt',sep='|',encoding='latin-1',keep_default_na=False,names='asset id op hi lo cl change v dt bid bq ask aq tape'.split(),dtype={'asset':str,'id':str})
  v=pd.read_csv(C/f'EQY_US_ALL_SUM_DOLVOL_{day}.txt',sep='|',encoding='latin-1',usecols=[0,1,2,3],keep_default_na=False,header=None,names='asset trades shares dollars'.split(),dtype={'asset':str})
  a=c.merge(v,on='asset',how='left',validate='1:1')
  a['day']=pd.Timestamp(day).date().isoformat()
  a['same_day']=a.dt.eq(pd.Timestamp(day).strftime('%m/%d/%Y'))
  a['master']=a.asset.map(ref.set_index('Symbol').CUSIP).eq(a.id)
  a['regular']=a.same_day&(a.ask>a.bid)&(a.bid>0)&(a.bq>0)&(a.aq>0)
  a['venue']='ARCX-CLOSE';a['slot']='close';a['lag']=np.nan;a['outside']=np.nan
  closing.append(a)
  t=dt.get_loc(pd.Timestamp(day))
  hist=pd.DataFrame({k:b[t] for k,b in daily_data.items()},index=ix)
  r=us[us.date<pd.Timestamp(day)]
  r=r[r.sid==r.groupby(KEY).sid.transform('max')][KEY+['asset','original','date','momentum']]
  u=r.merge(a,on='asset',how='left',validate='m:1').join(hist,on='asset')
  u['day']=a.day.iloc[0];u['avg_px']=u.dollars/u.shares
  u['ratio']=u.avg_px/u.close;u['vol_ratio']=u.volume/u.shares;u['dollar_ratio']=u.volume*u.close/u.dollars
  u['large']=~u.ratio.between(.8,1.2)&u.ratio.notna()
  u['big_value']=~u.dollar_ratio.between(.8,1.2)&u.dollar_ratio.notna()
  u['split_basis']=u.ratio/u.asset.map({'QUAL':4,'ITA':3}).fillna(1)
  items.append(u)
  for key,w in u.groupby(KEY):
   for sample,z in [('all',w),('top10',w[w.original<=10]),('momentum',w[w.momentum<=10])]:
    rows.append(dict(**dict(zip(KEY,key)),day=a.day.iloc[0],sample=sample,n=len(z),master=z.master.eq(True).sum(),vol_obs=z.ratio.notna().sum(),
     stale=z.same_day.eq(False).sum(),closing=z.regular.eq(True).sum(),large_px=z.large.sum(),large_value=z.big_value.sum(),med_abs_value=(z.dollar_ratio-1).abs().median(),
     large_after_split=((~z.split_basis.between(.8,1.2))&z.split_basis.notna()).sum(),max_abs_value=(z.dollar_ratio-1).abs().max()))
 z=pd.concat(items,ignore_index=True)
 z[KEY+['day','asset','date','original','momentum','ratio','vol_ratio','dollar_ratio','large','big_value','master']].to_parquet(P/'basis.parquet',index=False)
 print(z[z.large|z.big_value].drop_duplicates(['asset','day'])[['day','asset','ratio','vol_ratio','dollar_ratio']].round(4).to_string(index=False))
 pd.DataFrame(rows).to_csv(R/'basis.csv',index=False)
 pd.concat(closing,ignore_index=True).to_parquet(C/'closing.parquet',index=False)
if __name__=='__main__':check()
