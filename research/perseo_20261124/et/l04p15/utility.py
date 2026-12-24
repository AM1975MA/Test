from prepare import *
from scipy.stats import rankdata
from functools import lru_cache
import warnings
warnings.filterwarnings('ignore',message='All-NaN slice encountered')
subprocess.run(['sha256sum','--quiet','-c','p15/locked.sha256'],check=True)
@lru_cache(None)
def draws(n,L):
 rng=np.random.default_rng(1500+L)
 i=((rng.integers(0,n,(10000,(n+L-1)//L,1))+np.arange(L))%n).reshape(10000,-1)[:,:n]
 return np.stack([(i==j).sum(1) for j in range(n)],1).astype(float)
def interval(a,first):
 a=a.dropna();period=pd.period_range(first,'2026-10',freq='M')
 frame=a.groupby(pd.to_datetime(a.index).to_period('M')).agg(['sum','count']).reindex(period,fill_value=0)
 out=dict(n_dates=len(a),value=a.mean())
 for L in [3,6]:
  N,D=(draws(len(period),L)@frame.values).T
  good=D>0
  l,h=np.quantile(N[good]/D[good],[.025,.975]) if good.any() else (np.nan,np.nan)
  out.update({'undefined'+str(L):sum(~good),'lo'+str(L):l,'hi'+str(L):h})
 for yr in [2024,2025,2026]:
  if yr>=int(first[:4]):out['omit'+str(yr)]=a[pd.to_datetime(a.index).year!=yr].mean()
 return out
def auc(z):
 y=z.false.values==1;p=z.pred.values;n=sum(y);m=len(y)-n
 if n*m==0:return np.nan
 return (rankdata(p)[y].sum()-n*(n+1)/2)/(n*m)
def counts(f):
 return dict(n=len(f),dates=f.date.nunique(),valid=f.false.count(),false=(f.false==1).sum(),real=(f.false==0).sum(),rate=f.false.mean(),rate_date=f.groupby('date').false.mean().mean())
