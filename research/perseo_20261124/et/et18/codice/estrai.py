"""Eseguito dalla cartella et18. Solo per rigenerare gli input a partire da Q e ET15."""
import pandas as pd,numpy as np,sys
sys.path.insert(0,'../q/prova'); from rettifiche import carica
p=pd.read_csv("../q/prova/out/pannello.csv.gz",float_precision='round_trip').query("grid=='mensile'").copy()
w=pd.read_csv('../q/sviluppo/risultati/t00_esiti.csv')
K=['market','date','ticker']
p=p.merge(w[K+['end','archive_fallback','rank_known','plan_known']].rename(columns={'end':'next'}),on=K,validate='1:1')
print(w.dropna(subset=['end']).groupby('market').end.max(),w.groupby('market').archive_fallback.sum())
print((p.prior>=p.date).sum(),p.groupby('market').prior.min(), (p.rank_known>=p.date).sum(), (p.plan_known>=p.date).sum())
print(p.groupby('market').next.nunique())
print(pd.read_csv("../et15/dati/piani.csv").groupby('market').date.agg(['min','max','nunique','size']))
assert len(p)==2651
p.to_csv('dati/rose.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
pd.read_csv('../q/prova/out/previsioni.csv.gz',float_precision='round_trip').query("grid=='mensile'")[K+['prob','pred']].to_csv('dati/Q2.csv',index=False)
for m,g in p.groupby('market'):
 f=carica(m); q=np.load('../et15/dati/D2/'+m+'.npz'); i=pd.Index(f['dates']).get_indexer(q['calendar']);j=pd.Index(f['names']).get_indexer(q['tickers'][:-2])
 assert min(i.min(),j.min())>=0
 np.testing.assert_allclose(f['close'][i][:,j],q['close'],equal_nan=True,rtol=0,atol=0)
 j=np.where(np.isin(f['names'],g.ticker))[0]; i=(f['dates']>=np.datetime64('2019-01-01'))&(f['dates']<=np.datetime64('2026-11-02'));print(m,len(j),i.sum())
 np.savez_compressed('dati/'+m+'.npz',dates=f['dates'][i],names=f['names'][j],**{k:f[k][i][:,j] for k in ['open','close','volume']})
