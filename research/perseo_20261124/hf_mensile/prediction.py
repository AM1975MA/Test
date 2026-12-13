"""One ten-name cross section per month. Common-state decisions share the original P02 state."""
from setup_data import *
import json, ranking, statistica as stats

def parent(arm):
 return arm.split('_')[0] if '_' in arm else None

def common_bands(matrix,b):
 # Keep calendar gaps in place. All columns use the same usable months.
 x=matrix.to_numpy(float)
 valid=np.isfinite(x).all(axis=1)
 x=x[valid]; n=len(x); span=len(matrix)
 out=pd.DataFrame(index=matrix.columns,data=dict(block=b,n=n,estimate=x.mean(0),s=np.nan,q=np.nan,lo=np.nan,hi=np.nan))
 if n<24:return out
 starts=np.random.default_rng(stats.SEME).integers(0,span,(stats.REP,(span+b-1)//b))
 idx=((starts[:,:,None]+np.arange(b))%span).reshape(stats.REP,-1)[:,:span]
 cnt=np.zeros((len(idx),span),int)
 np.add.at(cnt,(np.arange(len(idx))[:,None],idx),1)
 counts=cnt[:,valid]
 assert (counts.sum(1)>0).all()
 v=(counts@x)/counts.sum(1)[:,None]
 np.testing.assert_allclose(v[:64],np.nanmean(np.where(valid[:,None],matrix.to_numpy(),np.nan)[idx[:64]],axis=1),rtol=0,atol=1e-12)
 se=v.std(0,ddof=1)
 ok=(se>0)&(np.ptp(x,axis=0)>1.e-14)&(np.ptp(v,axis=0)>1.e-14)
 if ok.any():
  mu=x.mean(0)[ok]; q=np.quantile(np.max(abs(v[:,ok]-mu)/se[ok],axis=1),.95)
  out.loc[ok,'s']=se[ok];out.loc[ok,'q']=q
  out.loc[ok,'lo']=mu-q*se[ok];out.loc[ok,'hi']=mu+q*se[ok]
 return out

def predict():
 arms=json.loads(Path('tmp/arms.json').read_text())
 z=pd.read_pickle('tmp/stock.pkl'); s=pd.read_pickle('tmp/scores.pkl')
 groups={k:g for k,g in s.groupby(K)}
 ranking_arms=['orig_score']+arms
 levels=['zero','local']+[a for a in arms if not a.startswith('R01')]
 z['zero']=0.
 rows=[]; actions=[]
 for (m,d),g in z.groupby(K):
  top=g[g.in10].sort_values('position')
  k=groups[m,d].copy()
  month=d.strftime('%Y-%m')
  assert len(top)==10 and k.cost_ok.all() and k.fit.all()
  selected={}
  for a in arms:
   k['net']=k[a]-k.cost
   pre,sel=ranking.choose(k,'net')
   row=k.loc[k.action==sel].iloc[0]
   selected[a]=row
   actions.append(dict(market=m,date=d,arm=a,proposal=pre,action=sel,vetoed=sel!=pre))
  for support,field,flag in [('primary','y','valid'),('price','y','prices'),('month','monthly','monthly_valid')]:
   if not g[flag].all():continue
   ret=g.set_index('ticker')[field];assert np.isfinite(ret).all()
   y=top[field]
   rk=top[ranking_arms].rank().corrwith(y.rank(),axis=0)
   assert np.isfinite(rk).all(),(d,m,rk[rk.isna()])
   mse=(top[levels].sub(y,axis=0)**2).mean()
   u={'UNICA':0.}
   for a,r in selected.items():
    u[a]=(r.weight*(ret.at[r.challenger]-ret.at[r.old])-r.cost if r.action else 0.)
   for a in arms:
    def add(metric,ref,values,sign=1):
     v=values[a];c=values[ref]
     rows.append(dict(support=support,market=m,month=month,arm=a,metric=metric,ref=ref,value=v,reference=c,gain=sign*(v-c)))
    add('IC','orig_score',rk)
    add('choice','UNICA',u)
    if parent(a):
     add('IC',parent(a),rk);add('choice',parent(a),u)
    if a in levels:
     for ref in ['zero','local']+([parent(a)] if parent(a) else []):add('MSE',ref,mse,-1)
 f=pd.DataFrame(rows)
 f.loc[f.gain.abs()<1e-14,'gain']=0.
 key=['market','arm','metric','ref']
 summaries=[]; bands=[]
 for name in ['primary','price','month','since_2023']:
  data=f[f.support.eq('primary' if name=='since_2023' else name)]
  first='2023-01' if name=='since_2023' else '2022-01'
  data=data[data.month>=first]
  grid=pd.period_range(first,'2026-10',freq='M').astype(str)
  mat=data.pivot(index='month',columns=key,values='gain').reindex(grid)
  months=mat.dropna().index
  for sample,sub in [('own',data),('common',data[data.month.isin(months)])]:
   summary=sub.groupby(key).agg(n=('gain','size'),mean=('value','mean'),baseline=('reference','mean'),gain=('gain','mean'),median_gain=('gain','median'),wins=('gain',lambda v:(v>0).sum()))
   summaries.append(summary.reset_index().assign(support=name,sample=sample))
  for b in stats.BLOCCHI:
   bands.append(common_bands(mat,b).reset_index().assign(support=name))
 summary=pd.concat(summaries,ignore_index=True); bands=pd.concat(bands,ignore_index=True)
 check=summary[summary['sample'].eq('common')].merge(bands,on=key+['support'],validate='1:m')
 assert (check.n_x==check.n_y).all() and (check.gain-check.estimate).abs().max()<1e-12
 pd.DataFrame(actions).to_csv('results/scelte_comuni.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
 f.to_csv('results/errori_mensili.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
 summary.to_csv('results/predittive.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
 bands.to_csv('results/bande_predittive.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
 summary.query("support=='primary' and sample=='own'").to_csv('results/predittive_base.csv',index=False)
 print(bands.groupby('support').n.min())
 print(bands.query("block==6 and support=='primary' and (lo>0 or hi<0)").groupby(['metric','ref']).size())
if __name__=='__main__':predict()
