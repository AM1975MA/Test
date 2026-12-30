"""Schedule, coverage and paired inference. Monetary fields in bp over H sessions."""
from core_i import *
def read(m):
 z=pd.read_parquet(P/(m+'_scores.parquet'))
 assert (z.adv21>=1e6).all() and not z.risk.any()
 return z[z.used].copy()
def collect(z):
 out=[]
 for label in ['original','momentum']+ALT:
  rank='original' if label.startswith('top') or label=='close' else label
  k=int(label[3:]) if label.startswith('top') else 10
  sub=z.loc[z[rank].between(1,k),I+['asset','original','gross','pool','date','cost','sd21','vrank','alert','holding_alert','asof_ok','close_bp','pool_close','adv21','negative_estimate','gap_max']].copy()
  if label=='close':
   sub['gross']=sub.close_bp
   sub['pool']=sub.pool_close
  sub['same']=sub.original<=10
  sub['cg']=sub.gross.where(sub.cost.notna())
  sub['net']=sub.gross-sub.cost
  sub['unknown']=~sub.asof_ok
  sub['suspect']=sub.alert|sub.holding_alert
  s=sub.groupby(I).agg(date=('date','first'),rows=('asset','size'),obs=('gross','count'),gross=('gross','mean'),base=('pool','first'),ncov=('net','count'),cgross=('cg','mean'),net=('net','mean'),keep=('same','sum'),gap=('alert','sum'),red=('suspect','sum'),unknown=('unknown','sum'),vrank=('vrank','mean'),sd21=('sd21','mean'),adv=('adv21','median'),floor=('negative_estimate','sum')).reset_index()
  s=s[s.rows.eq(k)].copy()
  s['variant']=label;s['K']=k
  s['complete']=s.obs.eq(k);s['relaxed']=s.obs.ge(np.ceil(.8*k))
  s['available']=s.complete&s.ncov.ge(np.ceil(.8*k))
  s['edge']=s.gross-s.base;s['covered_edge']=s.cgross-s.base
  s['spread']=s.cgross-s.net-20
  s['net_edge']=s.net-s.base
  out.append(s)
 return pd.concat(out,ignore_index=True)
def metrics(x,prefix):
 return {prefix+k:v for k,v in stat(x).items()}
def compare(d,screen=False):
 summary=[];ref=[];changes=[];years=[]
 for key,u in d.groupby(KEY,observed=True):
  fields=dict(zip(KEY,key))
  groups={k:s.set_index('sid').sort_index() for k,s in u.groupby('variant')}
  a=groups['original'];b=groups['momentum']
  x=a[a.complete];y=a[a.available]
  p=x.join(b[b.complete],rsuffix='_m',how='inner')
  q=y.join(b[b.available],rsuffix='_m',how='inner')
  row=dict(**fields,n=len(a),complete=len(x),top_gross=x.gross.mean(),section=x.base.mean(),edge=x.edge.mean(),
           edge_no3=stat(x.edge)['no3'],common_edge=y.edge.mean(),covered_edge=y.covered_edge.mean(),
           variable_cost=y.spread.mean(),n_ohlc8=len(y),net_edge=y.net_edge.mean(),
           n_mom=len(p),vs_momentum=(p.gross-p.gross_m).mean(),n_mom_cost=len(q),net_vs_momentum=(q.net-q.net_m).mean(),
           paired_vs_mom_before=(q.cgross-q.cgross_m).mean(),paired_spread_diff=(q.spread-q.spread_m).mean(),
           **metrics(x.edge,'pre_'),**metrics(y.net_edge,'paid_'),**metrics(q.net-q.net_m,'mom_'))
  ref.append(row)
  for yr,g in a.groupby(a.date.dt.year):
   c=g[g.complete];t=g[g.available];mp=q[q.date.dt.year==yr]
   years.append(dict(**fields,year=yr,n=len(g),complete=len(c),gross=c.edge.mean(),covered=len(t),net=t.net_edge.mean(),spread=t.spread.mean(),mom_n=len(mp),vs_momentum=(mp.net-mp.net_m).mean()))
  for label,s in groups.items():
   k=int(s.K.iloc[0]);f=s[s.complete];t=s[s.available]
   pre=f.join(x,rsuffix='_0',how='inner')
   post=t.join(y,rsuffix='_0',how='inner')
   r=f.join(b[b.complete],rsuffix='_m',how='inner')
   rm=t.join(b[b.available],rsuffix='_m',how='inner')
   change=pre.edge-pre.edge_0
   if label in ALT:changes.append(dict(**fields,variant=label,**stat(change)))
   rel=s[s.relaxed];full=s[s.complete&s.ncov.eq(k)]
   summary.append(dict(**fields,variant=label,K=k,used=len(a),formed=len(s),changed=int(((s.keep!=10)|(s.K.ne(10))).sum()),mean_new=(k-s.keep).mean(),
      complete=len(f),edge=f.edge.mean(),gross=f.gross.mean(),base=f.base.mean(),no3=stat(f.edge)['no3'],
      clean_dates=int(f.red.eq(0).sum()),edge_no_flag=f.loc[f.red.eq(0),'edge'].mean(),edge_no_unknown=f.loc[f.unknown.eq(0),'edge'].mean(),
      covered=len(t),covered_edge=t.covered_edge.mean(),spread=t.spread.mean(),net_edge=t.net_edge.mean(),no3_net=stat(t.net_edge)['no3'],
      clean_cost_dates=int(t.red.eq(0).sum()),net_no_flag=t.loc[t.red.eq(0),'net_edge'].mean(),net_no_unknown=t.loc[t.unknown.eq(0),'net_edge'].mean(),
      net_10k=t.net_edge.mean()+20-2*k,uniform15=f.edge.mean()-50,uniform30=f.edge.mean()-80,
      relaxed=len(rel),relaxed_edge=rel.edge.mean(),full_cover=len(full),full_net=full.net_edge.mean(),vol_percentile=f.vrank.mean(),
      pair_n=len(pre),delta=change.mean(),pair_cost=len(post),delta_net=(post.net_edge-post.net_edge_0).mean(),
      n_mom=len(r),vs_momentum=(r.gross-r.gross_m).mean(),n_mom_cost=len(rm),net_vs_momentum=(rm.net-rm.net_m).mean()))
 a=pd.DataFrame(ref);b=pd.DataFrame(changes);c=pd.DataFrame(summary)
 if screen:
  assert len(a)==4 and len(b)==60 and len(c)==68
  a.to_csv(R/'screen_reference.csv',index=False)
  c.to_csv(R/'screen_comparison.csv',index=False)
  return
 assert len(a)==12 and len(b)==180 and len(c)==204
 for prefix in ['paid','mom']:a[prefix+'_holm']=holm(a[prefix+'_p'])
 b['p_holm']=holm(b.p)
 c=c.merge(b[KEY+['variant','p_holm','t']],on=KEY+['variant'],how='left',validate='1:1')
 a.to_csv(R/'reference.csv',index=False)
 b.to_csv(R/'alternatives.csv',index=False)
 c.to_csv(R/'comparison.csv',index=False)
 c.to_json(R/'comparison.json',orient='records',double_precision=11)
 pd.DataFrame(years).to_csv(R/'years.csv',index=False)
 base=pd.read_csv(H1/'results/summary.csv')
 base=base[base.adv.eq(1000000)]
 base.to_csv(P/'previous.csv',index=False)
 p=a.set_index(KEY).sort_index()
 q=base.set_index(KEY).sort_index()
 for k in ['n','complete','top_gross','section','edge','edge_no3','common_edge','covered_edge','variable_cost','n_ohlc8','net_edge','n_mom','vs_momentum','n_mom_cost','net_vs_momentum']:
  np.testing.assert_allclose(p[k],q[k],atol=1.e-9,err_msg=k)
 print('H1 matched',len(p),'positive net',sum(a.net_edge>0),'significant',sum(b.p_holm<.05))
 print(a[KEY+['edge','net_edge','net_vs_momentum','paid_holm','mom_holm']].round(3).to_string(index=False))
if __name__=='__main__':
 ready()
 frames=[]
 for m in M:
  f=collect(read(m))
  frames.append(f)
  print(m,len(f),flush=True)
 d=pd.concat(frames,ignore_index=True)
 d.to_parquet(P/'daily.parquet',index=False)
 compare(d)
