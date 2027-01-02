"""Construisce due matrici distinte prima di compilare qualsiasi segnale."""
from temi import *
def prepara():
    u=labels();raw=np.load(ROOT/'tmp8/data/Perseo_F29/frozen/corrette/TR.npz')
    np.testing.assert_array_equal(raw['names'],u.ticker)
    md=np.load(ROOT/'sim8/TR_mercato.npz')
    block=info(u);assert len(block)==3 and u.gruppo17.iloc[block].nunique()==3
    for label,idx in [('intero',np.arange(len(u))),('esclusi',np.setdiff1d(np.arange(len(u)),block))]:
        a={k:raw[k][:1971,idx] for k in ('open','close','volume','low')}
        a.update(names=raw['names'][idx],dates=raw['dates'][:1971],bm=raw['names'][md['bm']],families=u.gruppo17.values[idx])
        # PC e conferme sono per titolo e contro l'indice comune. Nessuna serie di ampiezza condivisa.
        for k in ['op','lo','pc','ok','conf','med','div','vol']:a['x_'+k]=md[k][:,idx]
        assert a['dates'][-1]==md['days'][-1] and np.array_equal(a['dates'][-1742:],md['days'])
        if label=='esclusi':
            assert not np.isin(a['names'],raw['names'][block]).any() and not np.isin(a['families'],u.gruppo17.values[block]).any()
        np.savez(PW/(label+'.npz'),**a)
if __name__=='__main__':prepara()
