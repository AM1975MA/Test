"""Post-plan sensitivity. No change to parameters or sample for the primary test."""
from common_j import *
from confirm_j import verified
def run():
 verified()
 s=pd.read_parquet(P/'paired.parquet')
 rows=[]
 for key,q in s.groupby(KEY):
  f=dict(zip(KEY,key));v=q[q.ok&q.ok_m]
  for p,y in [('all',v),('before2026',v[v.date.dt.year<2026]),('2026',v[v.date.dt.year==2026])]:
   gross=y.edge-y.edge_m
   fee=(y.tickets-y.tickets_m)*10
   dv=y['var']-y.var_m;traded=(y.volume-y.volume_m)*.5
   good=y.flag.eq(0)&y.flag_m.eq(0)
   for label,x in [('all',np.ones(len(y),bool)),('no_alerts',good),('any_alerts',~good)]:
    if not x.sum():continue
    for src,values in [('constant_pb',[0,5,10,20,50]),('scale_proxy',[.25,.5,.75,1,1.5,2,3])]:
     for k in values:
      cost=(traded if src=='constant_pb' else dv)*k
      stat=stats((gross-fee-cost)[x])
      rows.append(dict(**f,period=p,subset=label,source=src,k=k,gross=gross[x].mean(),fee=fee[x].mean(),variable=cost[x].mean(),one_way=traded[x].mean(),**stat))
 pd.DataFrame(rows).to_csv(R/'uncertainty.csv',index=False)
if __name__=='__main__':run()
