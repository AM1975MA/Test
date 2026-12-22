"""Controlli passivi e funzioni di confronto comuni. Patrimonio prima degli ordini."""
from pathlib import Path
import numpy as np,pandas as pd
T=Path('tmpstock')
OUT=Path('stock/out')
d=pd.DatetimeIndex(pd.read_csv(OUT/'calendario.csv',parse_dates=['data']).data)
first=d.get_loc('2024-01-02')
m=np.flatnonzero(~d.to_period("M").duplicated()&(d.year>=2024))
anni=(d[-1]-d[first]).days/365.2425
assert len(m)==35 and m[0]==first and m[-1]==len(d)-1
def metric(v):
    assert np.isfinite(v[first:]).all() and (v[first:]>0).all()
    r=v[m[1:]]/v[m[:-1]]-1
    x=v[first:]
    dd=x/np.maximum.accumulate(x)-1
    return dict(finale=x[-1],cagr=(x[-1]/x[0])**(1/anni)-1,drawdown=-dd.min(),minimo=str(d[first+dd.argmin()].date()),
        sharpe=np.sqrt(12)*r.mean()/r.std(ddof=1),sortino=np.sqrt(12)*r.mean()/np.sqrt(np.mean(np.minimum(r,0)**2)),positivi=int((r>0).sum()))
def run():
    data=np.load(T/'prezzi.npz')
    q=np.load('tmp/prices_USA.npz')
    assert (q['dates']==data['dates']).all() and (d==data['dates']).all()
    sec=data['sector']
    op=data['O']
    jj,kk=np.where(~np.isfinite(op))
    assert len(jj)==2
    op[jj,kk]=data['C'][jj-1,kk]
    growth=op/op[first]
    spy=q['O'][:,list(q['tickers']).index('SPY')]
    bench=spy/spy[first]
    bysector={}
    stats=[]
    for s in sorted(set(sec)):
        panel=growth[:,sec==s]
        x=bysector[s]=panel.mean(axis=1)
        stats.append(dict(settore=s,titoli=panel.shape[1],**metric(10000*x),mediana_cagr=np.median(panel[-1]**(1/anni)-1),quota_positiva=np.mean(panel[-1]>1),quota_batte_SPY=np.mean(panel[-1]>bench[-1])))
    pd.DataFrame(stats).to_csv(OUT/'passivi_settore.csv',index=False)
    eq=growth.mean(axis=1)
    eq11=np.mean(list(bysector.values()),axis=0)
    nav=pd.DataFrame(dict(Equiponderato=eq,Settori=eq11,SPY=bench),index=d)*10000.
    assert np.max(abs(nav.iloc[first]-10000))<1e-8
    nav.iloc[first:].to_csv(T/'passivi_nav.csv',index_label='data')
    nav.iloc[m].pct_change().iloc[1:].to_csv(OUT/'passivi_mesi.csv',index_label='fine')
    res=pd.DataFrame({k:metric(nav[k].to_numpy()) for k in nav}).T
    res.to_csv(OUT/'passivi.csv',index_label='nome')
    a=growth[-1]**(1/anni)-1
    b=pd.DataFrame([dict(titoli=len(a),mediana_cagr=np.median(a),positivi=sum(a>0),battono_SPY=sum(growth[-1]>bench[-1]),peggiori_10pct=np.quantile(a,.1),migliori_10pct=np.quantile(a,.9),quota_guadagno_top10=np.sort(growth[-1]-1)[-10:].sum()/(growth[-1]-1).sum())])
    b.to_csv(OUT/'ampiezza.csv',index=False)
    print(res.to_string(),b.to_string(),sep='\n')
if __name__=='__main__': run()
