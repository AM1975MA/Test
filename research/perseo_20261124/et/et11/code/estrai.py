"""Adapter to rebuild the frozen arrays from the Q and ET10 packages. Standalone replay uses the prebuilt arrays."""
import sys,tempfile,warnings
from pathlib import Path
src=Path(__file__).resolve().parents[2]
dst=src/'et11'/'dati'
sys.path.insert(0,str(src/'q'/'prova'))
import esposizione as x
from rettifiche import carica,fonte
from replay import weights
import numpy as np,pandas as pd
s=x.c.src
plans=pd.read_csv(dst/'piani.csv',parse_dates=['date'])
def freeze(m,version):
    a=carica(m,base=version=='storico')
    if version=='severo':
        ee=pd.read_csv(src/'q/prova/data/d_n1.csv',float_precision='round_trip')
        ii=pd.DatetimeIndex(a['dates']);jj=pd.Index(a['names'])
        for e in ee[ee.market.eq(m)].itertuples():
            i,j=ii.get_loc(e.date),jj.get_loc(e.ticker)
            assert abs(a['open'][i,j]-e.open_base)<1.e-7 and e.verified
            a['open'][i,j]=e.open_same_scale
        if m=='EU':
            for day,ticker in [('2022-09-19','EXH8.DE'),('2022-09-21','EXH8.DE'),('2022-11-22','XS8R.DE')]:
                i,j=ii.get_loc(day),jj.get_loc(ticker)
                assert np.isfinite(a['open'][i,j]) and not (a['volume'][i,j]>0)
                a['open'][i,j]=np.nan
    p=s.plan(m)
    rules=plans[plans.market.eq(m)].set_index('date')
    sig=pd.read_csv(s.O/'signals.csv',parse_dates=['date']).query('market==@m').set_index('date')
    if version=='mensile':
        p=p[~p.index.to_period('M').duplicated() | (p.index<pd.Timestamp('2022-01-01'))]
    if version=='origini':
        u=rules[rules.changed]
        p.loc[u.index,['a','b']]=u[['origin_a','origin_b']].to_numpy()
    macro=pd.read_csv(s.R/'macro.csv',parse_dates=['date']).set_index('date').loc[:s.END]
    with tempfile.TemporaryDirectory() as td,warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning);np.savez(Path(td)/f'{m}.npz',**a)
        pk=s.market.prepare(m,Path(td),macro,end=s.END,plans=p)
        t=s.policy.build_tapes(pk)[0]['CONTROLLO']
    assert pk.reserve.target.eq(1).all()
    if version=='origini':
        for d in u.index:
            a1,b1=p.loc[d,['a','b']];w=rules.loc[d,'w7']
            v=pk.close.loc[pk.close.index<d,[a1,b1]].iloc[-127:]
            r=np.log(v.iloc[-1]/v.iloc[[-22,-64,-127]])
            z=(r[a1]-r[b1])*np.sign(w-.5)
            sig.at[d,'CERTEZZA']=(.75 if w>.5 else .25) if z.notna().all() and (z.iloc[[0,2]]>0).all() else w
    pu,tape,_=weights(pk,t,'CERTEZZA',sig)
    active=rules.risk.reindex(p.index).reindex(pk.days,method='ffill').to_numpy(bool)
    tape[active]*=.5;tape[active,-2]+=.5
    g7=pk.q['g'];q=pu.q.copy();q['g']=np.where(g7==.945,1.,g7);q['tickers']=q['tickers'].astype(str)
    ref=np.load(src/'et10/dati'/f'{m}.npz');calendar=ref['calendar']
    cl=pk.close.reindex(index=calendar,columns=q['tickers'][:-2]).to_numpy()
    if version=='storico':
        for k,v in {**q,'unica':tape,'close':cl}.items():
            if v.dtype.kind=='f':np.testing.assert_allclose(v,ref[k],atol=1.e-12,rtol=0,err_msg=k)
            else:assert np.array_equal(v,ref[k]),k
    day=pd.DatetimeIndex(a['dates']).get_indexer(pk.days)
    ix=pd.Index(a['names']).get_indexer(q['tickers'][:-2])
    z={key:a[key][np.ix_(day,ix)] for key in ['volume','high','open','low']}
    if version in ('mensile','origini'):
        np.savez_compressed(dst/f'{version}.npz',**q,unica=tape)
    else:
        folder=dst/version;folder.mkdir(exist_ok=True)
        np.savez_compressed(folder/f'{m}.npz',**q,unica=tape,bm=ref['bm'],close=cl,calendar=calendar)
        np.savez_compressed(folder/f'{m}_aux.npz',f7=t,g7=g7,risk=active,**z)
    print(m,version,len(p),len(q['tickers']),flush=True)
if __name__=='__main__':
    for m in ['USA','EU','TR']:
        for version in ['storico','D2','severo']+(['mensile','origini'] if m=='TR' else []):
            freeze(m,version)
    for f,cols in [('nav',['market','arm','scenario','date','nav','cash_after','A','B','a','b','gross_cap']),('eseguiti',['market','arm','scenario','date','ticker','kind','price','notional','fee'])]:
        d=pd.read_csv(src/f'q/prova/out/e_{f}.csv.gz',float_precision='round_trip',usecols=cols)
        d[d.arm.isin(['UNICA','F7'])].to_csv(dst/f'{f}_Q.csv.gz',index=False)
    for name in ('ordini','nav'):
        if name=='ordini':
            d=pd.read_csv(src/'et10/results/ordini.csv.gz',float_precision='round_trip')
            d[d.rule.isin(['UNICA','F8','MarketOff'])].to_csv(dst/'ordini_ET10.csv.gz',index=False)
        else:
            for m in x.MARKETS:
                d=pd.read_csv(src/f'et10/results/{m}_serie.csv.gz',float_precision='round_trip')
                d[[k for k in d if k.split('__')[0] in ['date','UNICA','F8','MarketOff']]].to_csv(dst/f'{m}_ET10.csv.gz',index=False)
    fonte().to_csv(dst/'inserimenti.csv',index=False)
