"""Ex-post accounting of relative performance by year, theme and date."""
from core_i import *
def run():
 rows=[];date_rows=[];theme=[];items=[]
 for how,label in [('','USA'),('screen_','screen')]:
  a=pd.read_parquet(P/(label+'_scores.parquet'),columns=I+['date','used','asset','theme','gross','paid','spread_bps','original','momentum','holding_alert','alert','vrank','adv21'])
  a=a[(a.H==5)&a.used]
  a['suspect']=a.holding_alert|a.alert
  for v,q in a.groupby('view'):
   b=[]
   for model,sgn in [('original',1),('momentum',-1)]:
    z=q[q[model]<=10].copy()
    z['n']=z.groupby('sid').gross.transform('count')
    z['nc']=z.groupby('sid').paid.transform('count')
    z=z[(z.n==10)&(z.nc>=8)&z.paid.notna()].copy()
    z['signed']=sgn/z.nc
    z['model']=model
    b.append(z)
   both=set(b[0].sid)&set(b[1].sid)
   z=pd.concat(b)
   z=z[z.sid.isin(both)]
   z['pre']=z.signed*z.gross
   z['net']=z.signed*z.paid
   z['spread']=z.signed*z.spread_bps
   z['abs_weight']=z.signed.abs()
   z['pre_model']=z.pre.where(z.model.eq('original'),0.)
   z['pre_mom']=-z.pre.where(z.model.eq('momentum'),0.)
   z['year']=z.date.dt.year
   d=z.groupby(['sid','date','year'])[['pre','spread','net','pre_model','pre_mom','suspect']].sum().reset_index()
   d['case']='screen' if how else 'frozen'
   d['view']=v
   np.testing.assert_allclose(d.pre-d.spread,d.net,atol=1.e-9)
   date_rows.append(d)
   for yr,g in d.groupby('year'):
    f=dict(panel=g['case'].iloc[0],view=v,year=yr)
    rows.append(dict(**f,n=len(g),pre=g.pre.mean(),spread=g.spread.mean(),net=g.net.mean(),median=g.net.median(),
       without_worst3=g.nlargest(len(g)-3,'net').net.mean(),clean_n=int(g.suspect.eq(0).sum()),clean=g.loc[g.suspect.eq(0),'net'].mean(),hit=(g.net>0).mean()))
    p=z[z.year==yr]
    for k,out in [('theme',theme),('asset',items)]:
     a1=(p.groupby(k)[['pre','net','spread','signed','pre_model','pre_mom']].sum()/len(g)).reset_index()
     np.testing.assert_allclose(a1.net.sum(),g.net.mean(),atol=1.e-8)
     out.append(a1.assign(**f))
 pd.concat(date_rows,ignore_index=True).to_parquet(P/'us_weekly.parquet',index=False)
 pd.concat(items,ignore_index=True).to_parquet(P/'us_assets.parquet',index=False)
 pd.DataFrame(rows).to_csv(R/'us_breakdown.csv',index=False)
 details=pd.concat(theme,ignore_index=True)
 details[details.year.eq(2026)].to_csv(R/'us_2026.csv',index=False)
 dates=pd.concat(date_rows)
 dates[dates.year.eq(2026)].to_csv(R/'us_dates_2026.csv',index=False)
if __name__=='__main__':run()
