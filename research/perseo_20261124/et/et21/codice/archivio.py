"""Eseguire da et21 solo per riestrarre i dati da et20."""
from base import *
for m in M:
    src=Path('../et20')
    f=pd.read_csv(src/'risultati'/('misure_'+m+'.csv.gz'),float_precision='round_trip',low_memory=False)
    g=f[f.src=='Archivio'][K+['i','j','k','end','retM','D','trend']]
    with np.load(src/'dati'/(m+'.npz')) as z:
        dt=pd.DatetimeIndex(z['dates']);nm=pd.Index(z['names']);c=z['close'];o=z['open'];v=z['volume']
        i,j,k=(g[x].to_numpy() for x in ['i','j','k'])
        b=np.where((o>0)&(v>0),o,np.nan)
        np.testing.assert_allclose(b[k,j]/b[i,j]-1,g.retM,equal_nan=True)
        assert np.array_equal(nm[j],g.ticker) and (dt[i]==pd.to_datetime(g.date)).all() and (dt[k]==pd.to_datetime(g.end)).all()
        np.savez_compressed(D/('esteso_'+m+'.npz'),dates=dt.to_numpy(),names=z['names'],close=c)
    g.to_csv(D/('esteso_'+m+'.csv.gz'),index=False,compression=dict(method='gzip',mtime=0))
