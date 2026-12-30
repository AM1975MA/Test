from screen_i import EXTRA,RISK_GROUPS
from labels_i import attach
from panel_i import process
from compare_i import collect,compare
from signal_i import diagnostics
from core_i import *
def run():
 ready()
 assert len(pd.read_csv(R/'screen_folds.csv'))==48
 b=Path('cache/screen')
 x=pd.read_parquet(b/'USA_features.parquet')
 x.asset=x.asset.astype(str)
 assert not x.asset.isin(EXTRA).any()
 o=[]
 for v in V:
  for h in [5,21]:
   a=pd.read_parquet(b/f'USA_{v}_{h}_scores.parquet',columns=['sid','asset','fwd','mom63','mix_resid','used'])
   a.asset=a.asset.astype(str)
   o.append(a.assign(view=v,H=h))
 a=pd.concat(o,ignore_index=True).merge(x[['sid','asset','view','adv21','sd21','date','negative_estimate','spread_bps','cost_1x_bps']],on=['sid','asset','view'],how='left',validate='m:1')
 a['adv21_feature']=a.adv21
 a=attach(a,'USA')
 a['market']='USA'
 a.to_parquet(P/'screen_named.parquet',index=False)
 z=process('USA',screen=True)
 d=collect(z[z.used])
 d.to_parquet(P/'screen_daily.parquet',index=False)
 compare(d,screen=True)
 signals,audit,dec,tim,con=diagnostics('USA',z)
 signals.to_parquet(P/'screen_rank.parquet',index=False)
 dec.to_csv(R/'screen_deciles.csv',index=False)
 tim.to_csv(R/'screen_timing.csv',index=False)
 audit.to_csv(R/'screen_audit.csv',index=False)
 obs=[]
 for k,g in signals.groupby(KEY):
  f=dict(zip(KEY,k));s=stat(g.original)
  obs.append(dict(**f,**s,icir=g.original.mean()/g.original.std(),**g.drop(columns=I+['date']).mean().to_dict()))
 pd.DataFrame(obs).to_csv(R/'screen_signal.csv',index=False)
 con[con.group=='theme'].to_csv(R/'screen_themes.csv',index=False)
 print('done',len(z),flush=True)
if __name__=='__main__':run()
