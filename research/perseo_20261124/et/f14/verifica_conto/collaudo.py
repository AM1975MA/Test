"""Verifica degli invarianti su casi F13 e perturbazioni isolate in memoria."""
from pathlib import Path
import numpy as np
import verifica as v

assert __debug__
for m in ('TR','USA','EU'):
    base,p,d,mesi=v.mercato_esteso(Path('orig'),Path('sim8'),m)
    stats=v.tabella(Path(f"sim13r/{m}_esiti.csv"),lambda r:r["chiave"])
    confronti=0
    rilevate=0
    with (np.load(f'sim13r/{m}_piani.npz') as p13,np.load(f'orig/run/{m}_rischionav.npz') as H,
          np.load(f'sim13r/{m}_nav.npz') as n13,np.load(f'sim13r/{m}_ordini.npz') as o13):
        for g in v.GRUPPI:
            storico={k:tuple(p13[g+'_'+k+'_'+tag] for tag in ('ids','w','q')) for k in 'ZJK'}
            # Caso limite. Pari merito di tutti i piani, nessun intervento.
            Z=storico['Z']
            voci={u:Z for u in v.REGOLE}
            yh=H[f'lungo_{g}_c1_H_EJ']
            curve=dict.fromkeys(v.CANDIDATI,n13[f'lungo_{g}_c1_Z'])
            diario={(g,t):dict(giorno=str(d[j]),P='Z',G='Z',N='Z') for t,j in enumerate(mesi[:-1])}
            def controlla(x=voci,j=diario):
                return v.verifica_trasmissione(g,base,p,mesi,x,storico,yh,curve,j)
            _,res=controlla()
            if g!='FULL':continue
            if m=='TR':assert res['ordinari47']==44 and res['forti']==13 and res['ordinari22_23']==22
            errori=0
            for k in ('primo','peso','passivo','P','G','N','data'):
                x=voci.copy()
                j=diario.copy()
                if k in ('primo','peso','passivo'):
                    i,w,q=x['D']=tuple(u.copy() for u in Z)
                    t=np.flatnonzero(w[:,0]>0)[0]
                    if k=='primo':i[t,0]=(i[t,0]+1)%len(p['ix'])
                    if k=='peso':w[t,0]*=.95
                    if k=='passivo':q[t]=[0.,0.]
                else:
                    j[g,60]=dict(j[g,60],**({k:'A'} if k!='data' else {'giorno':'2020-01-01'}))
                try: controlla(x,j)
                except AssertionError:errori+=1
                else:raise ValueError(k)
            assert errori==7
            with np.load(f'orig/work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
            for b in (0,48):
                for sc in v.SCENARI:
                    for r in 'ZJK':
                        key=('lungo' if b==0 else 'breve')+'_'+g+'_'+sc+'_'+r
                        vals,a=n13[key],o13[key]
                        ids,w,q=storico[r]
                        cap=v.tetto(p,base,g,ids,w)
                        def run(av=a,s=vals):
                            return v.conto(p,sc,mesi[b],ids,w,q,base[g+'_br'],cap,dist,s,av)
                        res=run()
                        v.confronta(stats[key],vals,d,mesi,b,res)
                        confronti+=1
                        if sc=='c1' and b==0 and r=='Z':
                            for k in ['fee','price','qty','day','nav']:
                                aa=a.copy()
                                vv=vals.copy()
                                if k=='nav':vv[99]+=.01
                                else:aa[k][0]+=.5 if k!='day' else 1
                                try:run(aa,vv)
                                except AssertionError:
                                    rilevate+=1
                                    continue
                                raise ValueError(k)
    assert confronti==24 and rilevate==5
    print(m,'conti F13 riconciliati',confronti,'anomalie introdotte e rilevate',rilevate,'errori piani rilevati',errori)
