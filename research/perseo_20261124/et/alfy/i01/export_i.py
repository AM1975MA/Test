from core_i import *
def make(m):
 a=pd.read_parquet(P/(m+'_scores.parquet'),columns=I+['used','asset','fwd','gross','close_bp','mix_resid','mom63']+['signal_'+k for k in NEUT]+ALT[4:11])
 a=a[a.used].copy()
 out=[]
 for label in ['original','momentum']+ALT:
  f='mix_resid'
  if label=='momentum':f='mom63'
  if label in NEUT:f='signal_'+label
  target='close_bp' if label=='close' else 'gross'
  if label.startswith('top'):continue
  q=a[a[label]>0] if label in ALT[4:11] else a
  g=q.groupby(I,observed=True)
  n=g[target].count();mask=(n>=10)&(n>=g.size()*.8)
  b=q[q[target].notna()]
  r=b.groupby(I,observed=True)[[f,target]].rank()
  key=[b[k] for k in I]
  u=r-r.groupby(key,observed=True).transform('mean')
  den=u.pow(2).groupby(key,observed=True).sum().pow(.5)
  ic=(u[f]*u[target]).groupby(key,observed=True).sum()/(den[f]*den[target])
  for k,vals in ic.fillna(0)[mask].groupby(level=[0,1,2],observed=True):
   w=stat(vals)
   for v in ([label,'top5','top20','top30'] if label=='original' else [label]):
    out.append(dict(**dict(zip(KEY,k)),panel='screen' if m=='screen' else 'frozen',variant=v,
          ic_n=len(vals),rank_ic=w['mean'],icir=vals.mean()/vals.std(),ic_hit=w['hit'],ic_t=w['t']))
 return pd.DataFrame(out)
def export():
 c=pd.concat([pd.read_csv(R/(p+'comparison.csv')).assign(panel=panel) for p,panel in [('', 'frozen'),('screen_','screen')]],ignore_index=True)
 ic=pd.concat([make(m) for m in M+['screen']],ignore_index=True)
 j=KEY+['panel','variant']
 u=c.merge(ic,on=j,how='left',validate='1:1')
 u['ADV21']=1000000;u['currency']=np.where(u.market=='USA','USD','EUR')
 ext=pd.read_csv(R/'flex.csv')
 ext=ext[ext.period.eq('all')].drop(columns='period').assign(variant='original')
 ext=ext.rename(columns={k:'extended_'+k for k in ext.columns if k not in j})
 u=u.merge(ext,on=j,how='left',validate='1:1')
 u['model']=np.where(u.variant=='momentum','momentum_63','ridge_lgbm_50_50')
 u['target']=np.where(u.variant=='momentum','none','y_resid')
 u['authorized']=False
 head=['panel']+KEY+['ADV21','currency','model','target','variant','K','ic_n','rank_ic','icir','ic_hit','ic_t']
 u=u[head+[k for k in u.columns if k not in head]]
 for p,panel in [('', 'frozen'),('screen_','screen')]:
  a=u[u.panel.eq(panel)&u.variant.eq('original')].merge(pd.read_csv(R/(p+'signal.csv')),on=KEY,validate='1:1')
  np.testing.assert_allclose(a.rank_ic,a['mean'],atol=1.e-10)
 u.to_csv(R/'Alfy_01I.csv',index=False)
 u.to_json(R/'Alfy_01I.json',orient='records',double_precision=12)
 print(len(u),u.ic_n.isna().sum())
if __name__=='__main__':export()
