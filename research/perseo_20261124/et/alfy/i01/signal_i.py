from core_i import *
def diagnostics(m,z=None):
 if z is None:z=pd.read_parquet(P/(m+'_scores.parquet'))
 out=[];audit=[];dec=[];tim=[];over=[]
 for key,u in z.groupby(KEY):
  f=dict(zip(KEY,key));v=u[u.used].copy()
  top=v[v.original<=10].copy()
  a=v[v.gross.notna()];selected=top.dropna(subset=['gross'])
  top['nc']=top.groupby('sid').gross.transform('count')
  top['ns']=top.groupby('sid').paid.transform('count')
  audit.append(dict(**f,first=u.date.min(),last=u.date.max(),n_sched=u.sid.nunique(),n_valid=v.sid.nunique(),assets=u.asset.nunique(),
      rows=len(u),adv_min=u.adv21.min(),adv_max_err=u.adv_diff.max(),unknown=u.theme.eq('unknown').sum(),stale=u.stale.sum(),
      ambiguous=u.disagree.sum(),leverage=u.risk.sum(),missing=u.gross.isna().sum(),early=u.early.sum(),early_observed=(u.early&u.gross.notna()).sum(),alert=u.alert.sum(),holding_flag=u.holding_alert.sum(),
      top_rows=len(top),top_missing=top.gross.isna().sum(),top_alert=top.alert.sum(),top_flag=top.holding_alert.sum(),top_unknown=top.theme.eq('unknown').sum(),
      spread_observed=top.cost.notna().sum(),floor=top.negative_estimate.fillna(False).sum(),cost_pool=v.spread_bps.mean(),cost_selected=top.spread_bps.mean(),
      adv_pool=v.adv21.median(),adv_top=top.adv21.median(),vol_pool=v.sd21.mean(),vol_top=top.sd21.mean(),vol_pct=top.vrank.mean(),top_names=top.asset.nunique()))
  for sid,g in a.groupby('sid',sort=True):
   y,r,sec,vol,cl=[g[k].to_numpy() for k in ['mix_resid','gross','theme','sd21','cluster_id']]
   sy,sr=scores(y,sec,vol,cl),scores(r,sec,vol,cl)
   base=rankic(y,r)
   x=rankdata(y);x-=x.mean();w=rankdata(r);w-=w.mean()
   denom=np.linalg.norm(x)*np.linalg.norm(w)
   rec=dict(**f,sid=sid,date=g.date.iloc[0],original=base,momentum=rankic(g.mom63,r),signal_vol=rankic(y,vol),signal_adv=rankic(y,g.adv21))
   for k in NEUT:
    rec[k]=corr(sy[k],sr[k])
    rec['within_'+k]=sy[k]@sr[k]/denom if denom>0 else 0
    rec['between_'+k]=base-rec['within_'+k]
    rec['post_'+k]=rankic(g['signal_'+k],r)
   out.append(rec)
  v['positive']=v.gross_edge.gt(0).where(v.gross.notna()).astype(float)
  d=v.groupby(['sid','decile']).agg(n=('asset','size'),obs=('gross','count'),edge=('gross_edge','mean'),ret=('gross','mean'),beat=('positive','mean'),vol=('vrank','mean'),sd=('sd21','mean'),spread=('spread_bps','mean'),cov=('paid','count'),net=('net_edge','mean')).reset_index()
  d[['edge','ret','beat']]=d[['edge','ret','beat']].where(d.obs>=.8*d.n)
  d['net']=d.net.where(d['cov']>=.8*d.n)
  dec.append(d.groupby('decile').agg(dates=('edge','count'),edge=('edge','mean'),gross=('ret','mean'),wins=('beat','mean'),vol_rank=('vol','mean'),sd21=('sd','mean'),spread=('spread','mean'),costed_n=('net','count'),net_edge=('net','mean')).assign(**f).reset_index())
  for label,q in [('all',v),('top10',top)]:
   for what,col in [('close','close_bp'),('15:30','mid_bp'),('ixlm','pm')]:
    if (m=='USA' and what=='ixlm') or (m!='USA' and what=='15:30'):continue
    ix=what=='ixlm'
    pair=q.dropna(subset=[col,'am' if ix else 'gross']).copy()
    pair['before']=pair.am if ix else pair.gross
    pair['after']=pair[col]
    pair['delta']=pair.after-pair.before
    s=pair.groupby('sid')[['before','after','delta']].mean()
    tim.append(dict(**f,sample=label,measure=what,tickets=len(q),matched=len(pair),names=pair.asset.nunique(),dates=len(s),open_morning=s.before.mean(),later=s.after.mean(),change=s.delta.mean(),median=s.delta.median(),lower=(pair.delta<0).mean() if len(pair) else np.nan,explicit=pair.explicit.sum() if ix else None))
   if label=='top10':
    c=q[q.nc.eq(10)&q.ns.ge(8)].copy()
    c=c[c.paid.notna()].copy()
    c['weight']=1/c.ns
    for col in ['gross_edge','spread_bps','net_edge']:
     c[col+'_w']=c[col]*c.weight
    for k in ['theme','asset']:
     g=c.groupby(k).agg(count=('asset','size'),n_assets=('asset','nunique'),dates=('sid','nunique'),share=('weight','sum'),pre=('gross_edge_w','sum'),cost=('spread_bps_w','sum'),post=('net_edge_w','sum'),avg_vol=('vrank','mean'),mean_spread=('spread_bps','mean')).reset_index().rename(columns={k:'label'})
     g[['share','pre','cost','post']]/=c.sid.nunique()
     over.append(g.assign(**f,group=k))
 return pd.DataFrame(out),pd.DataFrame(audit),pd.concat(dec),pd.DataFrame(tim),pd.concat(over)
def run():
 ready()
 daily,audit,dec,tim,con=[pd.concat(group,ignore_index=True) for group in zip(*(diagnostics(m) for m in M))]
 daily.to_parquet(P/'rank_daily.parquet',index=False)
 audit.to_csv(R/'audit.csv',index=False)
 dec.to_csv(R/'deciles.csv',index=False)
 tim.to_csv(R/'timing.csv',index=False)
 con[con.group.eq('theme')].to_csv(R/'themes.csv',index=False)
 con[con.group.eq('asset')].to_parquet(P/'contributions.parquet',index=False)
 con[con.group.eq('asset')&con.market.eq('USA')].sort_values('share',ascending=False).groupby(KEY).head(15).to_csv(R/'usa_names.csv',index=False)
 rows=[]
 for key,d in daily.groupby(KEY):
  f=dict(zip(KEY,key));vals=stat(d.original)
  a=dict(**f,icir=vals['mean']/d.original.std(),**vals)
  a.update(d.drop(columns=I+['date']).mean().to_dict())
  rows.append(a)
 ref=pd.read_csv(H1/'results/summary.csv')
 ic=pd.DataFrame(rows)
 ic.to_csv(R/'signal.csv',index=False)
 q=ic.merge(ref[ref.adv.eq(1000000)],on=KEY,validate='1:1',suffixes=['','_old'])
 for name,other in [('mean','rank_ic'),('n','n_old'),('t','t_old'),('hit','hit_old'),('icir','icir_old')]:
  np.testing.assert_allclose(q[name],q[other],atol=1.e-9,err_msg=name)
 print(ic[KEY+['mean','t','momentum','sector','vol','joint','cluster','signal_vol','signal_adv']].round(4).to_string(index=False),flush=True)
if __name__=='__main__':run()
