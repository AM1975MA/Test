from core_i import *
def split():
 rows=[]
 for prefix,panel in [('', 'frozen'),('screen_','screen')]:
  d=pd.read_parquet(P/(prefix+'daily.parquet'))
  d=d[(d.market=='USA')&d.H.eq(5)]
  for v,q in d.groupby('view'):
   b=q[q.variant=='momentum'].set_index('sid')
   for variant in ['original','top5','top20','top30','sector','vol','cluster','joint','remove1','remove2','remove3','no_blockchain','no_energy','no_gold','no_semis','close']:
    a=q[q.variant==variant].set_index('sid')
    w=a.join(b,rsuffix='_m',how='inner')
    for period,u in [('2026',w[w.date.dt.year==2026]),('before2026',w[w.date.dt.year<2026])]:
     f=u[u.complete&u.complete_m];c=u[u.available&u.available_m];r=f[~f.index.isin(c.index)]
     # The close variant uses the original open momentum comparator as labelled.
     x=f.gross-f.gross_m;y=c.net-c.net_m
     rows.append(dict(panel=panel,view=v,variant=variant,period=period,complete=len(f),covered=len(c),gross=x.mean(),
       gross_with_cost=(c.gross-c.gross_m).mean(),gross_uncovered=(r.gross-r.gross_m).mean(),net=y.mean(),
       before_fee=(c.cgross-c.cgross_m).mean(),relative_spread=(c.spread-c.spread_m).mean(),
       net_t=stat(y)['t'],net_lo=stat(y)['lo'],net_hi=stat(y)['hi'],net_no_worst3=y.nlargest(max(len(y)-3,0)).mean()))
 pd.DataFrame(rows).to_csv(R/'us_windows.csv',index=False)
if __name__=='__main__':split()
