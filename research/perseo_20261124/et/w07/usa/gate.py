import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
from pathlib import Path
import numpy as np,pandas as pd,json
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge,LogisticRegression
from types import SimpleNamespace as NS
p=Path('u44_veto');src=(p/'veto.py').read_text()
START=pd.Timestamp('2026-07-01')
exec(src[src.index('WARMUP ='):src.index('@dataclass')]+src[src.index('class Estimate:'):src.index('class LiveVeto:')])
t=pd.read_csv(p/'results/RAMI.csv',parse_dates=['date','maturity'],float_precision='round_trip')
for j in ['native','rich']:t[j]=t[j].apply(lambda x:np.array(json.loads(x)))
np.testing.assert_allclose(t.u,.4*t.edge5+.6*t.edge_cycle+.25*t.delta_dd,atol=1.e-12)
sc=pd.read_csv('results/usa.csv.gz',parse_dates=['signal_date'],float_precision='round_trip')
s=sc.pivot(index='signal_date',columns='ticker',values='score').sort_index()
re=[]
for day,g in t[t.date<'2026-11-02'].groupby('date'):
 a=s[s.index<day].iloc[-1].sort_values(ascending=False)
 first,donor=a.values[:2]
 assert a.name<day
 for i in g.index:
  j=t.at[i,'ticker'];rank=a.index.get_loc(j)+1;rank=min(11,rank)
  vec=np.array([donor,first-donor,donor-a.iloc[2],donor-a.iloc[9],a[j],a[j]-donor,rank/10])
  err=np.abs(t.at[i,'native']-vec).max()
  assert err<1e-10,(day,j,err)
  re.append([day,a.name,j,rank,err])
  t.at[i,'native']=vec
  t.at[i,'rich'][:7]=vec
pd.DataFrame(re,columns='date segnale ticker rango scarto_massimo'.split()).to_csv('results/vettori.csv',index=False)
print('native',len(re),max(a[-1] for a in re),flush=True)
def build(g):
 ops=tuple(NS(name=x.action,index=x.destination,rich=x.rich,native=x.native,ticker=x.ticker) for x in g.itertuples())
 a=ops[0];return NS(rich=np.r_[a.rich[:4],a.rich[7:18]],native=a.native[:4],options=ops)
items={k:[build(g)] for k,g in t.groupby('day')}
ref=pd.read_csv(p/'results/PREVISIONI.csv',parse_dates=['date'],float_precision='round_trip')
res=[]
for dt in sorted(ref.date.unique()):
 if dt>=pd.Timestamp('2026-11-02'):continue
 h=t[t.date==dt];e=items[h.day.iloc[0]][0]
 past=t[t.maturity<min(dt,START)].copy()
 assert past.date.max()<dt and not past.is_partial.any()
 model=Predictor({k:items[k] for k in past.day.unique()},past)
 for name in MODEL_NAMES:
  chosen,weak,opts=model.choose(e,dt,name)
  block=ref[(ref.date==dt)&(ref.model==name)]
  assert len(opts)==len(block)
  for opt,score,harm in opts:
   f=block[(block.action==opt.name)&(block.ticker==opt.ticker)].iloc[0]
   res.append([dt,past.maturity.max(),name,opt.name,abs(f.score-score),abs(f.p_harm-harm),abs(f.p_weak-weak),int(f.chosen!=(chosen is opt)),int(chosen is opt)])
a=pd.DataFrame(res,columns='date ultimo modello tipo score danno veto difforme scelto'.split())
print(a.groupby('modello').agg({'date':['size','nunique'],'score':'max','danno':'max','veto':'max','difforme':'sum','scelto':'sum'}).to_string())
a.to_csv('results/veto.csv',index=False)
assert len(a)==1296 and a.difforme.sum()==0 and a[["score","danno","veto"]].max().max()<1.e-10
