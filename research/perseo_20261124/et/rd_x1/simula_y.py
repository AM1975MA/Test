from simula import P,Q,contabile,aree
from criteri import G,S
from capienza import retro,verifica
from motore2 import prepara
import numpy as np,pandas as pd,multiprocessing as mp
assert __debug__ and (P/'rumore_y.ok').exists() and (P/'rumore2.ok').exists()
def job(g):
    ids,w,q=plans[g]
    mode,br,cp,shock=states[g]
    with np.load(f'orig/work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    sim=prepara(e,arrays,e['vol']);output=[];arch={}
    for sc,(lag,part,bp,slip) in S.items():
        def run(buy,sell,limit=None,end=n-1):
            return sim(m,ids,w,mode,dist,cp,0,end,lag=lag,bp=bp,slip=slip,intere=1,volume=buy,shock=shock,
            variante='E',vincolo='J',quote=q,bm=bm,vendita=sell,storico5=limit)
        z,o0,*_=run(part,part)
        tag='lungo_'+g+'_'+sc+'_Z'
        np.testing.assert_array_equal(z,refy[tag]);np.testing.assert_array_equal(o0,refo[tag])
        y,o,logs,c=run(part,part,lim[part])
        rec,expo=contabile(y,o,e,sc,S[sc],False)
        num=verifica(e,o,part)
        assert logs[-1]<1.e-6 and c['anticipati']==0
        output.append(dict(area=m,gruppo=g,regola='Y',scenario=sc,**rec,attese=c['attese_dati'],acquisti=num,
            fine_coda=logs[5],max_nomi=logs[6]))
        if g=='FULL':
            for t in (36,48,72):
                cut=mo[t];v,u,*_=run(part,part,lim[part],cut)
                np.testing.assert_array_equal(v,y[:cut+1]);np.testing.assert_array_equal(u,o[o['day']<cut])
            kk='Y_'+sc
            arch[kk]=y;arch[kk+'_o']=o;arch[kk+'_e']=expo
            for b in (1,10):
                for s in (1,10):
                    v,t,lg,counts=run(b/100,s/100)
                    if b==s==int(100*part):np.testing.assert_array_equal(v,z)
                    # Conferma vincoli per ogni lato dopo eventuali precedenti scambi dello stesso giorno.
                    day=t['day'];col=t['id'];prev={}
                    for ix in range(len(t)):
                        k=day[ix];j=col[ix];used=prev.get((k,j),0)+abs(t['qty'][ix])
                        p=(b if t['qty'][ix]>0 else s)/100
                        assert used<=np.floor(p*min(e['med'][k,j],e['vol'][k,j]))
                        prev[k,j]=used
                    contabile(v,t,e,sc,(lag,.10,bp,slip),False)
                    tag=f'{sc}_{b}_{s}';arch[tag]=v
                    arch[tag+'_o']=t
    if g=='FULL':np.savez_compressed(Q/f'{m}_y.npz',**arch)
    return output
if __name__=='__main__':
    rows=[]
    for m in aree:
        with np.load(f'sim8/{m}_mercato.npz') as z:e=dict(z)
        n,N=e['op'].shape;bm=int(e['bm']);mo=e['mo']
        arrays=tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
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
        lim={p:retro(e,p) for p in [.1,.01]}
        with mp.get_context('fork').Pool(6) as pool:
            for z in pool.imap_unordered(job,G):rows.extend(z)
        print(m,len(rows),flush=True)
    df=pd.DataFrame(rows).sort_values(['area','gruppo','scenario'])
    assert len(df)==372
    df.to_csv(P/'y.csv',index=False,float_format='%.13g')
