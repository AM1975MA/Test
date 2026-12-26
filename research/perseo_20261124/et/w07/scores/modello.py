"""W07 / U19 LOCAL. Eseguire esclusivamente sugli archivi originali verificati."""
import os,sys
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
sys.path.insert(0,'pkgs')
from pathlib import Path
import numpy as np,pandas as pd,joblib,xgboost as xgb,hashlib,json
from PERSEO_U40.unpack_scores import NumericFrame
P=Path('output');P.mkdir(exist_ok=True)
DATA=Path('data');KEYS=['market','signal_date','ticker']
FEATURES=json.loads((DATA/'FEATURES.json').read_text())
def load(f):
 with open(f,'rb') as h:return NumericFrame(h).load()
def panels(m):
 d={}
 for typ,t in [('RETURN','COMPACT'),('HYBRID','HYBRID')]:
  s=load(DATA/f'{m}_{t}.pkl')
  s['market']=m
  if typ=='RETURN': s=s[s.eligible]
  else:s=s[s[FEATURES[typ]].notna().sum(1)>0]
  assert not (s.source_date>s.signal_date).any()
  print(m,t,len(s),'missing source',s.source_date.isna().sum(),flush=True)
  d[typ]=s.sort_values(KEYS).reset_index(drop=True)
 return d
def calc(m):
 p=panels(m);res=[];qa=[]
 for year in range(2019,2027):
  r,h=[f[f.signal_date.dt.year==year] for f in p.values()]
  rx=r[FEATURES['RETURN']].to_numpy(float);rx[~np.isfinite(rx)]=np.nan
  hx=h[FEATURES['HYBRID']].to_numpy(float);hx[~np.isfinite(hx)]=np.nan
  dm=xgb.DMatrix(rx,nthread=1);out=[]
  for expert in (['EU','USA'] if m=='TR' and year<2021 else [m]):
   folder=Path(f'results/fits/{expert}_{year}');meta=json.loads((folder/'DONE.json').read_text());chk=json.loads((folder/'FINALIZED.json').read_text())
   assert meta['market']==expert and meta['year']==year and len(chk['models'])==28
   for f,sha in chk['models'].items():assert hashlib.sha256((folder/f).read_bytes()).hexdigest()==sha
   def predict(f,x):
    if f.suffix=='.joblib':return joblib.load(f).predict(x).astype(float)
    b=xgb.Booster(params={'nthread':1});b.load_model(f);return b.predict(x).astype(float)
   rp=r[KEYS].copy();rp['RETURN_RAW']=np.mean([predict(folder/f'RETURN_{seed}.ubj',dm) for seed in [101,202,303]],axis=0)
   rp['RETURN']=rp.groupby(KEYS[:2]).RETURN_RAW.rank(pct=True)
   xx=joblib.load(folder/'IMPUTER.joblib').transform(hx);hd=xgb.DMatrix(xx,nthread=1);hp=h[KEYS].copy()
   for head in ['C21','C42','C63','ORIGINAL_P15']:
    for kind in ['ET','XGB']:
     values=[predict(folder/f'{head}_{kind}_{seed}.joblib',xx) if kind=='ET' else predict(folder/f'{head}_{kind}_{seed}.ubj',hd) for seed in [101,211,307]]
     col=f'{head}_{kind}';hp[col+'_RAW']=np.mean(values,axis=0);hp[col]=hp.groupby(KEYS[:2])[col+'_RAW'].rank(pct=True)
    hp[head]=.6*hp[f'{head}_ET']+.4*hp[f'{head}_XGB']
   result=rp.merge(hp,on=KEYS,validate='1:1');out.append(result)
   qa.append([m,year,expert,len(rp),len(hp),len(result),27]);print('inferenza',qa[-1],flush=True)
  res.append(pd.concat(out).groupby(KEYS,as_index=False).mean() if len(out)>1 else out[0])
 pd.concat(res).to_pickle(P/f'{m}.pkl')
 pd.DataFrame(qa,columns='area anno modello n_return n_hybrid n_finali predittori'.split()).to_csv(P/f'{m}_modelli.csv',index=False)
if __name__=='__main__':calc(sys.argv[1])
