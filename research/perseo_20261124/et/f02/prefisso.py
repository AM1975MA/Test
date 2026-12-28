"""Seconda esecuzione dei fit senza alcun prezzo del 2024–2026. Controllo degli esiti puramente locali."""
import prevedi as q
from prevedi import *
from proposte import local,choose
def prepare():
    q.extras={};AA.bank={};C.raw={}
    global dts,panels
    dts={};panels={}
    for m in M:
        with np.load(Q/f'pred_FULL_{m}.npz') as ar:
            days=pd.DatetimeIndex(ar['days']);mo=ar['mo']
        with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as b:
            o=pd.DatetimeIndex(b['dates']).get_loc(days[0]);l=np.log(b['close'][:o+mo[-1]])
            np.testing.assert_equal(b['dates'][o:o+mo[-1]],days.values[:-1])
        panels[m]=l
        dts[m]=days[:mo[48]+1]
        l=l[:o+mo[48]].copy()
        C.raw[m]=(None,l,None,o)
        hs=mo[:48]+1+o
        AA.bank[m]=[AA.allarga(l[h-127:h],P.feature(l[h-127:h])) for h in hs]
        q.extras[m]=[extra(l[h-127:h]) for h in hs]
def test(job):
    g,m=job
    with np.load(Q/f'pred_{g}_{m}.npz') as ar:b=dict(ar)
    with np.load(root/f'W19/privato/piani/{g}/{m}_B.npz') as ar:
        v={k:ar[k] for k in ['I','timing','betas','pair']}
    _,l,_,o=C.raw[m]
    z=universe(g,m,v,False,48,dts[m])
    for k in ('scores','loss','ids','top','audit','beta','ends'):
        np.testing.assert_equal(b[k][:len(z[k])],z[k])
    with np.load(Q/f'seg_{g}_{m}.npz') as ar:
        n=len(z['top'])
        pairs,acts=choose(b,l,o,n)
        np.testing.assert_equal(pairs,ar['pairs'][:n])
        np.testing.assert_equal(acts,ar['log'][:n])
        info=local(b,panels[m],o,ar['pairs'])
        for k in info:np.testing.assert_equal(info[k],ar[k])
        assert ar['ix'][-1]+21==ar['mo'][-1] and np.isnan(ar['local'][-1]).all()
    print(m,g,n,len(z['ids']),flush=True)
    return [m,g,n,len(z['ids']),len(z['ids'])*4,len(b['audit'])-1]
if __name__=='__main__':
    prepare()
    jobs=[(g,m) for g in groups for m in M]
    with a.mp.get_context('fork').Pool(int(os.getenv('JOBS',3))) as pool:
        out=pool.map(test,jobs,chunksize=1)
    pd.DataFrame(out,columns='area gruppo revisioni ETF punteggi finestre_entro_ottobre'.split()).to_csv(Q.parent/'prefissi.csv',index=False)
