"""Ricostruzione delle etichette economiche di W39 e verifica dei dati della vigilia per tutti i punti attivi."""
from motore40 import *
import stato39,tempfile
def replica(pair):
    g,m=pair
    row=stato39.job_(pair)
    f=f'dati_{g}_{m}.npz'
    with np.load(stato39.Q/f) as u,np.load(S/f) as ar:
        assert set(ar.files)==set(u.files)
        for k in ar.files:np.testing.assert_equal(ar[k],u[k])
        ti=u['ix'][u['use'].any(1)]
        assert ti.min()>=20
        mask=np.load(Q/f'pred_{g}_{m}.npz')['app']
        assert np.array_equal(mask,u['use']&(u['pesi'][4]>0)&~u['held'][4])
        _,_,pc,med=stato39.bank[m]
        ready=ok_date[m]
        i,c=np.where(u['use']);t=u['ix'][i]
        with np.load(Q/f'run_{g}_{m}.npz') as ar:
            trades=ar['ordini'];keep=ar['keep']
        assert ready[t,u['ids'][i,c]].all() and ready[t[:,None],u['alt'][i]].all()
        assert ready[trades['day'],trades['id']].all()
        # Sopprimere i valori di inizializzazione pre-quotazione, conservando il calendario.
        clean=pc.copy();clean[:,:ready.shape[1]][~ready]=np.nan
        X,Z,ok,alt=stato39.features(stato39.bank[m][0],clean,med,u['ix'],np.load(old.mot.q/f'seg_{g}_{m}.npz')['BP_ids'],keep)
        live=u['use'].any(1)
        np.testing.assert_equal(alt[live],u['alt'][live])
        np.testing.assert_equal(Z[live],u['Z'][live])
        np.testing.assert_equal(X[i,c],u['X'][i,c])
        assert ok[i,c].all()
    return [m,g,int(ti.min()),len(ti),len(trades),int((~ready[20:]).sum()),*row[-5:]]
def check(m):
    L,ap,pc,med=stato39.bank[m]
    with np.load(Q/f'pred_FULL_{m}.npz') as a:end=int(a['mo'][-1])
    q=w.conto.carica(m);days=pd.DatetimeIndex(q['dates'])
    with np.load(P.parent/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as u:
        loc=pd.DatetimeIndex(u['dates']).get_indexer(days);assert np.all(np.diff(loc)==1) and loc[0]>=64
        close=u['close'];nc=close.shape[1];volume=u['volume']
        np.testing.assert_equal(np.log(close[loc[0]-64:loc[0]+end]),L[:end+64])
    if m=='TR':
        with np.load(P.parent/'conto_TR/barre.npz') as u:
            o,lo,hi,close,volume,div,sp,obs=np.moveaxis(u['raw'],2,0)
            valid=(obs==1)&(volume>0)&(lo>0)&(hi>=lo)&(close>0)&(o>0)&(o<=hi+1e-6)&(o>=lo-1e-6)
            close=np.where(valid,close,np.nan);volume=np.where(valid,volume,0.);loc=np.arange(len(close))
    # Ricostruire senza includere la riga del giorno.
    prev=pd.DataFrame(close).ffill().shift().values[loc]
    vol=pd.DataFrame(volume).fillna(0.).rolling(20).median().shift().values[loc]
    assert pc.shape[1]>=nc and med.shape[1]>=nc
    same=np.isclose(prev,pc[:,:nc],equal_nan=True,rtol=1.e-7,atol=1.e-9)
    np.testing.assert_allclose(vol[20:],med[20:,:nc],equal_nan=True,rtol=1.e-7,atol=1.e-9)
    assert np.isnan(prev[~same]).all()
    if m!='TR':assert np.all(pc[:,:nc][~same]==1.)
    else:assert not (~same[100:]).any()
    print(m,nc,len(same),(~same[20:]).sum(),flush=True)
    return same
if __name__=='__main__':
    stato39.bank={m:w.mercato(m) for m in aree}
    ok_date={m:check(m) for m in aree}
    with tempfile.TemporaryDirectory() as tmp:
        stato39.Q=Path(tmp)
        rows=batch(replica)
    if not sys.argv[1:]:salva('provenienza',rows,'area gruppo primo_t date_attive ordini_con_precedente inizializzazioni_mercato_dopo20 casi repliche ripristini riscontri_W38 cambi_stato'.split())
