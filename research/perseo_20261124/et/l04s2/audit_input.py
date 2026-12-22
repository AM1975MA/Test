"""L04S2, riscontro indipendente delle sole chiavi e delle scelte congelate.
Eseguire dalla directory contenente s2, raw, inputs2, et119 ed et172.
Non si usano rendimenti futuri o dati di conto.
"""
import io
from glob import glob
from zipfile import ZipFile
import numpy as np
import pandas as pd

def csv(z, path, cols=None):
    with z.open(path) as src:
        return pd.read_csv(src, compression='gzip' if path.endswith('.gz') else None, usecols=cols)

def arr(z, path):
    return np.load(io.BytesIO(z.read(path)), allow_pickle=False)

def candidates(q, m):
    root='inputs/Perseo_F29/'
    orig=pd.concat([csv(q,root+f'frozen/project/u76/results/{m}/CANDIDATI_{y}.csv.gz')
                    for y in range(2024,2027)],ignore_index=True)
    assert (orig.known<orig.date).all() and (orig.score_date<orig.date).all()
    if m=='EU':
        local=csv(q,root+'results/calendar_eu.csv.gz')
        assert (local.last_local_session<local.date).all()
        orig=pd.concat([local,orig[~orig.date.isin(local.date)]],ignore_index=True)
    return orig.loc[orig.eligible & orig['rank'].notna()]

def verify(m,q,b,z):
    names=pd.Index(arr(q,f'inputs/Perseo_F29/frozen/corrette/{m}.npz')['names'])
    assert names.is_unique
    n=len(names)
    tr=pd.read_csv(f'et172/train_{m}.csv',usecols=['k','date','N'])
    tr=tr.loc[tr.k.eq(20)].set_index('date')
    dates=pd.DatetimeIndex(tr.index)
    assert dates.to_period('M').equals(pd.period_range('2024-01','2026-10',freq='M'))
    r=arr(z,'tmp201/riduzione_'+m+'.npz')
    rk=r['rankings']
    rd=pd.DatetimeIndex(r['dates'])
    assert rd.to_period('M').equals(dates.to_period('M')) and (rd<=dates).all()
    src=candidates(q,m)
    src=src.loc[src.ticker.isin(names)]
    for i,dt in enumerate(rd):
        g=src[src.date.str.startswith(dt.strftime('%Y-%m'))].sort_values(['rank','ticker'])
        assert g.date.eq(dt.strftime('%Y-%m-%d')).all() and g.ticker.is_unique and len(g)>0
        check=pd.Series(range(len(g)),index=g.ticker).reindex(names,fill_value=-1)
        np.testing.assert_array_equal(check.to_numpy(),rk[i])
    ids=[100*k+j for k in range(3) for j in range(71,101)]
    masks=arr(b,'et182/disegno/mask_'+m+'.npy')[np.array(ids)-1]
    units=baskets.loc[baskets.market.eq(m)].set_index('r').loc[ids]
    for row,mask in zip(units.itertuples(),masks):
        assert row.n==mask.sum() and set(names[mask])==set(row.tickers.split())
    expected=np.vstack([masks,np.ones(n,bool)])
    assert r['mask'][:91].shape==(91,34,n)
    assert (r['mask'][:91]==expected[:,None,:]).all()
    c=arr(z,'tmp201/coppie_'+m+'_0.npz')
    days=pd.DatetimeIndex(arr(z,'tmp201/D2_'+m+'.npz')['dates'])
    ix=days[c['ix']].get_indexer(dates)
    assert (ix>=0).all() and (np.diff(ix)>0).all()
    slots=c['D'][:91,ix,:2]
    assert np.isfinite(slots).all() and (slots==np.floor(slots)).all()
    pair=slots.astype(int)
    assert (pair>=0).all() and (pair<n).all() and (pair[:,:,0]!=pair[:,:,1]).all()
    assert expected[np.arange(91)[:,None,None],pair].all()
    plan=plans.loc[plans.market.eq(m)].set_index('date').loc[tr.index]
    assert (plan.known<plan.index).all()
    official=plan[['a','b']].to_numpy()
    np.testing.assert_array_equal(names.to_numpy()[pair[90]],official)
    for i,date in enumerate(tr.index):
        f=fc.loc[(m,date)].set_index('ticker').reindex(names)
        assert not f.isna().any().any() and f.ok.sum()==tr.N.loc[date]
        assert set(names[f.f7])==set(official[i])
        assert set(names[f.u109])==set(plan.iloc[i][['origin_a','origin_b']])
        assert f.ok.to_numpy()[pair[:,i]].all()
        assert f.rep.equals(f.position>0) and f[f.rep].family_id.is_unique
        p=p01.loc[(m,date)].set_index('ticker')
        assert (p.rank_known<date).all() and (p.plan_known<date).all()
        np.testing.assert_array_equal(p.position.reindex(names,fill_value=0),f.position)
    print(m,'| rinnovi 34/34 | ORIG identico a Q, righe',int((rk>=0).sum()),
          '| data ORIG anteriore / coincidente',int((rd<dates).sum()),'/',int((rd==dates).sum()),
          '| maschere ET182 90/90, D in maschera e idonei 3094/3094 | D catalogo = F7 34/34',
          '| P01, U109, F7 e idonei ET172 verificati')

if __name__=='__main__':
    col='market date ticker position family_id ok f7 rep u109'.split()
    fc=pd.concat([pd.read_csv(x,usecols=col) for x in sorted(glob('et119/out/forecast_*.csv.gz'))],
                 ignore_index=True).set_index(['market','date']).sort_index()
    with ZipFile('raw/ETF/Perseo_Q_Ricerca_20261213.zip') as q, \
         ZipFile('inputs2/ETF/Perseo_ET182.zip') as b, ZipFile('inputs2/ETF/Perseo_ET201.zip') as z:
        baskets=csv(b,'et182/out/panieri.csv.gz')
        plans=csv(q,'strategia/risultati/regole_piani.csv','market date known origin_a origin_b a b'.split())
        p01=csv(q,'studio/risultati/p01_caratteristiche.csv.gz',
                'market date ticker position rank_known plan_known'.split()).set_index(['market','date']).sort_index()
        for m in ['TR','EU','USA']:
            verify(m,q,b,z)
