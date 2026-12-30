"""Compare frozen with re-estimated USA. Never use the overlay list in frozen inference."""
from core_i import *
from screen_i import EXTRA
def pair_stats():
 ready()
 out=[];attr=[]
 z=pd.read_parquet(P/'USA_scores.parquet',columns=I+['used','date','asset','fwd','gross','gross_edge','net_edge','spread_bps','original','momentum','vrank','pool','paid'])
 z=z[z.used].copy()
 x=pd.read_parquet(P/'screen_scores.parquet',columns=I+['used','date','asset','fwd','gross','gross_edge','net_edge','spread_bps','original','momentum','vrank','pool','paid'])
 assert not x.asset.isin(EXTRA).any()
 x=x[x.used]
 original=pd.read_parquet(P/'daily.parquet')
 primary=pd.read_parquet(P/'screen_daily.parquet')
 for key,q in z.groupby(KEY):
  f=dict(zip(KEY,key));v,h=key[1:]
  match=lambda a:a[(a.market=='USA')&(a['view']==v)&(a.H==h)]
  s=match(x)
  both=q.merge(s,on=I+['asset'],validate='1:1',suffixes=['','_b'])
  np.testing.assert_allclose(both.fwd,both.fwd_b,equal_nan=True)
  intersection=both[(both.original<=10)&(both.original_b<=10)].groupby('sid').size().reindex(q.sid.unique(),fill_value=0)
  a=match(original)
  b=match(primary)
  common=a.merge(b,on=['sid','variant'],suffixes=['','_b'],validate='1:1')
  for label,p in common.groupby('variant'):
   d=p[p.complete&p.complete_b];g=p[p.available&p.available_b]
   out.append(dict(**f,variant=label,same_top=intersection.mean() if label=='original' else None,n_pre=len(d),
      before=d.edge.mean(),after=d.edge_b.mean(),delta_pre=(d.edge_b-d.edge).mean(),n_post=len(g),net_old=g.net_edge.mean(),net_new=g.net_edge_b.mean(),delta=(g.net_edge_b-g.net_edge).mean(),
      direct=(g.net_b-g.net).mean(),benchmark=(g.base_b-g.base).mean()))
  for variant,rows,agg in [('frozen',q,a),('screen',s,b)]:
   top=agg[agg.variant=='original'].set_index('sid')
   mom=agg[agg.variant=='momentum'].set_index('sid')
   ids=top[top.complete&mom.complete].join(mom,rsuffix='_m')
   cov=ids[ids.available&ids.available_m]
   p=rows[rows.sid.isin(top[top.available].index)]
   r=p[p.original<=10].groupby('sid').paid.mean()
   pool=p.groupby('sid').paid.mean()
   assert np.allclose((r-pool).mean(),(r-pool).dropna().mean())
   for section,smp in [('all',cov),('before2026',cov[cov.date.dt.year<2026]),('2026',cov[cov.date.dt.year==2026])]:
    date_set=r.index.intersection(smp.index)
    attr.append(dict(**f,case=variant,period=section,all_dates=len(ids) if section=='all' else None,
     vs_mom_all=(ids.gross-ids.gross_m).mean() if section=='all' else None,matched=len(smp),vs_mom_dates=(smp.gross-smp.gross_m).mean(),
     vs_mom_covered=(smp.cgross-smp.cgross_m).mean(),spread_gap=(smp.spread-smp.spread_m).mean(),vs_mom_net=(smp.net-smp.net_m).mean(),
     net_vs_paid_pool=(r-pool).reindex(date_set).mean(),paid_pool_all=(r-pool).mean() if section=='all' else None,
     n_pool=len(r) if section=='all' else None))
 pd.DataFrame(out).to_csv(R/'screen_paired.csv',index=False)
 pd.DataFrame(attr).to_csv(R/'usa_bridge.csv',index=False)
if __name__=='__main__':pair_stats()
