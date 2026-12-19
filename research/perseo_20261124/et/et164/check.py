from fit import *
from scipy.stats import spearmanr
def audit(m):
 tr=pd.read_csv(D/f'train_{m}.csv');cal=pd.read_csv(D/f'calendar_{m}.csv')
 score=pd.read_csv(D/f'daily_{m}.csv.gz')
 assert len(tr)==34 and (tr.n.diff().dropna()>0).all() and (tr.last_mature<tr['first']).all()
 P=np.load(D/f'pred_{m}.npy',mmap_mode='r')
 assert len(P)==tr.predictions.sum()
 t=0;ys=[];ts=[];xx=[];e=0
 for j in range(58):
  p=np.load(D/f'{m}{j}.npz');x=p['X'];y=p['Y'];day=p['day']
  assert abs(y[:,0]-y[:,1:].sum(1))[np.isfinite(y[:,0])].max()<1e-10
  if j>=24:
   train=(np.concatenate(ts)+4<day.min())&np.isfinite(np.concatenate(ys))
   assert train.sum()==tr.n.iloc[j-24]
   if j==24:
    A=np.vstack(xx)[train].astype(float)
    expected=np.nanmean(A,axis=0)
    A=np.where(np.isfinite(A),A,expected)
    std=A.std(0).clip(1e-9);A=(A-expected)/std
    b=np.concatenate(ys)[train];w=np.linalg.solve(A.T@A+.01*len(A)*np.eye(56),A.T@(b-b.mean()))
    forecast=np.nan_to_num((x-expected)/std)@w+b.mean()
    e=np.max(abs(forecast-P[t:t+len(x),4,0]));assert e<1e-6,e
   ix=(day==day.min())&np.isfinite(y[:,0])
   if ix.sum()>1:
    test=spearmanr(P[t:t+len(x),4,0][ix],y[ix,0]).statistic
    assert abs(test-score.query("model=='all' and j==@j and a==0").total.iloc[0])<1e-9
   t+=len(x)
  else:xx.append(x)
  ts.append(day);ys.append(y[:,0])
 v=pd.read_csv(D/f'variance_{m}.csv').sum()
 assert v.valid==cal.iloc[24:].valid.sum()
 print(m,len(P),int(v.valid),int(cal.n.sum()),'first fit max error',e)
for m in ['USA','EU','TR']:audit(m)
