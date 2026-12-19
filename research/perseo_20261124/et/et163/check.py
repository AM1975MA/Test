import pandas as pd,numpy as np
from pathlib import Path
src=pd.read_csv('inspect/prova/out/e_metriche.csv').query("arm=='UNICA' and period=='main' and scenario=='base'").set_index('market')
for dest in (Path('et163'),Path('et163/all')):
 totals=[];reg=[]
 for m in ['USA','EU','TR']:
  get=lambda k:pd.read_csv(dest/(k+'_'+m+'.csv'))
  j=get('daily');u=src.loc[m];p=get('paths');s=get('summary').set_index('model')
  assert (p.groupby('model').size().sort_values().values==[1,1]+[1000]*6).all()
  assert abs(np.prod(1+j.net)*u.initial-u.final)<1e-4
  assert abs(s.loc['UNICA','dd']-100*u.maxdd)<1e-7
  assert abs(s.loc['UNICA','cagr']-100*u.cagr)<1e-7
  net=np.log1p(j.net)
  core=j.market_log+j.beta_extra_log+j.unassigned_log+j.fee_log+j.stop_log
  for k in ['group','catalog']:
   assert (net-core-j[k+'_log']-j[k+'_res_log']-j[k+'_unknown_log']).abs().max()<1e-9
  js=j.filter(regex='_log$').copy();js['net']=net
  top=net.groupby(j.date.str[:7]).sum().nlargest(3)
  for key in ['regime','year','top3']:
   field={'regime':j.regime,'year':j.date.str[:4],'top3':j.date.str[:7].isin(top.index)}[key]
   for label,x in js.groupby(field):reg.append(dict(m=m,key=key,part=label,n=len(x),**(x.sum()*100)))
  totals.append(dict(m=m,**(js.sum()*100/u.years),top3=top.sum()/net.sum()*100,months=' '.join(top.index),without=100*np.expm1((net.sum()-top.sum())/u.years),sector_cov=100*j.catalog_known.sum()/j.weight.sum(),exposure=100*j.weight.mean(),hold_win=int((net.groupby(j.plan).sum()>np.log1p(j.passive).groupby(j.plan).sum()+1e-9).sum())))
 t=pd.DataFrame(totals);print(t.round(2).to_string(index=False));t.to_csv(dest/'attribution.csv',index=False)
 pd.DataFrame(reg).to_csv(dest/'periods.csv',index=False)
