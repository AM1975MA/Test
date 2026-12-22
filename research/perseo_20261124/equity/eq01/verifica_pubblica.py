"""Ricontrolla i risultati azionari dal pannello ricostruito senza input ETF privati."""
from passivi import T,OUT,d,m,first,metric,anni,np,pd
from pathlib import Path
from hashlib import sha256
import re
def check():
    for line in Path('stock/SHA256SUMS').read_text().splitlines():
        h,name=line.split('  ',1)
        assert sha256((Path('stock')/name).read_bytes()).hexdigest()==h,name
    print('File pubblici verificati')
    data=np.load(T/'prezzi.npz')
    t=pd.read_csv(OUT/'universo.csv',keep_default_na=False)
    assert (t.ticker==data['tickers']).all() and (d==data['dates']).all()
    op=data['O']
    jj,kk=np.where(~np.isfinite(op))
    assert len(jj)==2
    op[jj,kk]=data['C'][jj-1,kk]
    growth=op/op[first]
    sector=pd.DataFrame(growth.T).groupby(t.settore).mean().T
    nav=pd.DataFrame(dict(Equiponderato=growth.mean(axis=1),Settori=sector.mean(axis=1)))*10000.
    a=pd.read_csv(OUT/'passivi.csv',index_col=0)
    b=pd.read_csv(OUT/'passivi_mesi.csv',index_col=0,parse_dates=True)
    assert np.array_equal(b.index,d[m[1:]])
    c=pd.read_csv(OUT/'passivi_settore.csv',index_col=0)
    def same(x,y):np.testing.assert_allclose(x,y,rtol=1.e-10,atol=1.e-11)
    for k in nav:
        v=nav[k].to_numpy()
        for col,val in metric(v).items():
            if col=='minimo':assert val==a.loc[k,col]
            else:same(val,a.loc[k,col])
        same(v[m[1:]]/v[m[:-1]]-1,b[k])
    for k in sector:
        for col,val in metric(10000*sector[k].to_numpy()).items():
            if col=='minimo':assert val==c.loc[k,col]
            else:same(val,c.loc[k,col])
        y=growth[-1,t.settore==k]
        same(np.mean(y>1),c.loc[k,'quota_positiva'])
        same(np.mean(y>a.loc['SPY','finale']/10000),c.loc[k,'quota_batte_SPY'])
        same(np.median(y**(1/anni)-1),c.loc[k,'mediana_cagr'])
    same(10000*np.prod(1+b.SPY),a.loc['SPY','finale'])
    same(np.prod(1+b.SPY)**(1/anni)-1,a.loc['SPY','cagr'])
    z=pd.read_csv(OUT/'ampiezza.csv').iloc[0]
    y=growth[-1]
    same([len(y),np.median(y**(1/anni)-1),sum(y>1),sum(y>a.loc['SPY','finale']/10000),*np.quantile(y**(1/anni)-1,[.1,.9]),np.sort(y-1)[-10:].sum()/np.sum(y-1)],z.values)
    print('Verificati due portafogli, 11 settori, distribuzione su 1.000 azioni e coerenza mensile SPY')
if __name__=='__main__':check()
