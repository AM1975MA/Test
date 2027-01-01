"""G8H TC. Esportazione minima e confronto con le risposte numeriche archiviate."""
import json,sys,numpy as np,pandas as pd,hashlib
from pathlib import Path
p=Path('g8priv/tcrq');p.mkdir(exist_ok=True)
def cases():
    for m in ['TR','USA','EU']:
        with np.load(f'g8priv/{m}_orizzonti.npz') as z:
            for lag in (1,2):
                for cap in (10,1):
                    yield m,lag,cap,z[('c' if cap==10 else 'v')+str(lag)+'RQ']
def export():
    for i,(_,_,_,v) in enumerate(cases()):
        t=dict(returns=(v[1:]/v[:-1]-1).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
        (p/f'in{i}.json').write_text(json.dumps(t,separators=(',',':'))+'\n')
if __name__=='__main__' and sys.argv[1]=='export':export()
def compare():
    df=pd.read_csv('g8/orizzonti.csv').query("modello=='RQ'").set_index(['area','scenario'])
    rows=[]
    for i,(m,lag,cap,v) in enumerate(cases()):
        t=json.loads((p/f'in{i}.json').read_text())
        r=np.array(t['returns']);np.testing.assert_array_equal(r,v[1:]/v[:-1]-1)
        pb=p/f'out{i}.json';a=json.loads(pb.read_text());z=json.loads(a[0]['text'])
        ann=(v[-1]/v[0])**(252/len(r))-1;vol=r.std(ddof=1)*np.sqrt(252)
        sh=r.mean()/r.std(ddof=1)*np.sqrt(252);dd=np.min(v/np.maximum.accumulate(v)-1)
        ref=df.loc[(m,('c' if cap==10 else 'v')+str(lag))]
        np.testing.assert_allclose([v[-1],dd],[ref.finale,ref.calo/100],rtol=1.e-10)
        values=[z[k] for k in ['annualized_return','annualized_volatility','sharpe_annualized_naive','max_drawdown']]
        delta=max(abs(np.array(values)-[ann,vol,sh,dd]))
        assert z['n']==len(r) and delta<=1.e-7
        rows.append(dict(area=m,ritardo=lag,limite=cap,sedute=len(r),finale=v[-1],CAGR_civile_pct=100*np.expm1(np.log(v[-1]/v[0])*365.2425/float((np.load('sim8/'+m+'_mercato.npz')['days'][-1]-np.load('sim8/'+m+'_mercato.npz')['days'][0])/np.timedelta64(1,'D'))),ann252=values[0],vol=values[1],sharpe=values[2],calo=values[3],errore_max=delta))
    pd.DataFrame(rows).to_csv('g8/controllo_rq.csv',index=False,float_format='%.12g')
if __name__=='__main__' and sys.argv[1]=='compare':compare()
