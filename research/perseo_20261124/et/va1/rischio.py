from pathlib import Path
import numpy as np,pandas as pd,json,sys
D=Path('pv/riscontro');D.mkdir(exist_ok=True)
def main(write=False):
    v=[]
    for m in ['TR','USA','EU']:
        t=np.load('pv/'+m+'_dates.npz')['mo'][24]
        with np.load(f'pv/paths/{m}_FULL.npz') as b:
            for p in ['Z','netto','tre']:
                name=m+'_'+p
                y=b[json.loads(str(b['alias']))['c1'+p]][t:]
                r=y[1:]/y[:-1]-1
                request=dict(returns=r.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
                path=D/(name+'.json')
                if write:
                    path.write_text(json.dumps(request));continue
                assert request==json.loads(path.read_text())
                a=json.loads((D/(name+'_esito.json')).read_text())
                i=a.get('result',a)
                stats=dict(annualized_return=(y[-1]/y[0])**(252/len(r))-1,annualized_volatility=r.std(ddof=1)*np.sqrt(252),max_drawdown=(y/np.maximum.accumulate(y)-1).min(),sharpe_annualized_naive=r.mean()/r.std(ddof=1)*np.sqrt(252))
                delta=max(abs(i[k]-u) for k,u in stats.items())
                assert delta<1e-10,(stats,i)
                v.append(dict(area=m,metodo=p,sc='c1',n=len(r),errore=delta,**stats))
    if not write:
        v=pd.DataFrame(v);v.to_csv('va/out/riscontro.csv',index=False,float_format='%.12g');print(v.to_string(index=False))
if __name__=='__main__':main('--prepara' in sys.argv)
