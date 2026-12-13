"""HF01. Fit on matured labels only. The order and parameters of R01 and T2 are unchanged."""
from setup_data import *
import rank_study as rs, stima as t2, ranking
from ranking import FIELDS
def weights(p):
 return 1/(3*p.groupby('market').date.transform('nunique')*p.groupby(K).date.transform('size')).to_numpy()
def read(models):
 z=t2.rose().query("date<@D").reset_index(drop=True)
 uu=select_panel()
 assert z[H].equals(uu[H])
 fields={}
 for m in models:
  v=np.load('tmp/'+m+'.npy')
  assert len(v)==len(z) and np.isfinite(v).all() and (v[:,1]>=-1).all()
  z[m]=v[:,1]; z[m+'_width']=v[:,2]-v[:,0]
  fields[m]=[m,m+'_width']
  z[m+'_q10']=v[:,0];z[m+'_q90']=v[:,2]
 if set(['exa','large','chr'])<=set(models):
  k=['exa','large','chr']
  z['mix']=z[k].mean(axis=1);z['dispersion']=z[k].std(axis=1,ddof=0)
  fields['mix']=sum((fields[n] for n in k),[])+['dispersion']
 lab=t2.etichette(z)
 z=z.merge(lab,on=H,validate='1:1')
 calendar=t2.rose()[K].drop_duplicates().sort_values(K)
 calendar['month_end']=calendar.groupby('market').date.shift(-1)
 z=z.merge(calendar,on=K,validate='m:1')
 for m,g in z.groupby('market'):
  with np.load(P/'corrette'/f'{m}.npz') as raw:
   days=pd.DatetimeIndex(raw['dates'])
   ti=pd.Index(raw['names']).get_indexer(g.ticker); left=days.get_indexer(g.date); right=days.get_indexer(g.month_end)
   assert min(ti)>=0 and min(left)>=0
   op,vol=raw['open'],raw['volume']
   valid=(right>=0)&(op[left,ti]>0)&(op[right,ti]>0)
   z.loc[g.index,'monthly']=np.where(valid,op[right,ti]/op[left,ti]-1,np.nan)
   z.loc[g.index,'volume_ok']=valid&(vol[left,ti]>0)&(vol[right,ti]>0)
 z['monthly_valid']=z.groupby(K).volume_ok.transform('all')
 rs.ROSTER=S/'p01_caratteristiche.csv.gz'
 universe,raw,returns,fits=rs.read_inputs()
 a=rs.prepare_actions(raw,universe)
 labels,support=rs.outcomes(a,returns)
 a=a[a.date<D].copy().reset_index(drop=True)
 cols=sorted(set(sum(fields.values(),[])))
 z=z.merge(universe[H+FIELDS],on=H,how='left',validate='1:1')
 assert np.isfinite(z[z.in10][FIELDS]).all().all()
 a[cols]=(rs.paired(a,z,'challenger',cols)-rs.paired(a,z,'old',cols)).mask(a.action.eq(0),0)
 assert a[cols].notna().all().all()
 return z,fields,a,labels,support,fits

def train(all_data,until=D,only=None):
 z,fields,a,labels,support,fits=all_data
 z=z[z.date<=until].copy()
 a=a[a.date<=until].copy()
 blocks=[]; stocks=[]; models=[]; allcols=sorted(set(sum(fields.values(),[])))
 for q,g in z.loc[z.date>=B].groupby(z.date.dt.to_period('Q')):
  if only is not None and q!=only:continue
  cut=q.start_time
  # The R01 standardizer is frozen for the eight original fields.
  ref=fits.loc[fits.quarter==str(q)].iloc[0]
  assert ref.status=='ok' and ref.start==cut and ref.latest_available<cut
  sd=ref[['sd_'+c for c in FIELDS]].to_numpy(float)
  valid=support[(support.available<cut)&(support.end<cut)&support.train_support]
  t=z[(z.end+pd.Timedelta(days=1)<=cut)&z.valid].copy()
  assert min(t.groupby('market').date.nunique().reindex(M,fill_value=0))>=12
  assert min(valid.groupby('market').date.nunique().reindex(M,fill_value=0))>=12
  w=weights(t)
  assert abs(w.sum()-1)<1e-12
  local=t.groupby(K).y.mean().groupby('market').mean()
  out=g.copy()
  out['local']=g.market.map(local); out['level']=(out.local+local.mean())/2
  out['orig_score']=-g.position
  active=a[a.date.dt.to_period('Q').eq(q)].copy().reset_index(drop=True)
  train=a.merge(valid[K],on=K,validate='m:1')
  train_labels=labels.merge(valid[K],on=K,validate='m:1')
  tr=rs.standardize_differences(train,sd)
  fixed=active[rs.ACTIONS+['cost_ok']].copy()
  fixed['fit']=True;fixed['latest']=max(t.end.max(),valid.end.max(),ref.latest)
  fixed['quarter']=str(q)
  assert fixed.latest.max()<cut
  # Both arms use the same train-only scale for the new inputs.
  def scale(c):
   values=np.ascontiguousarray(t[c],dtype=float)
   return np.sqrt(w@((values-w@values)**2))
  scales=pd.Series({c:scale(c) for c in allcols}).replace(0,1.)
  tr[allcols]=train[allcols]/scales
  dy=(t.y-t.groupby(K).y.transform('mean')).to_numpy()
  tx=(t[allcols]-t.groupby(K)[allcols].transform('mean'))/scales
  gx=(g[allcols]-g.groupby(K)[allcols].transform('mean'))/scales
  for model,cols in {'':[],**fields}.items():
   suffix='_'+model if model else ''
   b=t2.regressione(np.column_stack([t[t2.X],tx[cols]]),dy,w)
   out['T2'+suffix]=out.level+np.column_stack([g[t2.X],gx[cols]])@b
   beta,cert,_=ranking.train_rank(tr,train_labels,fields=FIELDS+cols)
   # R01 values are only comparable within the current section.
   out['R01'+suffix]=np.column_stack([g[FIELDS].to_numpy()/sd,g[cols].div(scales[cols])])@beta
   for label,vec,count,features in [('T2',b,t.groupby(K).ngroups,t2.X),('R01',beta,len(valid),FIELDS)]:
    models.append(dict(quarter=str(q),arm=label+suffix,n=count,latest=fixed.latest.max(),gap=cert['gap'] if label=='R01' else np.nan,
      **dict(zip(features+cols,vec)),**{'sd_'+s:scales[s] for s in cols}))
  arms=list(fields)+[k+s for k in ['T2','R01'] for s in ['']+['_'+name for name in fields]]
  gross=rs.paired(active,out,'challenger',arms)-rs.paired(active,out,'old',arms)
  fixed[arms]=gross.mul(active.weight,axis=0).mask(active.action.eq(0),0.)
  assert np.isfinite(fixed[arms]).all().all()
  blocks.append(fixed);stocks.append(out);print(q,len(fixed),flush=True)
 scores=pd.concat(blocks,ignore_index=True);stock=pd.concat(stocks,ignore_index=True)
 return scores,stock,pd.DataFrame(models),arms

def check(scores,stock):
 checks=[]
 for arm,path,key in [('R01',S/'r01_previsioni.csv.gz','r01_gross'),('T2',T/'t02_azioni.csv.gz','r01_gross')]:
  comp=pd.read_csv(path,parse_dates=['date'],float_precision='round_trip')
  compare=scores.merge(comp[rs.KEY+[key,'cost','veto','weight']],on=rs.KEY,validate='1:1')
  assert len(compare)==len(scores)
  for col in ['cost','weight','veto']:assert np.allclose(compare[col+'_x'],compare[col+'_y'],atol=1e-12,rtol=0,equal_nan=True)
  err=abs(compare[arm]-compare[key]).max()
  print(arm,'check',err,flush=True)
  assert err<1e-8
  checks.append(dict(arm=arm,n=len(compare),max_difference=err))
 comp=pd.read_csv(T/'t02_previsioni.csv.gz',parse_dates=['date'])
 diff=stock.merge(comp[H+['pred']],on=H,validate='1:1')
 assert len(diff)==len(stock) and abs(diff.pred-diff.T2).max()<1e-12
 return pd.DataFrame(checks)
if __name__=='__main__':
 models=sys.argv[1:] or ['chr','toto','exa','large']
 args=read(models)
 scores,stock,fits,arms=train(args)
 check(scores,stock).to_csv('results/parita_ml.csv',index=False)
 for arm in arms:
  a=scores.drop(columns=arms).copy()
  a['r01_gross']=scores[arm];a['r01']=scores[arm]-a.cost
  a.to_pickle('tmp/score_'+arm+'.pkl')
 scores.to_pickle('tmp/scores.pkl');stock.to_pickle('tmp/stock.pkl')
 fits.to_csv('results/fit.csv',index=False)
 Path('tmp/arms.json').write_text(__import__('json').dumps(arms))
