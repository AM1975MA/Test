"""Lettura diagnostica dei due interventi sugli stop con e senza nuovi ingressi. Stesse otto basi W39."""
from pathlib import Path
import numpy as np,pandas as pd
p=Path(__file__).resolve().parent
q=p/'privato'
def metric(v,d):
    y=(d[-1]-d[0]).days/365.2425
    rr=v[...,1:]/v[...,:-1]-1;dd=100*(v/np.maximum.accumulate(v,-1)-1.)
    cagr=100*((v[...,-1]/v[...,0])**(1/y)-1);loss=dd.min(-1)
    ds=np.minimum(0.,rr);risk=np.sqrt((ds*ds).mean(-1))
    return np.array([cagr,loss,cagr/-loss,rr.mean(-1)*np.sqrt(252)/risk]).T
if __name__=='__main__':
    ins=[];out=[];cnt=[]
    for f in sorted(q.glob('run_*.npz')):
        _,g,m=f.stem.split('_')
        with np.load(f) as a:
            d=pd.DatetimeIndex(a['dates']);vs=a['v'];names=a['nomi']
        fn=q/f'contesto_{g}_{m}.npz'
        if not fn.exists():
            with np.load(p.parent/f'W39/privato/dati_{g}_{m}.npz') as ar:
                np.savez_compressed(fn,v=ar['nav'][[4,5,6]])
        with np.load(fn) as u:base=u['v']
        np.testing.assert_equal(base[0],vs[list(names).index('RELATIVA')])
        q0=vs[list(names).index('QUALITA')]
        for k,r in [('RIENTRO',1),('STRETTO',2)]:
            v=vs[list(names).index(k)]
            a,b,c,z=metric(np.stack([base[0],base[r],q0,v]),d)
            for tag,line in [('base',a),('protezione',b),('ingressi',c),('insieme',z),('effetto_protezione',b-a),
                            ('effetto_ingressi',z-b),('interazione',z-b-c+a)]:
                out.append([m,g,k,tag,*line])
    t=pd.DataFrame(out,columns='area gruppo fattore prova CAGR maxDD Calmar Sortino'.split())
    for (m,k,z),s in t[t.gruppo!='FULL'].groupby(['area','fattore','prova']):
        if z not in ['effetto_protezione','effetto_ingressi','interazione']:continue
        d=s[['Calmar','Sortino']].values
        cnt.append([m,k,z,*s.iloc[:,4:].median(),(d>1.e-9).all(1).sum(),(d< -1.e-9).all(1).sum()])
    t.to_csv(q/'incrocio.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    t[t.gruppo=='FULL'].to_csv(p/'incrocio.csv',index=False,float_format='%.11g')
    pd.DataFrame(cnt,columns='area fattore prova med_CAGR med_maxDD med_Calmar med_Sortino migliori peggiori'.split()).to_csv(p/'incrocio_panieri.csv',index=False,float_format='%.11g')
