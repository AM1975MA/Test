"""EQ19. OLC16 annual context fitting and U76 admissibility, no imported predictions."""
import sys,zipfile
sys.path.insert(0,'u19')
from scores19 import *
from ranking_core import utility
from experiment import fit_year
cm.setup=setup_top2
T=Path('tmp19');K=['signal_date','ticker']
def load(m):return pd.concat([pd.read_pickle(p) for p in sorted(T.glob(f'rank{m}20??'))],ignore_index=True).sort_values(K)
close=pd.read_pickle(T/'rank_close')
groups=[]
for m in ['EU','USA']:
 h=load(m);labels=pd.read_pickle(DATA/f'{m}_HYBRID.pkl')
 h=h.merge(labels[K+['exit_date_63','fwd_ret_21','fwd_ret_42','fwd_ret_63']],on=K,how='left',validate='one_to_one')
 b=close.SPY if m=='USA' else pd.read_pickle(PANELS/'EU_CLOSE.pkl')['EXSA.DE']
 ctx=benchmark_context(b.dropna())
 prior=pd.Series(dtype=float)
 for d,g in h.groupby('signal_date'):
  z=g[['C21','C42','C63']].values;anchor=z@cm.PRIOR
  now=pd.Series(anchor,index=g.ticker)
  row=ctx.loc[:d].iloc[-1];x=np.array([row.trend126,row.vol_ratio,leadership(now,prior)])
  prior=now
  r=g[['fwd_ret_21','fwd_ret_42','fwd_ret_63']].values
  full=np.isfinite(r).all() and (r>-1).all() and g.exit_date_63.notna().all()
  groups.append(dict(date=d,market=m,tickers=g.ticker.to_numpy(),x=x,z=z,anchor=anchor,full=full,available=g.exit_date_63.max() if full else pd.NaT,u=utility(r) if full else np.full(len(g),np.nan)))
groups.sort(key=lambda g:(g['date'],g['market']))
models={}
for year in range(2021,2027):
 model=fit_year(groups,year,'top2',True)
 assert pd.Timestamp(model['max_training_exit'])<pd.Timestamp(year,1,1)
 models[year]=model
 print(year,model['training_groups'],model['penalty'],flush=True)
(T/'rank_models.json').write_text(json.dumps(models,indent=2))
us=[g for g in groups if g['market']=='USA']
betas=[cm.predict_weights(models[g['date'].year],g['x']) if g['date'].year>=2021 else cm.PRIOR for g in us]
res=[]
for g,b,s in zip(us,betas,revalue(us,betas)):
 res.append(pd.DataFrame(dict(signal_date=g['date'],ticker=g['tickers'],smooth=s,beta21=b[0],beta42=b[1],beta63=b[2])))
o=pd.concat(res).merge(load('NDCG'),on=K,validate='one_to_one')
o['score']=.475*o.RETURN+.525*o.smooth
o=o[o.signal_date.ge('2019-12-01')].copy()
o['date']=close.index[close.index.searchsorted(o.signal_date,side='right')]
o['known']=o.signal_date
assert (o.known<o.date).all() and (o.signal_date.dt.to_period('M')+1==o.date.dt.to_period('M')).all()
o['eligible']=close.to_numpy()[close.index.get_indexer(o.known),close.columns.get_indexer(o.ticker)]>0
o=o[o.eligible].rename(columns={'signal_date':'score_date'});o['rank']=o.groupby('date').score.rank(ascending=False,method='max').astype(int)
o=o.sort_values(['date','rank','ticker'])
assert o.date.nunique()==82 and o.ticker.nunique()==149 and not o.duplicated(['date','ticker']).any()
assert (o.groupby('date')['rank'].min()==1).all() and (o['rank']==2).sum()==82
print(o.shape,flush=True)
o.to_csv(T/'rank.new',index=False)
(T/'rank.new').replace(T/'rank.csv')
