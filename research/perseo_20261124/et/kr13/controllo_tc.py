from pathlib import Path
import numpy as np,pandas as pd,json,sys
D=Path('private')
def requests():
    for m in ['TR','USA','EU']:
        raw=pd.read_parquet(D/(m+'_nav.parquet')).query("data>='2024-07-01' and scenario=='c1' and base=='Z'")
        for k in ['Base','K75']:
            y=raw[raw.regola==k].sort_values('data').nav.to_numpy()
            yield m+'_'+k,dict(returns=(y[1:]/y[:-1]-1).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
if __name__=='__main__' and 'crea' in sys.argv:
    for key,req in requests():(D/(key+'.json')).write_text(json.dumps(req))
def compare():
    v=json.loads((D/'risposte.json').read_text())
    rows=[]
    for key,req in requests():
        a=v[key];x=np.asarray(req['returns'])
        nav=np.r_[1.,np.cumprod(1+x)]
        checks=dict(max_drawdown=(nav/np.maximum.accumulate(nav)-1).min(),
             annualized_volatility=x.std(ddof=1)*np.sqrt(252),
             sharpe_annualized_naive=x.mean()/x.std(ddof=1)*np.sqrt(252),
             annualized_return=nav[-1]**(252/len(x))-1)
        assert a['n']==len(x)
        for k,r in checks.items():
            assert abs(a[k]-r)<1.e-10
            rows.append(dict(serie=key,periodi=len(x),metrica=k,locale=r,tradingcalc=a[k],scarto=abs(a[k]-r)))
    df=pd.DataFrame(rows)
    df.to_csv('out/tradingcalc.csv',index=False,float_format='%.14g')
    print(len(rows),df.scarto.max())
if __name__=='__main__' and 'crea' not in sys.argv:compare()
