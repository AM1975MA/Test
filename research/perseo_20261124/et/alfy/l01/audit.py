from models import FEATURES
from checks import *
def indip(z):
 # Recompute every prediction without using stored moments. Direct centering on eligible rows.
 h=z.H.iloc[0];s=z.sid.to_numpy();hist=z.period.eq('history').to_numpy()
 x=z[FEATURES].to_numpy();target=z.net.to_numpy()
 good=np.isfinite(target)&z.used.to_numpy()&hist
 w=1/np.maximum(np.bincount(s[good],minlength=s.max()+1)[s],1)
 out=np.zeros(3);count=0
 for t,g in z.groupby('sid'):
  m=good&(s+1+2*h<t)
  if np.unique(s[m]).size<20:
   assert g.A.isna().all();continue
  assert (s[m]+1+h).max()+h<t and g.A.notna().all()
  a=x[m];b=target[m];wt=w[m];count+=1
  mx=np.average(a,weights=wt,axis=0);my=np.average(b,weights=wt)
  centered=a-mx;scale=np.sqrt(np.average(centered**2,weights=wt,axis=0));scale[scale<=1.e-6]=1
  a=centered/scale;v=(g[FEATURES].to_numpy()-mx)/scale
  for j,(k,key) in enumerate([(6,'B'),(7,'G'),(8,'A')]):
   u=a[:,:k];coef=np.linalg.solve((u.T*wt)@u+np.eye(k)*20,(u.T*wt)@(b-my))
   pred=v[:,:k]@coef+my
   err=max(abs(pred-g[key].to_numpy()))
   out[j]=max(err,out[j]);assert err<.000005
 return count,max(out)
def ledger(t,z):
 # Independent share/cash replay from the archived entry and exit. Bps equal monetary units.
 names=['open_t1','open_end','cash','early','gross']
 side=['period']+D
 u=t.merge(z[side+['asset']+names],on=side+['asset'],validate='m:1',suffixes=('','_r'))
 sub=z[side+['asset']+names].rename(columns={s:s+'_old' for s in names}|{'asset':'asset0'})
 u=u.merge(sub,on=side+['asset0'],validate='m:1')
 assert len(u)==len(t) and not u.early.any() and not u.early0.any()
 u=u[u.net.notna()].copy()
 for f,key in [(1.,'net'),(.5,'half')]:
  qty=1000/u.open_t1_old
  sell=qty*f;cash=sell*u.open_t1_old*(1-u.flex0/20000)-1
  add=(cash-1)/(u.open_t1*(1+u.flex/20000))
  assert (add>0).all()
  # old cash distributions during the trade and liquidation of all surviving lines
  baseline=qty*(u.open_end_old*(1-u.flex0/20000)+u.cash_old)-1
  value=add*(u.open_end*(1-u.flex/20000)+u.cash_r)-1
  if f<1:value+=(qty-sell)*(u.open_end_old*(1-u.flex0/20000)+u.cash_old)-1
  np.testing.assert_allclose(value-baseline,u[key],atol=2e-7)
 return len(u)
def run():
 green()
 z=pd.read_parquet(P/'pairs.parquet')
 lab=pd.read_parquet(P/'labels.parquet')
 cash=pd.read_parquet(P/'payments.parquet')
 lab=lab.merge(cash,on=E,how='left',validate='1:1',suffixes=('','_history'))
 lab['cash']=lab.cash.where(lab.period!='history',lab.cash_history)
 t=pd.read_parquet(P/'choices.parquet')
 count=ledger(t,lab);results=[]
 for key,u in z.groupby(KEY):
  n,err=indip(u)
  results.append(dict(**dict(zip(KEY,key)),decisions=n,max_error=err))
 df=pd.DataFrame(results);df.to_csv(R/'audit.csv',index=False)
 print(df.to_string(index=False),len(t),count,flush=True)
 x=pd.read_parquet(P/'daily.parquet')
 assert len(x)==df.decisions.sum()
 # Conditional dependence on the last year, same dates and denominator as A-B.
 rows=[]
 for key,u in x[x.period.eq('history')].groupby(KEY):
  g=u[u.valid&u.A_net.notna()&u.B_net.notna()]
  for k,v in [('through_2025',g[g.date.dt.year<2026]),('2026',g[g.date.dt.year==2026]),('pre_2022',g[g.date.dt.year<2022]),('post_2024',g[g.date.dt.year>2024])]:
   rows.append(dict(**dict(zip(KEY,key)),period=k,**stats(v.A_net-v.B_net)))
 pd.DataFrame(rows).to_csv(R/'subperiods.csv',index=False)
 # Timing risk, figures from the same observation set. Missing values are never filled with zero.
 a=z[z.period.eq('history')&z.A.notna()].copy()
 x=a.groupby(D)
 a['cheap']=a.flex==x.flex.transform('min')
 u=a[a.cheap]
 counts=u.groupby(D).agg(tied=('asset','size'),at_floor=('flex','min'))
 counts['zero']=counts.at_floor.eq(0)
 counts['ties']=counts.tied>1
 counts.reset_index().groupby(KEY).agg(n=('sid','size'),zero=('zero','sum'),ties=('ties','sum')).to_csv(R/'spread_floor.csv')
 out={'rows':len(t),'reconciled':count,'unknown':len(t)-count,'dates':len(x),'decisions':int(df.decisions.sum()),'max_drift':float(df.max_error.max()),'exits':int(t.early.sum()+t.early0.sum())}
 (R/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':run()
