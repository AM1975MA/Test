"""Verifiche indipendenti di correlazioni, esclusione dei cloni e concordanza."""
from pathlib import Path
import numpy as np
import pandas as pd
from affini import graph,correlations,lag_corr,KEY,OUT,INPUT,load_csv,CUT
from valida_affini import concordance


def run():
    rng = np.random.default_rng(42)
    test = rng.normal(size=(126,8))
    test[rng.random(test.shape)<.055] = np.nan
    got = correlations(test)
    expected = pd.DataFrame(test).corr(min_periods=100).to_numpy()
    np.testing.assert_allclose(got,expected,rtol=1e-12,atol=1e-12,equal_nan=True)
    x = rng.normal(size=126)
    y = np.r_[0,x[:-1]]
    assert lag_corr(x[:-1],y[1:])>.999999 and abs(lag_corr(y[:-1],x[1:]))<.35
    common = rng.normal(0,.01,(131,1))
    market = rng.normal(0,.012,(131,1))
    r = market + common + rng.normal(0,.007,(131,9))
    r[:,1] = r[:,0]
    names = list("ABCDEFGHI")
    prices = np.vstack([np.ones((1,10))*100,100*np.exp(np.cumsum(np.column_stack([r,market]),axis=0))])
    values,p1,c1 = graph(prices,names)
    assert c1.min()>=3 and "A" not in p1[1] and "B" not in p1[0]
    assert all(not ("A" in peers and "B" in peers) for peers in p1)
    updated = prices.copy()
    updated[-5:,:-1] *= np.exp(rng.normal(0,.03,(5,9)))
    v2,p2,c2 = graph(updated,names)
    assert p1==p2 and np.array_equal(c1,c2)
    assert np.abs(v2["gruppo5"]-values["gruppo5"]).max()>1e-3
    scale,p3,_ = graph(prices*np.arange(1,11),names)
    assert p1==p3
    for key in values:
        np.testing.assert_allclose(values[key],scale[key],atol=1e-11)
    g = pd.DataFrame(dict(ticker=list("abcd"),risk_decile=[9,9,10,10],
                          upper=[1,0,1,0],lower=[0,1,0,1],p=[.6,.5,.7,.7]))
    assert concordance(g,"p")==(.75,2)
    f = load_csv(OUT/"previsioni_full.csv.gz")
    parent = load_csv(INPUT/"segno_full.csv.gz")
    z = f.merge(parent,on=KEY,validate="one_to_one",suffixes=("","_old"))
    assert len(z)==len(parent)==len(f)
    for k in ("upper","lower","e"):
        np.testing.assert_allclose(z[k],z[k+"_old"],equal_nan=True,atol=1e-14)
    uu = load_csv(OUT/"variabili_full.csv.gz")
    m = uu.merge(f,on=KEY,validate="one_to_one")
    none = m[["anticipo_raw","gruppo5_raw"]].isna().all(axis=1)
    assert np.isclose(m.loc[none,"LOCALE"],m.loc[none,"AFFINI"],atol=1e-14,rtol=0).all()
    for path in OUT.glob("coefficienti_*.csv"):
        d = pd.read_csv(path)
        assert (pd.to_datetime(d.last_label)<pd.to_datetime(d.month+"-01")).all()
    print("Verifiche numeriche, filtri sui duplicati, stabilità del grafo e scadenza degli esiti superate.")


if __name__=="__main__":
    run()
