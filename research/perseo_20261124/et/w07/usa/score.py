import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import sys,json,zipfile,hashlib
from pathlib import Path
src=Path('olc16_contextual_rank_20261102');sys.path.insert(0,str(src/'src'))
from context_model import predict_weights,PRIOR
from core import leadership,benchmark_context
from revalue_memory import revalue
from ranking_core import score
import numpy as np,pandas as pd
out=Path('results')
one=Path('OLC100_FORWARD_TOP2_20261112')
def read(p,date='signal_date',**kw): return pd.read_csv(p,float_precision='round_trip',parse_dates=[date],**kw)
def z(name):return zipfile.ZipFile(next(Path('inputs').rglob(name+'*.zip')))
def tab(b,f):return read(b.open(f),compression='gzip')
key=['signal_date','ticker']
H=z('OLC14');pre='olc14_fitted_ranking_20261101/results/'
base_exit=[];B=z('OLC08')
rs=[]
for v in json.loads(H.read(pre+'INPUT_AUDIT.json')):
 assert pd.Timestamp(v['max_exit'])<pd.Timestamp(v['cutoff'])
 base_exit.append(['OLC14',v['market'],v['year'],v['max_exit'],v['rows']])
for y in range(2019,2027):
 p=f'fits/USA/BASE/{y}/';v=json.loads(B.read(p+'audit.json'))
 assert pd.Timestamp(v['last_exit_return'])<pd.Timestamp(y,1,1)
 base_exit.append(['OLC08','USA',y,v['last_exit_return'],v['n_return_train']])
 rs.append(tab(B,p+'predictions.csv.gz'))
pd.DataFrame(base_exit,columns='base mercato anno ultimo_esito righe'.split()).to_csv(out/'date_base.csv',index=False)
r=pd.concat(rs);assert (pd.to_datetime(r.source_date)<=r.signal_date).all()
def rank(x,col):return x.groupby('signal_date')[col].rank(pct=True)
r2=read(one/'USA_RETURN125_EXACT_SOURCE_SCORES_2026.csv').rename(columns={'raw_score':'RETURN_RAW','RETURN_PCT':'RETURN'})
r=pd.concat([r,r2[r2.signal_date>'2026-06-30']]);r['ret']=rank(r,'RETURN_RAW')
assert np.allclose(r['ret'],r.RETURN,equal_nan=True)
cols=['C21','C42','C63'];raw=[a+'_'+b for a in cols for b in ('ET','XGB')]
def build(m):
 frames=[tab(H,pre+f'{m}_S{s}_HEAD_FORECASTS.csv.gz').sort_values(key).reset_index(drop=True) for s in [101,211,307]]
 assert all(f[key].equals(frames[0][key]) for f in frames)
 x=frames[0][key].copy()
 x[raw]=np.stack([f[raw].values for f in frames]).mean(0)
 if m=='USA':
  x2=read(one/'USA_OLC14_FIVE_HEADS_SCORES_2026.csv')
  x2=x2[key+[a+'_RAW' for a in raw]];x2.columns=key+raw
  x=pd.concat([x,x2[x2.signal_date>'2026-06-30']],ignore_index=True)
 for a in cols:x[a]=.6*rank(x,a+'_ET')+.4*rank(x,a+'_XGB')
 hist=read(src/'inputs'/f'{m}_FITTING_FRAME.csv.gz')
 check=hist.merge(x,on=key,validate='1:1',how='left',suffixes=('_hist',''))
 for a in cols: np.testing.assert_allclose(check[a].where(check.RETURN.notna()),check[a+'_hist'],atol=1e-14)
 if m=='USA':
  x=x.merge(r[key+['ret']],on=key,validate='1:1')
  assert len(x)==len(r)
  np.testing.assert_allclose(x[x.signal_date<='2026-06-30'].ret,hist.RETURN,atol=1.e-14)
 else:x=x.merge(hist[key+['RETURN']].rename(columns={'RETURN':'ret'}),on=key,validate='1:1')
 x=x[x.ret.notna()].sort_values(key)
 close=read(src/'inputs'/f'{m}_BENCHMARK_CLOSE.csv','date').set_index('date').close
 if m=='USA':
  newer=read('quotes/USA_SPY.csv','date').set_index('date').adj_close
  close=pd.concat([close,newer])
 ctx=benchmark_context(close)
 ref=read(src/'inputs'/'GATE_PANEL.csv','date').query("market==@m").set_index('date')
 if m=='USA':ref=pd.concat([ref,read(one/'USA_FORWARD_CONTEXT.csv').set_index('signal_date')])
 G=[];prev=pd.Series(dtype=float);diff=[]
 for d,g in x.groupby('signal_date'):
  z=g[cols].values
  anchor=score(z,PRIOR) if d<=pd.Timestamp('2026-06-30') else .45*z[:,0]+.35*z[:,1]+.2*z[:,2]
  now=pd.Series(anchor,index=g.ticker)
  before=ctx.loc[:d]
  C=before[['trend126','vol_ratio']].iloc[-1].tolist() if len(before) else [np.nan,np.nan]
  C=np.array(C+[leadership(now,prev)])
  v=ref.loc[d,['trend126','vol_ratio','leadership']].astype(float).values
  diff.append([m,d,*(C-v)])
  assert np.allclose(C,v,atol=1e-10,equal_nan=True),(m,d,C,v)
  prev=now
  G.append(dict(date=d,z=z,anchor=anchor,x=C,tickers=g.ticker.values,r=g.ret.values))
 return G,diff
usa,da=build('USA');eu,db=build('EU')
pd.DataFrame(da+db,columns='area data trend volatilita leadership'.split()).to_csv(out/'contesto.csv',index=False)
models=json.loads((out/'fitted.json').read_text())
betas=[predict_weights(models[str(g['date'].year)],g['x']) if g['date'].year>=2021 else PRIOR for g in usa]
vals=revalue(usa,betas)
for i,g in enumerate(usa):
 j=max(0,i-2)
 again=revalue(usa[j:i+1],betas[j:i+1])[-1]
 np.testing.assert_array_equal(vals[i],again)
a=pd.concat(pd.DataFrame(dict(signal_date=g['date'],ticker=g['tickers'],score=.475*g['r']+.525*s)) for g,s in zip(usa,vals))
a.to_csv(out/'usa.csv.gz',index=False)
ref=pd.concat([read(next(Path('OLC99_Economic_Top10_20261112').rglob('USA_SCORES.csv.gz'))),read(one/'USA_OLC19_CONTEXTUAL_FORWARD_SCORES.csv')])[key+['TOP2_CONTEXT_REVALUE_FUSION']]
test=a.merge(ref,on=key,validate='1:1',how='outer')
assert test.notna().all().all()
test['err']=(test.score-test.TOP2_CONTEXT_REVALUE_FUSION).abs()
test['diff']=(rank(test,'score')!=rank(test,'TOP2_CONTEXT_REVALUE_FUSION')).astype(int)
print('OLC',len(test),test.err.max(),test['diff'].sum())
assert test.err.max()<1e-10 and not test['diff'].sum()
h=pd.concat(pd.read_csv(p,parse_dates=['date','score_date']) for p in sorted(Path('../workhist').glob('USACANDIDATI_20*.csv.gz')))
h=h[h.date<'2026-11-02'].rename(columns={'score':'archivio','score_date':'signal_date'})
x=h.merge(a,on=key,how='left',validate='1:1');assert (x.signal_date<x.date).all() and x.score.notna().all()
x['err']=(x.score-x.archivio).abs()
x['dif']=x.score.where(x.eligible).groupby(x.date).rank(method='max',ascending=False).fillna(0)!=x['rank'].fillna(0)
x.groupby(['date','signal_date']).agg(n=('score','size'),err=('err','max'),dif=('dif','sum')).reset_index().to_csv(out/'confronto.csv',index=False)
print('U76',len(x),x.date.nunique(),x.err.max(),x.dif.sum())
assert x.err.max()<1e-9 and not x.dif.sum()
