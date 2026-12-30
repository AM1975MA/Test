"""Post-hoc sensitivity to incomplete Abdi–Ranaldo cost coverage. Selections remain unchanged."""
from core_i import *
def run():
 rows=[];missing=[];daily=[];themes=[]
 for m in M+['screen']:
  z=pd.read_parquet(P/(m+'_scores.parquet'),columns=I+['used','date','asset','theme','spread_bps','gross','gross_edge','original','momentum'])
  z=z[z.used&((z.original<=10)|(z.momentum<=10))].copy()
  us=m in ('USA','screen')
  d=np.load('cache/rebuild/'+('USA' if us else 'EU')+'_daily.npz')
  names=pd.Index(d['names']);j=names.get_indexer(z.asset)
  assert (j>=0).all()
  i=z.sid.to_numpy()[:,None]-np.arange(43)
  assert i.min()>=0
  def extract(k):return d[k][i,j[:,None]]
  good=extract('valid')&extract('clean')
  cash=extract('div')!=0
  ok=good&~cash
  high,low,c=map(extract,['high','low','close'])
  mid=.5*(np.log(high)+np.log(low))
  dev=np.log(c[:,1:]);s=4*(dev-mid[:,1:])*(dev-mid[:,:-1])
  use=ok[:,:-1]&good[:,1:]
  raw=s[:,:21].mean(1)
  prev=np.where(use[:,:21].all(1),np.sqrt(np.maximum(raw,0))*1e4,np.nan)
  np.testing.assert_allclose(z.spread_bps,prev,atol=1.e-4,equal_nan=True)
  z['ex_cash']=cash[:,:21].any(1)
  eligible=use&(use.cumsum(1)<=21)
  a=np.where(eligible,s,0).sum(axis=1)/21
  z['flex']=np.where(eligible.sum(1)==21,np.sqrt(np.maximum(0,a))*1e4,np.nan)
  z['span']=np.max(eligible*np.arange(1,43),axis=1)
  z['null']=z.spread_bps.isna()
  assert z.loc[~z.null,'span'].eq(21).all()
  np.testing.assert_allclose(z.loc[~z.null,'flex'],z.loc[~z.null,'spread_bps'],atol=1.e-4)
  z['panel']='screen' if m=='screen' else 'frozen'
  for key,q in z.groupby(['panel']+KEY):
   f=dict(zip(['panel']+KEY,key))
   g={}
   for model in ['original','momentum']:
    w=q[q[model]<=10].copy()
    w['covered']=w.gross_edge.where(w.flex.notna())
    w['net']=w.covered-w.flex-20
    u=w.groupby('sid').agg(date=('date','first'),n=('gross','count'),spread=('flex','mean'),old=('spread_bps','count'),nc=('net','count'),gross=('gross_edge','mean'),net=('net','mean'),span=('span','max'))
    g[model]=u[u.n.eq(10)&u.nc.ge(8)]
    missing.append(dict(**f,model=model,tickets=len(w),missing=w.null.sum(),has_cash=(w.null&w.ex_cash).sum(),other=(w.null&~w.ex_cash).sum(),
       missing_alt=w.flex.isna().sum(),max_window=w.span.max(),observed_zero=(w.spread_bps==0).sum()))
   p0=g['original'].join(g['momentum'],rsuffix='_m',how='inner')
   for period in ['all','before2026','2026']:
    p=p0 if period=='all' else p0[p0.date.dt.year.eq(2026)==(period=='2026')]
    a=g['original']
    if period!='all':a=a[a.date.dt.year.eq(2026)==(period=='2026')]
    if len(p)==0:continue
    old=p.old.ge(8)&p.old_m.ge(8)
    delta=p.net-p.net_m
    rows.append(dict(**f,period=period,top_n=len(a),top_net=a.net.mean(),top_variable=a.spread.mean(),compared=len(p),old_n=old.sum(),unlocked=(~old).sum(),
      gross_vs_mom=(p.gross-p.gross_m).mean(),net_vs_mom=delta.mean(),net_t=stat(delta)['t'],net_lo=stat(delta)['lo'],net_hi=stat(delta)['hi'],
      original_dates=delta[old].mean(),extra_dates=delta[~old].mean(),spread_gap=(p.spread-p.spread_m).mean()))
   if us and key[-1]==5:
    ids=p0[p0.date.dt.year.eq(2026)].index
    w=q[q.sid.isin(ids)].copy()
    assert w.gross.notna().all() and w.flex.notna().all()
    weight=((w.original<=10).astype(int)-(w.momentum<=10).astype(int))/10
    w['pre']=weight*w.gross
    w['post']=weight*(w.gross-w.flex-20)
    attr=w.groupby('theme')[['pre','post']].sum()/len(ids)
    np.testing.assert_allclose(attr.post.sum(),rows[-1]['net_vs_mom'],atol=1.e-7)
    themes.append(attr.reset_index().assign(**f,compared=len(ids)))
   daily.append(p0.reset_index().assign(**f))
  print(m,'ok',flush=True)
 pd.concat(themes).to_csv(R/'flex_themes.csv',index=False)
 pd.concat(daily).to_parquet(P/'flex.parquet',index=False)
 pd.DataFrame(missing).to_csv(R/'missing_cost.csv',index=False)
 pd.DataFrame(rows).to_csv(R/'flex.csv',index=False)
if __name__=='__main__':run()
