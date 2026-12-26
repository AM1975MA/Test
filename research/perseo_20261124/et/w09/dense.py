"""Verifica di giunzione e ricostruzione delle sole variabili usate da E0414 e S11."""
from pathlib import Path
import numpy as np,pandas as pd,sys,os,inspect
from functools import lru_cache
B=Path('W09').resolve();R=Path('rebuild').resolve()
os.chdir('D2')
sys.path.insert(0,str(Path('et182').resolve()))
import select182 as sel
fc=sel.load_fc()
p=pd.read_csv('et12/dati/piani.csv',float_precision='round_trip')
src=inspect.getsource(sel.dense)
src=src.replace('layers=BRANCH[:1] if ctrl else BRANCH',"layers=['D','NO_CLUSTER']")
src=src.replace("p=pd.read_csv('et12/dati/piani.csv',float_precision='round_trip').query('market==@m')","p=rebuilt.copy()")
src=src.replace("np.savez_compressed(W/f'plans_", "np.savez_compressed(R/f'plans_")
src=src.replace('alg=load_fc().query(\'market==@m\')','alg=mask119.copy()')
env=dict(sel.__dict__,R=R)
exec(src,env)
checks=[]
for m in sel.M:
 a=p[(p.market==m)&(p.date<'2026-11-02')].copy().reset_index(drop=True)
 b=pd.read_csv(B/(m+'_piani.csv')).set_index('date')
 assert b.ordine.all() and b.data_ok.all()
 c=pd.read_csv(R/(m+'F7.csv')).set_index('date')
 assert (a.known<a.date).all() and (a.prior.dropna()<a.date[a.prior.notna()]).all()
 for lab in ['a','b']:
    val=a.date.map(b[lab+'_nuovo'])
    assert val.equals(a['origin_'+lab])
    a['origin_'+lab]=val
    assert a.date.map(c[lab]).equals(a[lab])
    a[lab]=a.date.map(c[lab])
 a['changed']=(a.a.fillna('')!=a.origin_a.fillna(''))|(a.b.fillna('')!=a.origin_b.fillna(''))
 a['trend']=a.date.map(c.trend_riserva)
 if m=='EU':
    eu=pd.read_csv('inputs/Perseo_F29/results/calendar_eu.csv.gz')
    assert (eu.last_local_session.dropna()<eu.date[eu.last_local_session.notna()]).all()
    trend=eu[eu.ticker=='EXSA.DE'].set_index('date').trend
    trend.index=trend.index.str[:7];flag=a.date.str[:7].isin(trend.index)
    a.loc[flag,'trend']=a.loc[flag,'date'].str[:7].map(trend)
 raw=sel.carica(m);cal=pd.DatetimeIndex(raw['dates']);names=pd.Index(raw['names'])
 bm={'EU':'EXSA.DE','USA':'SPY','TR':'IE00B5BMR087'}[m]
 close=pd.Series(raw['close'][:,names.get_loc(bm)],index=cal)
 ends=close.groupby(cal.to_period('M')).last()
 trends=ends/ends.rolling(10).mean()-1
 v=pd.to_datetime(a.date).dt.to_period('M')-1
 a.loc[a.source=='U76','trend']=v.map(trends)
 print(m,'trend',a.trend.isna().sum(),flush=True)
 assert not a.loc[a.a.notna(),'trend'].isna().any()
 mask=fc[fc.market==m].copy().reset_index(drop=True);count=0
 for dt,g in mask.groupby('date'):
    assert dt==a[a.date.str[:7]==dt[:7]].date.min()
    k=cal.get_loc(dt);j=names.get_indexer(g.ticker);assert j.min()>=0
    d=np.diff(np.log(raw['close'][k-64:k,j]),axis=0)
    # ET87/119. La mediana esiste solo con almeno dieci titoli nella rosa.
    good=np.isfinite(d[:,g.position.values>0]).sum(1)>=10
    ok=np.isfinite(d)&good[:,None]
    avail=(ok.sum(0)>=42)&(ok[-21:].sum(0)>=14)
    count+=np.count_nonzero(avail!=g.ok)
    mask.loc[g.index,'ok']=avail
 print(m,'scarti idoneità',count,flush=True)
 assert not count
 mask['p']=mask['sign']=np.nan
 env.update(rebuilt=a,mask119=mask)
 zz=env['dense'](m,True)
 for typ in ['D','NO_CLUSTER']:
    fn='plans_'+m+'_'+typ+'.npz';old=np.load(Path('tmp')/fn);new=np.load(R/fn)
    use=[*range(8),12,13]
    x=new['plan'][0][:,use];y=old['plan'][0][:,use]
    np.testing.assert_allclose(x,y,atol=1.e-10,rtol=0,equal_nan=True)
    np.testing.assert_array_equal(new['mode'][0],old['mode'][0])
    checks.append([m,typ,len(b),len(mask),count,a.changed.sum(),len(x),len(new['mode'][0])])
pd.DataFrame(checks,columns='area ramo coppie righe_ET119 scarti_ET119 cambi_F7 piani giorni'.split()).to_csv(B/'dense.csv',index=False)
