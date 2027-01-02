"""Richieste numeriche prive di etichette e confronto dei risultati TradingCalc."""
from pathlib import Path
import numpy as np,pandas as pd,json,sys,hashlib
tc=Path("private/tc")
tc.mkdir(exist_ok=True)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
for m in ['TR','USA','EU']:
    for k in ['Z','I150','G6B','R','L']:
        d=np.load('private/'+m+('_base.npz' if k in ['Z','I150','G6B'] else '_test.npz'))
        for sc in ['c1','c2']:
            y=d[sc+k];r=np.diff(y)/y[:-1]
            req={'returns':r.tolist(),'periods_per_year':252,'mar':0,'benchmark_sharpe':0}
            p=tc/(m+'_'+k+'_'+sc+'.json')
            p.write_text(json.dumps(req,separators=(',',':')))
if len(sys.argv)>1:
    rows=[]
    for f in sorted(tc.glob('*_out.json')):
        m,k,sc,_=f.stem.split('_')
        q=tc/(f.stem[:-4]+'.json')
        ans=json.loads(f.read_text());assert not ans['isError']
        a=json.loads(ans['content'][0]['text'])
        y=np.load('private/'+m+('_base.npz' if k in ['Z','I150','G6B'] else '_test.npz'))[sc+k]
        r=np.diff(y)/y[:-1]
        assert a['n']==len(r)
        np.testing.assert_array_equal(r,json.loads(q.read_text())['returns'])
        check={'max_drawdown':(y/np.maximum.accumulate(y)-1).min(),'annualized_volatility':r.std(ddof=1)*np.sqrt(252),
            'sharpe_annualized_naive':r.mean()/r.std(ddof=1)*np.sqrt(252),
            'annualized_return':(y[-1]/y[0])**(252/len(r))-1}
        err=max(abs(v-a[j]) for j,v in check.items())
        rows.append(dict(area=m,sc=sc,mod=k,n=len(r),**{j:a[j] for j in check},errore=err,req=digest(q),res=digest(f)))
    assert len(rows)==30
    print('Max error',max(r['errore'] for r in rows))
    pd.DataFrame(rows).to_csv('pr2/out/tc.csv',index=False,float_format='%.13g')
    assert all(r['errore']<1e-10 for r in rows)
