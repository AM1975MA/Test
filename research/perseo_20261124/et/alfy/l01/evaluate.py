from checks import *
from scipy.stats import norm
by=['period']+D
policies=['A','G','B','R','M']
def daily(a):
 a=a[a.A.notna()].copy()
 assert np.isfinite(a[['A','B','G','R','M']]).all().all()
 a['uid']=a.groupby(by,sort=False).ngroup()
 g=a.groupby('uid')
 ret=g[['market','view','H','sid','date','period','asset0','used']].first()
 ret['count']=g.asset.size();ret['complete']=g.net.count()==ret['count']
 ret['mean_all']=g.net.mean().where(ret.complete)
 ret['valid']=ret.used&g.net.count().ge(2)
 names=[]
 for k in policies:
  idx=g[k].idxmax()
  z=a.loc[idx].set_index('uid')
  assert z.index.is_unique
  for s in ['asset','gross_delta','net','cost_delta','half','x2','x3','first5','tail','lag','cash_net','cross','cluster_id']:
   ret[k+'_'+s]=z[s]
  ret[k+'_flag']=z.flag|z.flag0
  ret[k+'_score']=z[k]
  if k in ['B','G','A']:
   ret[k+'_se']=z['se'+k]
   ret[k+'_buy']=z[k]>z['se'+k]
  names.append(z.reset_index().assign(policy=k))
 # Frozen top choices evaluated only where observed. No fallback to a different candidate.
 za=a.loc[g.A.idxmax()].set_index('uid')
 def val(s):return a.uid.map(za[s])
 alt=(a.asset!=val('asset'))&((a.beta-val('beta')).abs()<=.5)&((a.flex-val('flex')).abs()<=25)
 alt&=(a.adv21/val('adv21')).between(1/3,3)&(a.vol/val('vol')).between(1/1.5,1.5)
 gb=a[alt].groupby('uid')
 ret['peer_count']=gb.asset.size().reindex(ret.index,fill_value=0)
 ret['peer']=gb.net.mean().where(gb.net.count()==gb.asset.size())
 ret['B_match']=a.loc[g.B.idxmax(),'uid'].map(a.assign(ok=alt).loc[g.B.idxmax()].set_index('uid').ok).to_numpy()
 assert ret.index.is_monotonic_increasing
 u=a[a.net.notna()&a.used].copy()
 rg=u.groupby('uid')
 def demean(v):return v-v.groupby(u.uid).transform('mean')
 y=demean(rg.net.rank())
 for k in policies:
  x=demean(rg[k].rank());den=np.sqrt((x*x).groupby(u.uid).sum()*(y*y).groupby(u.uid).sum())
  ret['ic_'+k]=((x*y).groupby(u.uid).sum()/den.replace(0,np.nan)).where(den>1.e-10,0)
 ret['ic_A_minus_B']=ret.ic_A-ret.ic_B
 ret['ic_A_minus_M']=ret.ic_A-ret.ic_M
 ret['ic_g']=ret.ic_G-ret.ic_B;ret['ic_resid']=ret.ic_A-ret.ic_G
 ret['ic_R_minus_M']=ret.ic_R-ret.ic_M
 for k in ['A','G','B']:ret['loss_'+k]=(u[k]-u.net).pow(2).groupby(u.uid).mean()
 ret['A_same_B']=ret.A_asset==ret.B_asset
 ret=ret.copy()
 # Diagnose the gate's timing by stratifying on the observed year, separately for each strategy.
 for k in ['A','B','G']:
  valid=ret.valid&ret[k+'_net'].notna()
  buy=ret[k+'_buy'].where(valid).astype(float)
  freq=buy.groupby([ret[c] for c in KEY+['period']]+[ret.date.dt.year]).transform('mean')
  ret[k+'_filtered']=ret[k+'_net']*buy
  ret[k+'_freq']=freq
  ret[k+'_timing']=(buy-freq)*ret[k+'_net']
 z=pd.concat(names,ignore_index=True)
 # Same filter for pre-existing momentum and raw Alfy, using B for M and A for R.
 for k,b in [('M','B'),('R','A')]:
  s=z[z.policy==k].set_index('uid')
  ret[k+'_buy']=s[b]>s['se'+b]
  valid=ret.valid&ret[k+'_net'].notna()
  buy=ret[k+'_buy'].where(valid).astype(float)
  freq=buy.groupby([ret[c] for c in KEY+['period']]+[ret.date.dt.year]).transform('mean')
  ret[k+'_filtered']=ret[k+'_net']*buy
  ret[k+'_timing']=(buy-freq)*ret[k+'_net']
 return ret.reset_index(drop=True),z
def differences(z):
 a=z.A_net;b=z.B_net
 valid=z.valid
 pair=valid&a.notna()&b.notna()
 out={'A-B':a-b,'A-M':a-z.M_net,'G-B':z.G_net-b,'A-G':a-z.G_net,'R-M':z.R_net-z.M_net,'A-R':a-z.R_net,
      'A-random':a-z.mean_all,'A-peers':a-z.peer,'A-B_matched':(a-b).where(z.B_match),
      'A-B_allobserved':(a-b).where(z.complete),'A-B_different':(a-b).where(~z.A_same_B),
      'A-B_clean':(a-b).where(~z.A_flag&~z.B_flag&z.period.eq('history')),
      'A-B_samegroup':(a-b).where(z.A_cluster_id==z.B_cluster_id),'A-B_diffgroup':(a-b).where(z.A_cluster_id!=z.B_cluster_id),
      'A-B_no3':(a-b).where(pair).mask((a-b).where(pair).rank(method='first',ascending=False)<=3),
      'A-B_cash':z.A_cash_net-z.B_cash_net,'A-B_filtered':z.A_filtered-z.B_filtered,
      'R-M_filtered':z.R_filtered-z.M_filtered,'A-M_filtered':z.A_filtered-z.M_filtered,
      'A-B_tail5':(z.A_tail-z.B_tail).where(z.H.eq(21)),
      'A-B_early5':(z.A_first5-z.B_first5).where(z.A_tail.notna()&z.B_tail.notna()&z.H.eq(21)),
      'A-B_both5':(a-b).where(z.A_tail.notna()&z.B_tail.notna()&z.H.eq(21))}
 for k in ['gross_delta','cost_delta','x2','x3','lag','half']:out['A-B_'+k]=(z['A_'+k]-z['B_'+k]).where(pair)
 for k in policies:
  out[k+'-hold']=z[k+'_net'];out[k+'-half']=z[k+'_half']
  out[k+'-wait']=z[k+'_filtered'];out[k+'-time']=z[k+'_timing']
  out['ic_'+k]=z['ic_'+k]
 for k in ['ic_A_minus_B','ic_A_minus_M','ic_g','ic_resid','ic_R_minus_M']:out[k]=z[k]
 res=pd.DataFrame(out)
 return res.where(valid,axis=0)
def run():
 green()
 for l in (R/'frozen.txt').read_text().splitlines():assert digest(l[66:])==l[:64]
 a=pd.read_parquet(P/'pairs.parquet')
 x,t=daily(a)
 x.to_parquet(P/'daily.parquet',index=False)
 t.to_parquet(P/'choices.parquet',index=False,compression='zstd')
 logs=[];extra=[];decomp=[];hist=[]
 for key,y in x.groupby(KEY):
  f=dict(zip(KEY,key));v=y[y.period=='history'];e=y[y.period=='extra']
  tr=v.date.dt.year.between(2022,2024)
  for tag,z in [('all',v),('2022-24',v[tr]),('rest',v[~tr]),('extra',e)]:
   if z.empty:continue
   dif=differences(z)
   item=dict(**f,sample=tag,scheduled=len(z),start=z.date.min(),end=z.date.max())
   for j in dif.columns:
    st=stats(dif[j])
    logs.append(dict(**item,measure=j,**st))
   mask=dif['A-B'].notna();s=z[mask]
   rec=dict(**item,n=len(s),disagree=int((~s.A_same_B).sum()),n_peer=dif['A-peers'].count(),flag_count=(s.A_flag|s.B_flag).sum() if tag!='extra' else np.nan)
   for name in policies:
    observed=z[z.valid&z[name+'_net'].notna()]
    used=observed[name+'_buy']
    extra.append(dict(**item,policy=name,n=len(observed),buy=int(used.sum()),wait=int((~used).sum()),rate=used.mean(),avg=observed[name+'_net'].mean(),take=observed.loc[used,name+'_net'].mean(),skip=observed.loc[~used,name+'_net'].mean(),selective=observed[name+'_filtered'].mean(),timing=observed[name+'_timing'].mean(),group_change=observed[name+'_cross'].mean()))
   for name in ['A','B','G']:rec['rmse_'+name]=np.sqrt(z.loc[z.valid,'loss_'+name].mean())
   for name in ['A','B','G','M','R']:
    rec['ic_'+name]=dif['ic_'+name].mean()
    rec['mean_'+name]=dif[name+'-hold'].mean()
   hist.append(rec)
   if tag=='all':
    d=dif['A-B'].copy()
    for year,g in z.groupby(z.date.dt.year):
     decomp.append(dict(**f,year=year,**stats(d.loc[g.index])))
 res=pd.DataFrame(logs)
 res['holm']=np.nan
 for h in [5,21]:
  k=(res['sample']=='all')&(res.measure=='A-B')&(res.H==h)
  assert k.sum()==6
  res.loc[k,'holm']=holm(res.loc[k,'p'])
 oth=res['sample'].eq('all')&res.measure.ne('A-B')&res.p.notna()
 res.loc[oth,'holm_aux']=holm(res.loc[oth,'p'])
 annual=pd.DataFrame(decomp);timing=pd.DataFrame(extra);summary=pd.DataFrame(hist)
 res.to_csv(R/'contrasts.csv',index=False,float_format='%.10g');annual.to_csv(R/'years.csv',index=False)
 timing.to_csv(R/'timing.csv',index=False)
 summary.to_csv(R/'details.csv',index=False)
 main=res[res['sample'].eq('all')&res.measure.eq('A-B')].drop(columns=['measure','sample','holm_aux']).merge(summary[summary['sample']=='all'].drop(columns=['n','sample','scheduled','start','end']),on=KEY,validate='1:1')
 for name,col in [('A-M','vs_M'),('A-peers','vs_peers'),('A-random','vs_random'),('G-B','group_lift'),('A-G','resid_lift'),('A-B_x2','x2'),('A-B_x3','x3'),('A-B_lag','lag'),('A-B_no3','no3'),('A-B_early5','first5'),('A-B_tail5','next16'),('A-B_clean','clean'),('A-B_gross_delta','gross'),('A-B_cost_delta','cost'),('A-B_filtered','gated'),('A-time','timing_A'),('A-wait','gate_A'),('ic_A','pred_ic'),('ic_A_minus_M','ic_vs_M')]:
  z=res[(res['sample']=='all')&(res.measure==name)][KEY+['mean','n','t']].rename(columns={'mean':col,'n':col+'_n','t':col+'_t'})
  main=main.merge(z,on=KEY,validate='1:1')
 for tag,col in [('2022-24','critical'),('rest','rest'),('extra','extension')]:
  z=res[(res['sample']==tag)&(res.measure=='A-B')][KEY+['mean','n']].rename(columns={'mean':col,'n':col+'_n'})
  main=main.merge(z,on=KEY,how='left',validate='1:1')
 main['detect80']=(norm.ppf(1-.05/12)+norm.ppf(.80))*main.se
 main['dates80_1pb']=np.ceil(main.detect80**2*main.n)
 main['economic']=main.n.ge(20)&main['mean'].ge(1)&main.t.gt(2)&main.holm.lt(.05)&main.vs_M.gt(0)
 main['ic_screen']=main.pred_ic_t.gt(2)&main.ic_vs_M.gt(0)
 main['allow_02']=False;main['allow_03']=False
 main=main.sort_values(['view','H','market'],ascending=[True,False,True])
 main.to_csv(R/'Alfy_01L.csv',index=False,float_format='%.10g')
 main.to_json(R/'Alfy_01L.json',orient='records',indent=2)
 print(main[KEY+['n','disagree','mean','t','holm','vs_M','mean_A','mean_B','vs_peers','timing_A','ic_A','ic_M','pred_ic_t']].round(3).to_string(index=False))
 parent=authority()
 gate=dict(stage='ALFY-01L',approved_model=False,adv21=1000000,certified=0,required=12,controls=parent['controls'],allow_02=False,allow_03=False,independent=False,official_portfolio=False,economic21=int(main[main.H==21].economic.sum()),economic5=int(main[main.H==5].economic.sum()),ic_screen=int(main.ic_screen.sum()),auxiliary=int(oth.sum()),auxiliary_positive=int((res.holm_aux.lt(.05)&res['mean'].gt(0)).sum()))
 (R/'gate01L.json').write_text(json.dumps(gate,indent=2)+'\n')
if __name__=='__main__':run()
