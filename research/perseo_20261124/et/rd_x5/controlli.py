"""Riscontro delle tabelle con i record individuali. Nessun nuovo test di selezione."""
import pandas as pd,numpy as np
from pathlib import Path
assert __debug__
P=Path('esiti5');Q=Path('privati5')
def read(name):return pd.read_csv(P/f'{name}.csv')
def check(v,w):np.testing.assert_allclose(v,w,atol=2.e-8,rtol=1.e-9)
w=read('finestre_prob')
assert (w.ultimo+w.H+1==w.fine_esiti).all() and (w.inizio-w.fine_esiti>=21).all()
def cell(d,m,h):return d[(d.area==m)&(d.H==h)]
for m in ('TR','EU','USA'):
    for h in (5,21):
        a=pd.read_parquet(Q/f'{m}_prob_{h}.parquet')
        d=pd.read_parquet(Q/f'{m}_code_{h}.parquet')
        a=a.merge(d[['data','j','esito']],on=['data','j'],validate='one_to_one')
        a=a[a.ultimo_completo.notna()].copy()
        a['prev']=a.ultimo_completo+a.primo_completo
        a['real']=a.ultimo+a.primo
        assert (a['prev'].between(0,1)).all()
        def daily(x):return x.groupby(a.data).mean()
        b=cell(read('estremi'),m,h)
        b=b[(b.evento=='estremo')&(b.modello=='completo')].iloc[0]
        check(daily((a.prev-a.real)**2).mean(),b.brier)
        check(a.real.count(),b.righe)
        group=a.groupby('data');a['k']=group.j.transform('size')//5
        a['dev']=abs(a.esito-group.esito.transform('median'))*1.e4
        for tag,asc in [('alto',False),('basso',True)]:
            rank=group.prev.rank(ascending=asc)
            keep=rank<=a.k
            t=cell(read('ampiezza'),m,h);t=t[t.gruppo==tag].iloc[0]
            check(daily(a.real.where(keep)).mean(),t.evento)
            check(daily(a.dev.where(keep&a.real.notna())).mean(),t.assoluto_pb)
        y=cell(read('bande_ampiezza'),m,h)
        prev=(a.ultimo_anno+a.primo_anno).clip(0,1)
        gain=(prev-a.real)**2-(a.prev-a.real)**2
        check(daily(gain).mean(),y[y.metrica=='completo'].guadagno.to_numpy())
    z=pd.read_parquet(Q/f'{m}_quantita.parquet')
    assert (z.eseguito<=z.fisico).all()
    for sc,g in z[(z.data.dt.year>=2024)&z.osservato63].groupby('scenario'):
        q=read('cause');p=q[(q.area==m)&(q.scenario==sc)].iloc[0]
        check((abs(g.qty)<abs(g.inviate)).sum(),p.mancate)
        check((g.fisico<1).sum(),p.volume)
        check(len(g),p.richieste)
print('Verifica per data, ETF, esposizione al rischio e ordini superata')
