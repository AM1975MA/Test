from pathlib import Path
import numpy as np,pandas as pd,sys,json,hashlib
t=Path(__file__).parent; p=t/'priv';out=t/'out';folder=p/'richieste2';folder.mkdir(exist_ok=True)
answers={} if 'prepara' in sys.argv else json.loads((p/'risposte2.json').read_text())
rows=[];seen={}
for m,entry in zip(['TR','USA','EU'],['F_PC','SoloP_A','T_A']):
    a=np.load(p/(m+'_modelli.npz'));b=np.load(p/'estensione'/(m+'_conti.npz'))
    for sc in ['c1','c2','s1','s2']:
        for name in ['V','D','ZV','ZD','F8M']:
            v=b[sc+'_'+entry+'_F8M'] if name=='F8M' else a[sc+'_'+name]
            ret=v[1:]/v[:-1]-1
            data=json.dumps(dict(returns=ret.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0),allow_nan=False)
            sha=hashlib.sha256(data.encode()).hexdigest();code=seen.setdefault(sha,str(len(seen)).zfill(3))
            (folder/(code+'.json')).write_text(data)
            if 'prepara' in sys.argv:continue
            u=answers[code];assert u['n']==len(ret)
            calc=np.array([u[k] for k in ('annualized_return','max_drawdown','annualized_volatility','sharpe_annualized_naive')])
            ex=np.array([(v[-1]/v[0])**(252/len(ret))-1,min(v/np.maximum.accumulate(v)-1),ret.std(ddof=1)*np.sqrt(252),ret.mean()/ret.std(ddof=1)*np.sqrt(252)])
            err=max(abs(calc-ex));assert err<1e-9
            rows.append(dict(area=m,scenario=sc,metodo=name,id=code,n=len(ret),ann252=calc[0],dd=calc[1],vol=calc[2],sharpe=calc[3],errore_max=err,sha256=sha))
if rows:pd.DataFrame(rows).to_csv(out/'tradingcalc2.csv',index=False,float_format='%.12g')
print(len(rows),len(seen))
