from base import *
from hashlib import sha256
keys=['annualized_return','annualized_volatility','sharpe_annualized_naive','max_drawdown']
rows=[]
for l in ['G7','P']:
 f=P/f'tc_in_{l}.json';g=P/f'tc_out_{l}.json';rep=json.loads(json.loads(g.read_text())[0]['text'])
 x=json.loads(f.read_text());r=np.array(x['returns']);assert rep['n']==len(r)==1741 and x['periods_per_year']==252
 y=np.cumprod(np.r_[1,1+r])
 vals=[y[-1]**(252/len(r))-1,r.std(ddof=1)*np.sqrt(252),r.mean()*np.sqrt(252)/r.std(ddof=1),min(y/np.maximum.accumulate(y)-1)]
 err=max(abs(rep[k]-v) for k,v in zip(keys,vals));assert err<1.e-10
 rows.append(dict(prova=l,n=len(r),**{k:rep[k] for k in keys},errore=err,richiesta=sha256(f.read_bytes()).hexdigest(),risposta=sha256(g.read_bytes()).hexdigest()))
write(pd.DataFrame(rows),out/'rischio.csv')
