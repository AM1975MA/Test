import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
p=Path('privati/tc')
rows=[]
with np.load('privati/patrimoni.npz') as z:
 for i,name in enumerate(json.loads((p/'serie.json').read_text())):
  y=z[name];req=p/f'in{i}.json';res=p/f'out{i}.json';params=json.loads(req.read_text())
  r=y[1:]/y[:-1]-1;np.testing.assert_equal(r,params['returns'])
  report=json.loads(json.loads(res.read_text())[0]['text'])
  assert report['n']==len(r) and len(r)==1741
  keys=['annualized_return','annualized_volatility','sharpe_annualized_naive','max_drawdown']
  v=[(y[-1]/y[0])**(252/len(r))-1,r.std(ddof=1)*np.sqrt(252),r.mean()/r.std(ddof=1)*np.sqrt(252),np.min(y/np.maximum.accumulate(y)-1)]
  err=max(abs(x-report[k]) for k,x in zip(keys,v))
  assert err<=1.e-7
  rows.append(dict(serie=name,sedute=len(r),**{k:report[k] for k in keys},errore=err,richiesta=hashlib.sha256(req.read_bytes()).hexdigest(),risposta=hashlib.sha256(res.read_bytes()).hexdigest()))
b=pd.DataFrame(rows);b.to_csv('out/tradingcalc.csv',index=False)
print(len(b),b.errore.max(),[k for k in report if 'ver' in k]);print(b.iloc[:,:6].round(5).to_string(index=False))
