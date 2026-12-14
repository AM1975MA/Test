"""Verifica sui CSV salvati. Nessun import dal simulatore."""
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parents[1]
def read(n):
    return pd.read_csv(root/'results'/n,float_precision='round_trip')
def table(n,N,cols=()):
    z=read(n+'.csv')
    assert len(z)==N,n
    for col in cols:
        assert np.isfinite(z[col]).all() and z[col].abs().max()<1.e-7,(n,col)
    return z
c=table('conti',540,['target_error','error'])
assert c.min_cash.min()>-1e-7 and c.target_error.max()<1e-10
assert not c.duplicated(['version','market','rule','scenario']).any()
r=table('repliche',156,['order_error','cash_error','nav_error'])
assert r.checked.sum()==76630
a=table('prefissi',150,['target_error','nav_error'])
b=table('prefissi_extra',6,['error'])
ep=table('episodi',96)
for j in ['nav','low']:
    for k in ['5','end','plan','21','last']:
        np.testing.assert_allclose(ep['trail_'+j+'_'+k],ep['suspension_'+j+'_'+k]+ep['resize_'+j+'_'+k],rtol=0,atol=1.e-10)
sc=table('scenari_episodi',576,['error'])
assert sc.groupby(['market','reference','scenario','review','ticker']).size().eq(6).all()
f=table('fasi',168,['error'])
i=table('confronto_intero',84,['error'])
assert i[i.version=='D2'].delta_unica.gt(0).sum()==60
t=table('omissioni_totali',62,['error'])
assert t.advantage.min()>0
keys=['version','market','reference','scenario','phase','code']
orders=read('ordini_fasi.csv.gz').groupby(keys,sort=False)
series=read('serie_fasi.csv.gz').groupby(keys,sort=False)
assert len(orders)==len(series)==336
sums=f.set_index(keys[:-1])
rows=[]; cache={}
for key,ledger in series:
    v,m,ref,sc,ph,mode=key
    if (v,m) not in cache:
        with np.load(root/'dati'/v/(m+'.npz')) as file:
            cache[v,m]=(pd.DatetimeIndex(file['dates']),pd.Index(file['tickers']),file['O'],file['observed'])
    d,names,o,observed=cache[v,m]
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
    assert err<1e-7, (key,err)
    start=d.get_loc('2022-01-03')
    annual=(nav[-1]/nav[start])**(365.2425/(d[-1]-d[start]).days)-1
    row=sums.loc[key[:-1]]
    assert abs(annual-row['cagr' if mode=='combinata' else 'base_cagr'])<1e-10
    rows.append([*key,len(x),err,annual])
pd.DataFrame(rows,columns=keys+['orders_all','absolute_error','cagr']).to_csv(root/'results'/'verifica.csv',index=False)
print('OK',len(rows),'percorsi,',sum(r[-3] for r in rows),'ordini, errore massimo',max(r[-2] for r in rows))
pr=table('protezione',24,['error'])
late=table('ritardi',28,['error'])
assert late.cancel.all() and len(late[['market','ticker','signal']].drop_duplicates())==5
for col in ['low_5','nav_5','nav_plan','nav_end']:
    np.testing.assert_allclose(pr['change_'+col],pr['extra_'+col]-pr['standard_'+col],rtol=0,atol=1.e-10)
timing=late.query("phase==0 and reference=='UNICA'")
assert len(timing)==3 and timing.held.sum()==2
r=read('extra_annuali.csv')
f=r[(r.code=='combinata')].groupby(['version','market','reference','scenario','phase']).agg({'sum':'sum','size':'sum'})
assert f['size'].eq(58).all()
np.testing.assert_allclose(np.expm1(f['sum']*365.2425/(pd.Timestamp('2026-11-02')-pd.Timestamp('2022-01-03')).days),sums.sort_index().cagr,rtol=0,atol=1e-10)
