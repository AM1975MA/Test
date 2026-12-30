from core_i import *
from screen_i import EXTRA,RISK_GROUPS
def investigate(screen=False):
 a=[];b=[];c=[];issues=[];gap=[];reg=[]
 for market in (['screen'] if screen else M):
  z=pd.read_parquet(P/(market+'_scores.parquet'))
  cut=z.asset.isin(EXTRA)
  if market=='USA':
   for k,h in RISK_GROUPS.items():
    for ticker in h:
     w=z[z.asset==ticker]
     issues.append(dict(group=k,asset=ticker,oos_rows=len(w),first=w.date.min(),last=w.date.max(),n_top=int((w.original<=10).sum()),n_weekly_R=int(((w.original<=10)&w.used&w.H.eq(5)&w['view'].eq('RESEARCH')).sum())))
   pd.DataFrame(issues).to_csv(R/'review.csv',index=False)
  if screen:assert not cut.any()
  if market in ['EU','TR']:assert not cut.any()
  for key,u in z.groupby(KEY):
   f=dict(zip(KEY,key));v=u[u.used].copy()
   v['top']=v.original<=10
   v['dirty']=v.holding_alert|v.alert
   v['overlay']=v.asset.isin(EXTRA)
   v['liquid']=v.adv21>=1e7
   v['basis']=v.asset.isin(['CARY','AOHY','MBS'])&v.exit.ge('2026-10-12')
   v['unmapped']=~v.asof_ok
   v['extreme']=v.gap_max.gt(.18)&v.gross.notna()
   v['dec_vol']=np.ceil(10*v.vrank).astype(int)
   v['comparison']=v.gross.where(~v.top)
   v['comp_net']=v.paid.where(~v.top)
   v['peer_g']=v.groupby(['sid','dec_vol']).comparison.transform('mean')
   v['peer_n']=v.groupby(['sid','dec_vol']).comp_net.transform('mean')
   v['match']=v.gross-v.peer_g;v['match_net']=v.paid-v.peer_n
   gap.append(v[v.extreme][I+['date','entry','exit','asset','original','gross','gap_max','cash','holding_alert']])
   t=v[v.top].copy()
   t['prev']=t.groupby('asset').sid.diff().eq(key[2])
   # Use the exact preceding scheduled date, not the last with known outcomes.
   t=t.sort_values(['sid','asset'])
   t['prev']=t.groupby('asset').sid.diff().eq(key[2])
   t['sig_cost']=t.spread_bps/2+10
   t['rank_cost']=t.cost.where(~t.prev,0)
   s=t.groupby('sid').agg(date=('date','first'),n=('gross','count'),cnt=('paid','count'),edge=('gross_edge','mean'),net=('net_edge','mean'),avg=('paid','mean'),base=('pool','first'),spread=('spread_bps','mean'),stay=('prev','sum'),vir=('rank_cost','mean'),risk=('overlay','sum'),price=('dirty','sum'),unknown=('unmapped','sum'),outlier=('extreme','sum'),basis=('basis','sum'),match=('match','mean'),mg=('match','count'),match_net=('match_net','mean'),mn=('match_net','count'),floor=('negative_estimate','sum'))
   v['missing']=v.gross.isna()
   s['pool_missing']=v.groupby('sid').missing.mean()
   s['pool_price']=v.groupby('sid').extreme.sum()
   s['pool_coverage']=v.groupby('sid').paid.count()/v.groupby('sid').size()
   s['consec']=s.index.to_series().diff().eq(key[2])
   full=s.n.eq(10);ok=full&s.cnt.ge(8)
   u0=s[ok]
   r=s[s.consec]
   r1=r[r.cnt.eq(10)&r.n.eq(10)]
   signal=t[t.sid.isin(u0.index)&t.paid.notna()].copy()
   w=signal.groupby('sid').asset.transform('size')
   signal['weighted']=signal.gross_edge/w
   inst=signal.groupby('asset').weighted.sum()/len(u0)
   rem=signal[~signal.asset.isin(inst.nlargest(3).index)]
   r0=s[full&s.mg.eq(10)]
   r2=s[ok&s.mn.ge(8)]
   a.append(dict(**f,transitions=len(r),stay=r.stay.mean(),rotation=1-r.stay.mean()/10,all_cost=len(r1),repeat_proxy=r1.vir.mean(),
      gross_costed=u0.avg.mean()+u0.spread.mean()+20,net_absolute=u0.avg.mean(),universe_cost_dates=u0.base.mean(),
      spread=u0.spread.mean(),med_spread=signal.spread_bps.median(),p90_spread=signal.spread_bps.quantile(.9),zero=(signal.spread_bps==0).mean(),
      break_even_spread=u0.net.mean()+u0.spread.mean(),break_even_share=(u0.net.mean()+u0.spread.mean()+20)/(u0.spread.mean()+20),
      match_n=len(r0),match=r0.match.mean(),match_t=stat(r0.match)['t'],match_net_n=len(r2),match_net=r2.match_net.mean(),
      largest3=' '.join(inst.nlargest(3).index),largest3_contribution=inst.nlargest(3).sum(),without3_names=rem.groupby('sid').net_edge.mean().mean(),
      names_affected=(s.risk>0).sum(),overlay_tickets=s.risk.sum(),pool_overlay=v.overlay.sum(),information_excluded=(~ok&full).sum(),
      same_million=(signal.spread_bps>0).mean(),high_adv=t.liquid.mean(),spread_vol=rankic(signal.spread_bps,signal.sd21),spread_adv=rankic(signal.spread_bps,signal.adv21)))
   for label,flag in dict(all=full,cost80=ok,missed=full&~ok,cost100=full&s.cnt.eq(10),ex_risk=full&s.risk.eq(0),ex_unknown=full&s.unknown.eq(0),ex_feed=full&s.price.eq(0),ex_all=full&(s.risk+s.price+s.unknown).eq(0),ex_gap=full&s.pool_price.eq(0),ex_missing=full&s.pool_missing.eq(0),pre2026=full&s.date.dt.year.lt(2026),ex_oct26=full&s.date.lt('2026-10-01')).items():
    g=s[flag];q=s[flag&ok]
    b.append(dict(**f,sample=label,n=len(g),gross=g.edge.mean(),cost_n=len(q),net=q.net.mean(),fee=q.spread.mean(),hit=(q.net>0).mean() if len(q) else np.nan))
   for fee in [0,5,10]:
    for mult in [1,2,3]:
     c.append(dict(**f,fee_per_side=fee,scale=mult,n=len(u0),net=(u0.net+20+u0.spread-mult*(u0.spread+2*fee)).mean()))
   for year,g in s.groupby(s.date.dt.year):
    w=g[g.cnt.ge(8)&g.n.eq(10)]
    reg.append(dict(**f,year=year,n=len(g),covered=len(w),pool_missing=g.pool_missing.mean(),coverage=g.pool_coverage.mean(),spread=w.spread.mean(),pre=w.net.mean()+w.spread.mean()+20,net=w.net.mean(),ex_top_flags=w.loc[w.price.eq(0),'net'].mean()))
 prefix='screen_' if screen else ''
 for name,o in zip(['details','sensitivity','fees','periods'],[a,b,c,reg]):
  pd.DataFrame(o).to_csv(R/(prefix+name+'.csv'),index=False)
 pd.concat(gap).to_csv(R/(prefix+'gaps.csv'),index=False)
if __name__=='__main__':
 import sys
 investigate('--screen' in sys.argv)
