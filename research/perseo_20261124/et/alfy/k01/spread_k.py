from common_k import *
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
def estimate(x,prefix=''):
 scores=[];preds=[]
 assert (x.date<pd.to_datetime(x.day)).all()
 for (m,ven),z in x.groupby(['market','venue']):
  z=z.copy()
  z['logvol']=np.log(z.sd);z['logadv']=np.log(z.adv);z['logprice']=np.log(z.price)
  z['logrange']=np.log(z.daily_range.clip(lower=1.e-7));z['logar']=np.log1p(z.ar)
  feats='logvol logadv logprice logrange logar'.split()
  assert np.isfinite(z[feats]).all().all()
  a=z[(z.day==z.day.min())&z.measured.notna()];b=z[z.day==z.day.max()].copy()
  if len(a)<10:
   print('insufficient',m,ven,len(a));continue
  assert a.day.max()<b.day.min()
  model=make_pipeline(StandardScaler(),Ridge(alpha=10.))
  model.fit(a[feats],np.log1p(a.measured));b['ridge']=np.maximum(0,np.expm1(model.predict(b[feats])))
  b['flat']=a.measured.median();b['new']=~b.asset.isin(a.asset)
  preds.append(b)
  for label,h in [('all',b),('new',b[b.new]),('seen',b[~b.new])]:
   q=h.dropna(subset=['measured'])
   row=dict(market=m,venue=ven,subset=label,train=len(a),day=b.day.min(),eligible=len(h),test=len(q),actual=q.measured.median(),depth=q.depth.gt(0).sum())
   for key in ['ar','flat','ridge']:
    err=q[key]-q.measured
    row.update({key+'_mae':err.abs().mean(),key+'_medae':err.abs().median(),key+'_bias':err.median(),key+'_rho':q[key].corr(q.measured,method='spearman') if q[key].nunique()>1 and len(q)>2 else np.nan})
   scores.append(row)
 pd.concat(preds,ignore_index=True).to_parquet(P/(prefix+'quote_predictions.parquet'),index=False)
 out=pd.DataFrame(scores)
 out.to_csv(R/(prefix+'spread_test.csv'),index=False)
 print(out[out.subset=='all'][['market','venue','train','eligible','test','actual','ar_mae','flat_mae','ridge_mae']].round(3).to_string(index=False))
