"""EQ19. OLC14 on original 42 columns; OLC08 BASE on 125. No inherited scores or fitted weights."""
import sys,os,hashlib,time,multiprocessing as mp
sys.path.insert(0,'u19')
from paths19 import *
import numpy as np,pandas as pd,json,xgboost as xgb
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.impute import SimpleImputer
from compact21_return_v1.core import recipe,prepare_targets,native_x
T=Path('tmp19');K=['signal_date','ticker']
FP=json.loads((DATA/'FEATURES.json').read_text())
P=json.loads((SRC/'olc14_fitted_ranking_20261101/parents/olc11/inputs/PARENT_PARAMETERS.json').read_text())
H={m:pd.read_pickle(DATA/f'{m}_HYBRID.pkl').sort_values(K).reset_index(drop=True) for m in ['USA','EU']}
C=pd.read_pickle(DATA/'USA_COMPACT.pkl').sort_values(K).reset_index(drop=True)
def fit(pair):
 m,y=pair;cut=pd.Timestamp(y,1,1); end=pd.Timestamp(y+1,1,1);t=time.time()
 if m=='NDCG':
  c=C[C.eligible];train=c[(c.signal_date<cut)&(c.exit_date_21<cut)&c.fwd_ret_21.notna()]
  train=train[train.groupby('signal_date').ticker.transform('size')>=2]
  pred=c[(c.signal_date>=cut)&(c.signal_date<end)]
  if y==2026:pred=pd.concat([pred,pd.read_pickle(T/'rank_extc')[lambda a:a.eligible]])
  o=pred[K].copy();last=train.exit_date_21.max()
  params,nround,seeds=recipe('RETURN_RANK_NDCG');labels,groups,_=prepare_targets(train,'RETURN_RANK_NDCG')
  d=xgb.QuantileDMatrix(native_x(train),label=labels,nthread=1);d.set_group(groups)
  xp=xgb.DMatrix(native_x(pred),nthread=1)
  vals=[xgb.train(dict(params,seed=seed,nthread=1),d,num_boost_round=nround).predict(xp) for seed in seeds]
  o['raw']=np.mean(vals,axis=0);o['RETURN']=o.groupby('signal_date').raw.rank(pct=True)
 else:
  h=H[m];ok=h.signal_date.lt(cut)
  for n in (21,42,63):ok &=h[f'exit_date_{n}'].lt(cut)&np.isfinite(h[f'target_rank_{n}'])&np.isfinite(h[f'fwd_ret_{n}'])
  train=h[ok.groupby(h.signal_date).transform('all')]
  pred=h[(h.signal_date>=cut)&(h.signal_date<end)]
  if y==2026 and m=='USA':pred=pd.concat([pred,pd.read_pickle(T/'rank_exth')])
  o=pred[K].copy();last=train.exit_date_63.max()
  def X(h):return h[FP['HYBRID']].replace([np.inf,-np.inf],np.nan).to_numpy(float)
  imp=SimpleImputer(strategy='median',keep_empty_features=True)
  x=imp.fit_transform(X(train));xp=imp.transform(X(pred))
  for n in (21,42,63):
   target=train[f'target_rank_{n}'].to_numpy()**1.5
   val=0.
   for fam,model,w in [('ET',ExtraTreesRegressor,.6),('XGB',xgb.XGBRegressor,.4)]:
    vals=[model(**dict(P[fam],n_jobs=1,random_state=seed)).fit(x,target).predict(xp).astype(float) for seed in (101,211,307)]
    key=f'C{n}_{fam}';o[key]=np.mean(vals,axis=0);val+=w*o.groupby('signal_date')[key].rank(pct=True)
   o[f'C{n}']=val
 assert last<cut<=o.signal_date.min()
 o.to_pickle(T/f'rank{m}{y}')
 row=dict(area=m,anno=y,righe=len(train),gruppi=train.signal_date.nunique(),ultima_uscita=str(last.date()),previsioni=len(o),campione=hashlib.sha256(train[K].to_csv(index=False).encode()).hexdigest())
 print(time.time()-t,row,flush=True)
 (T/f'rank{m}{y}.json').write_text(json.dumps(row))
if __name__=='__main__':
 pairs=[(m,y) for y in range(2019,2027) for m in ['USA','EU','NDCG'] if not(m=='EU' and y==2026)]
 with mp.get_context('fork').Pool(6) as pool:pool.map(fit,[x for x in pairs if x[0] in sys.argv and not (T/f'rank{x[0]}{x[1]}.json').exists()],chunksize=1)
