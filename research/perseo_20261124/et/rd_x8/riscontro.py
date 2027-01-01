from core import *
import json
rows=[]
for m in ['TR','USA','EU']:
    for h in (5,21):
        key=f'tc_{m}_{h}'
        raw=(P/(key+'.json')).read_bytes();ans=(P/(key+'_out.json')).read_bytes()
        v=json.loads(json.loads(ans)['content'][0]['text'])
        y=np.load(P/f'{m}_X7_{h}_c1_00.npz')['R_v'];r=y[1:]/y[:-1]-1
        np.testing.assert_array_equal(r,json.loads(raw)['returns'])
        a=np.array([(y[-1]/y[0])**(252/len(r))-1,(y/np.maximum.accumulate(y)-1).min(),r.std(ddof=1)*np.sqrt(252),r.mean()/r.std(ddof=1)*np.sqrt(252)])
        b=np.array([v[k] for k in ('annualized_return','max_drawdown','annualized_volatility','sharpe_annualized_naive')])
        np.testing.assert_allclose(a,b,rtol=0,atol=1.e-9)
        rows.append(dict(area=m,H=h,versione=v['_method']['release'],n=len(r),annuo252=b[0],dd=b[1],vol252=b[2],sharpe=b[3],errore=abs(a-b).max(),richiesta=hashlib.sha256(raw).hexdigest(),risposta=hashlib.sha256(ans).hexdigest()))
save(rows,'tc')
