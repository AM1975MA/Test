"""Verifica indipendente degli archivi su disco senza caricare il motore."""
import pandas as pd,numpy as np
from pathlib import Path
from functools import lru_cache
base=Path(__file__).resolve().parents[1]
def read(n):return pd.read_csv(base/'results'/n,float_precision='round_trip')
def count(n,l,cols=()):
    a=read(n+'.csv');assert len(a)==l,(n,len(a))
    for k in cols:assert np.isfinite(a[k]).all() and abs(a[k]).max()<1.e-7,(n,k)
    return a
u=count('repliche',144,['order_error','cash_error','nav_error'])
assert u.checked.sum()==70880
count('prefissi',114,['nav_error','dist_error','target_error'])
count('prefissi_R',36,['nav_error','dist_error'])
count('attesa',25,['error']);count('effetti',192,['error'])
count('ticker',174);count('rientri',60)
assert (read('regressioni.csv').eval('abs(fast-direct)')<1.e-10).all()
assert read('posizioni.csv.gz').eval('known < date').all()
h=read('storico_esiti.csv')
assert (h.outcome<h.available.fillna('3000-01-01')).all()
seen={}
@lru_cache(maxsize=9)
def grid(v,m):
    with np.load(base/'dati'/v/(m+'.npz')) as file:
        return pd.DatetimeIndex(file['dates']),pd.Index(file['tickers']),file['O'],file['observed']
rows=[]
for tag,N in [('',444),('_R',216),('_moto',36),('_sens',39)]:
    A=read('serie'+tag+'.csv.gz');B=read('ordini'+tag+'.csv.gz')
    if tag in ('','_R'):
        keys=['version','market','rule','scenario']
        agg=count('conti'+tag,N,['error']).set_index(keys)
    elif tag=='_moto':
        keys=['market','rule','scenario'];agg=count('controlli_moto',N,['error']).set_index(keys)
    else:
        keys=['market','rule','shift'];agg=count('sensibilita',N,['error']).set_index(keys)
    orders=B.groupby(keys,sort=False);series=A.groupby(keys,sort=False)
    assert len(orders)==len(series)==len(agg)==N
    for key,ledger in series:
        case=dict(zip(keys,key));v=case.get('version','D2');m=case['market'];sc=case.get('scenario','base')
        d,names,o,observed=grid(v,m)
        assert pd.DatetimeIndex(ledger.date).equals(d)
        x=orders.get_group(key)
        day=d.get_indexer(pd.DatetimeIndex(x.date));j=names.get_indexer(x.ticker)
        assert min(day)>=0 and max(day)<len(d)-1 and min(j)>=0 and observed[day,j].all()
        px=x.price.to_numpy(); cost=x.fee.to_numpy(); n=x.notional.to_numpy();stop=x.kind.to_numpy()=='STOP'
        assert (px>0).all() and (n[stop]<0).all() and (px[stop]<=o[day[stop],j[stop]]+1e-8).all()
        np.testing.assert_allclose(px[~stop],o[day[~stop],j[~stop]],rtol=0,atol=1e-9)
        bps=30 if sc in ['cost','joint'] else 15
        np.testing.assert_allclose(cost,1+abs(n)*bps/1.e4,rtol=0,atol=1e-9)
        dq=np.zeros(o.shape); dc=np.zeros(len(d))
        np.add.at(dq,(day,j),n/px);np.add.at(dc,day,-n-cost)
        q=dq.cumsum(axis=0);cash=10000+dc.cumsum()
        assert q.min()>-1e-7 and cash.min()>-1e-7 and np.max((q>1e-7).sum(axis=1))<=2
        nav=np.r_[10000,cash[:-1]+np.einsum('ij,ij->i',q[:-1],o[1:])]
        err=max(np.max(abs(nav-ledger.nav.to_numpy())),np.max(abs(cash-ledger.cash.to_numpy())))
        assert err<1e-7,(key,err)
        start=d.get_loc('2022-01-03')
        annual=(nav[-1]/nav[start])**(365.2425/(d[-1]-d[start]).days)-1
        row=agg.loc[key]
        ref=seen['D2',m,'E14',sc] if tag=='_moto' else 0
        assert abs(annual-row.cagr-ref)<1e-10
        if tag in ('','_R'):
            seen[key]=annual
            assert np.sum(day>=start)==row.orders and np.sum((day>=start)&stop)==row.stops
        if tag=='_sens' and case['shift']=='0':
            assert abs(annual-seen['D2',m,case['rule'],'base'])<1.e-10
        rows.append(dict(group=tag or '_base',**case,checked=len(x),err=err,cagr=annual))
out=pd.DataFrame(rows);out.to_csv(base/'results/verifica.csv',index=False)
print('Verificati',len(out),'percorsi',out.checked.sum(),'ordini incluso avvio, scarto massimo',out.err.max())
