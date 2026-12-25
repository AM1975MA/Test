"""Stop preapertura ET08. Il ramo P ammette gli eventi da prezzi, senza consultare coppie o graduatorie."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.optimize import minimize
from scipy.special import softmax
T=Path('tmp12');R=Path('et208/conto');W=Path('workconto');W.mkdir(exist_ok=True)
model=Path('et12/code/stima08.py').read_text()
exec(model[model.index('PRE=['):model.index('POST=')]+model[model.index('def fit('):model.index('def build(')])
M=['USA','EU','TR']
def panels():
    rows=[]
    for m in M:
        a=np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')
        d=pd.DatetimeIndex(a['dates'])
        p=pd.read_csv(T/f'eventi{m}.csv',parse_dates=['date','fine'])
        k=d.get_indexer(p.date);j=p.id.values
        assert np.all(k>=0) and np.array_equal(d[k+5],p.fine)
        cl=a['close'];op=a['open']
        # Controllo dell'etichetta e della volatilità pre-evento su tutte le righe ammesse.
        v=np.diff(np.log(cl),axis=0,prepend=np.nan)
        known=np.cumsum(np.isfinite(v),axis=0)
        valid=(k>=127+max(0,d.get_loc('2020-01-02')-229))&np.isfinite(cl[k-1,j])&(known[k-1,j]-known[np.maximum(0,k-127),j]>=100)
        p=p[valid].copy();k=k[valid];j=j[valid]
        assert (d[k-1]<p.date).all()
        sigma=np.exp(p.log_sigma.to_numpy())
        lag=v[k[:,None]-np.arange(63,0,-1),j[:,None]]
        np.testing.assert_allclose(sigma,np.nanstd(lag,axis=1,ddof=1),rtol=1.e-8,atol=1.e-12)
        fill=np.minimum(op[k,j],.945*cl[k-1,j])
        gain=op[k+5,j]/fill-1
        np.testing.assert_array_equal(np.select([gain<=-sigma,gain>=sigma],[0,2],default=1),p.y)
        rows.append(p)
    return pd.concat(rows,ignore_index=True)
def train(panel,mo):
    t=panel[panel.fine<mo]
    assert (t.date<t.fine).all() and (t.fine<mo).all()
    if t.date.nunique()<40 or t.y.nunique()!=3:return t,None
    w=1/t.groupby('date').date.transform('size').values
    return t,fit(t[PRE].values,t.y.values,w)[:3]
def decision(X,s,alert,par):
    if par is None:return np.full_like(s,.055)
    v=predict(X,*par)
    wide=~alert&np.isfinite(s)&(v[...,0]-v[...,2]<.1)
    return np.where(wide,np.clip(s*3,.055,.12),.055)
def main():
    panel=panels()
    z=dict(np.load(T/'preTR.npz'));dates=pd.DatetimeIndex(np.load(T/'prices_TR.npz')['dates'])
    result=np.full((len(dates),z['X'].shape[1]+2),.055)
    rows=[]
    for mo in pd.date_range('2020-01-01','2026-10-01',freq='MS'):
        t,par=train(panel,mo)
        j=dates.to_period('M')==mo.to_period('M')
        y=decision(z['X'][j],z['sigma'][j],z['alert'][j],par)
        result[j,:-2]=y
        rows.append([mo,len(t),t.date.nunique(),t.fine.max(),par is not None,(y>.055).sum(),*([np.nan]*27 if par is None else par[2].ravel())])
    np.save(W/'dist_P.npy',result)
    df=pd.DataFrame(rows,columns='mese n date fine stimato distanze_ampliate'.split()+['b'+str(i) for i in range(27)])
    df.to_csv(R/'freno_P.csv',index=False)
    print(df.iloc[[0,1,-1],:6],flush=True)
    # Ad ogni taglio rifare il fit con il prefisso fisico e poi con gli esiti futuri adulterati.
    audit=[]
    for until in sorted(set([dates[i] for i in np.flatnonzero(~dates.year.duplicated())]+[pd.Timestamp('2024-06-14'),pd.Timestamp('2025-06-30')])):
        mo=until.to_period('M').start_time
        j=(dates>=mo)&(dates<=until)
        prefix=panel[panel.fine<=until].copy()
        corrupt=panel.copy();after=corrupt.fine>until
        corrupt.loc[after,PRE]=12345.;corrupt.loc[after,'y']=2
        for test,source in [('prefisso',prefix),('futuro',corrupt)]:
            t,par=train(source,mo)
            v=decision(z['X'][j],z['sigma'][j],z['alert'][j],par)
            np.testing.assert_array_equal(v,result[j,:-2])
            audit.append([test,until,mo,len(t),v.size,0])
    pd.DataFrame(audit,columns='test taglio mese n confronti errori'.split()).to_csv(R/'freno_test.csv',index=False)
if __name__=='__main__':main()
