"""Reconcile date-truncated fits and accounts; verify the native formulas and score symmetries."""
from pathlib import Path
import argparse
import subprocess
import numpy as np
import pandas as pd
from studio import HERE, SESSION, RESIDUAL, FLOW, features, make_events, run_family
from verify76 import check_prefix

SHA='b7f6520b2b5bc54fdc26178dea839bad8a8fecaf'


def parity():
    repo=HERE.parents[2]
    actual=subprocess.check_output(['git','-C',str(repo),'cat-file','blob',SHA],stderr=subprocess.DEVNULL)
    ns={};exec(compile(actual,'<frozen ETF Trader features>','exec'),ns)
    rng=np.random.default_rng(77);dates=pd.bdate_range('2021-01-01',periods=401)
    close=pd.DataFrame(100*np.exp(rng.normal(0,.01,(401,12)).cumsum(axis=0)),index=dates,
                       columns=['SPY',*[f'x{i}' for i in range(11)]])
    op=close*np.exp(rng.normal(0,.006,close.shape))
    vol=pd.DataFrame(rng.integers(10,10000,close.shape),index=dates,columns=close.columns)
    cl=close.copy();cl.iloc[295:299,1]=np.nan
    o=op.copy();o.iloc[304,4]=np.nan
    v=vol.astype(float);v.iloc[300:305,3]=np.nan
    mats={'Open':o,'High':cl*1.01,'Low':cl*.99,'Close':cl,'Volume':v}
    sample=dates[[185,275,320,400]]
    found=ns['build'](mats,{t:'common' for t in cl.columns},sample)
    cols=[*SESSION,*RESIDUAL,*FLOW]
    for date in sample:
        own=features(o.loc[:date],cl.loc[:date],v.loc[:date],'USA')[cols].rank(pct=True)
        native=found[found.signal_date==date].set_index('ticker').loc[own.index,cols]
        np.testing.assert_allclose(own,native,equal_nan=True,atol=1e-12)
    return dict(test='formula_parity',detail=f'{len(cols)} native features × {len(sample)} dates × {len(cl.columns)} tickers',status='PASS')


def compare_features(src,short,cut):
    for name in ['PUNTEGGI.csv.gz','COEFFICIENTI.csv.gz']:
        f=pd.read_csv(src/name);p=pd.read_csv(short/name)
        pd.testing.assert_frame_equal(f[f.day<=cut].reset_index(drop=True),p,check_exact=True,check_dtype=not p.empty)
    full=pd.read_csv(src/'MESI.csv');p=pd.read_csv(short/'MESI.csv')
    for frame in (full,p):
        for col in ('fit_last','gate_last','signal'):
            frame[col]=pd.to_datetime(frame[col])
    keys=['mode','day','signal','covered','fit_months','fit_last','gate_last','gate_delta','ready','active','changed_top2']
    pd.testing.assert_frame_equal(full.loc[full.day<=cut,keys].reset_index(drop=True),p[keys],check_exact=True)
    for k in ['fit_last','gate_last']:
        observed=pd.to_datetime(p[k])
        assert (observed.isna() | observed.lt(pd.to_datetime(p.signal))).all()
    return len(p)


def main(root,out):
    tests=[parity()]
    for m in ['USA','EU','TR']:
        for cut in ['2023-06-15','2026-10-15']:
            count=compare_features(root/'full'/m,root/cut/m,cut)
            n,k=check_prefix(root/'accounts/JOINT'/m,root/'prefix'/cut/'JOINT'/m,cut)
            tests.append(dict(test='prefix',detail=f'{m} {cut}: {count} model/date rows, {n} NAV rows, {k} orders',status='PASS'))
    pd.DataFrame(tests).to_csv(out/'VERIFICHE.csv',index=False)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('work',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();main(a.work,a.output)
