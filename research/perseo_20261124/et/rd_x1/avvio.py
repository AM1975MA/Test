"""Diagnosi dell'avvio dopo aver osservato X2. Stessa regola, aggiungere le sole cinque sedute anteriori."""
from simula import P,Q,aree,contabile
from motore2 import prepara
from capienza import retro
from criteri import G,S
import numpy as np,pandas as pd,multiprocessing as mp
assert __debug__
def job(g):
    ids,w,q=plans[g]
    mode,br,cp,shock=states[g]
    with np.load(f'orig/work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    sim=prepara(e,arrays,e['vol']);rows=[];arch={}
    for sc,(lag,part,bp,slip) in S.items():
        y,o,*_=sim(m,ids,w,mode,dist,cp,0,n-1,lag=lag,bp=bp,slip=slip,intere=1,volume=part,shock=shock,
            variante='E',vincolo='J',quote=q,bm=bm,storico5=lim[part])
        rec,expo=contabile(y,o,e,sc,S[sc],False)
        tag='lungo_'+g+'_'+sc+'_Z'
        z=refy[tag];delta=np.where(y!=z)[0];t=int(delta[0]) if len(delta) else None
        rows.append(dict(area=m,gruppo=g,scenario=sc,prima_divergenza=str(e['days'][t])[:10] if t is not None else '',
            finale_Z=z[-1],relativo=100*(y[-1]/z[-1]-1),archivio_identico=np.array_equal(z,y) and np.array_equal(o,refo[tag]),**rec))
        if g=='FULL':
            arch[sc]=y;arch[sc+'_o']=o
    if arch:np.savez_compressed(Q/f'{m}_avvio.npz',**arch)
    return rows
if __name__=='__main__':
    rows=[]
    for m in ['USA','EU']:
        with np.load(f'sim8/{m}_mercato.npz') as z:e=dict(z)
        n,N=e['op'].shape;bm=int(e['bm'])
        arrays=tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(None,)
        with np.load(f'tmp8/data/Perseo_F29/frozen/corrette/{m}.npz') as ar:
            idx=pd.DatetimeIndex(ar['dates']).get_loc(e['days'][0]);assert idx>=25
            v=ar['volume'][idx-25:idx+5];op=ar['open'][idx-5:idx+5]
            med=pd.DataFrame(v).fillna(0.).rolling(20).median().shift().to_numpy()[20:]
            np.testing.assert_array_equal(med[5:],e['med'][:5])
            np.testing.assert_array_equal(v[25:],e['vol'][:5])
            np.testing.assert_array_equal(np.isfinite(op[5:]),e['ok'][:5])
            warm={k:np.vstack([b,e[k]]) for k,b in [('med',med[:5]),('ok',np.isfinite(op[:5])),('vol',v[20:25])]}
        lim={p:retro(warm,p)[5:] for p in [.1,.01]}
        for p in lim:np.testing.assert_array_equal(lim[p][5:],retro(e,p)[5:])
        with np.load(f'sim13r/{m}_piani.npz') as z:
            plans={g:tuple(z[g+'_Z_'+k] for k in ['ids','w','q']) for g in G}
        with np.load(f'orig/run/{m}_piani.npz') as z:
            states={g:tuple(z[g+'_'+k] for k in ['mode','br','cap','shock']) for g in G}
        refy={};refo={}
        for tab,kind in [(refy,'nav'),(refo,'ordini')]:
            with np.load(f'sim13r/{m}_{kind}.npz') as z:
                for g in G:
                    for sc in S:
                        k='lungo_'+g+'_'+sc+'_Z';tab[k]=z[k]
        with mp.get_context('fork').Pool(5) as pool:
            for z in pool.imap_unordered(job,G):rows.extend(z)
        print(m,len(rows),flush=True)
    t=pd.DataFrame(rows).sort_values(['area','gruppo','scenario'])
    assert len(t)==248
    t.to_csv(P/'avvio.csv',index=False,float_format='%.13g')
    print(t[t.gruppo=='FULL'][['area','scenario','prima_divergenza','finale','relativo','archivio_identico']].round(5).to_string(index=False))
