"""Verifica degli invarianti su casi F11 e perturbazioni isolate in memoria."""
from pathlib import Path
import numpy as np
import verifica as v

assert __debug__
for m in ('TR','USA','EU'):
    base,p,d,mesi=v.mercato_esteso(Path('orig'),Path('sim8'),m)
    confronti=0
    rilevate=0
    with (np.load(f'sim11/{m}_piani.npz') as p11,np.load(f'orig/run/{m}_rischionav.npz') as H,
          np.load(f'sim11/{m}_nav.npz') as n11,np.load(f'sim11/{m}_ordini.npz') as o11):
        for g in v.GRUPPI:
            storico={k:tuple(p11[g+'_'+k+'_'+tag] for tag in ('ids','w','q')) for k in ('T','Q')}
            # Caso limite. Pari merito di tutti i piani, nessun intervento.
            T=storico['T']
            voci={u:T for u in v.REGOLE}
            yh=H[f'lungo_{g}_c1_H_EJ']
            curve=dict.fromkeys(v.CANDIDATI,n11[f'lungo_{g}_c1_T'])
            diario={(g,t):dict(giorno=str(d[j]),h1=-1,h2=-1,P='T',G='T',N='T',**dict.fromkeys('BACRDV',0)) for t,j in enumerate(mesi[:-1])}
            def controlla(x=voci,j=diario):
                return v.verifica_trasmissione(g,base,p,mesi,x,T,yh,curve,j)
            _,res=controlla()
            if g!='FULL':continue
            if m=='TR':assert res['ordinari47']==44 and res['forti']==13
            errori=0
            for k in ('primo','peso','passivo','P','G','N','settimana'):
                x=voci.copy()
                j=diario.copy()
                if k in ('primo','peso','passivo'):
                    i,w,q=x['W']=tuple(u.copy() for u in T)
                    t=np.flatnonzero(w[:,0]>0)[0]
                    if k=='primo':i[t,0]=(i[t,0]+1)%len(p['ix'])
                    if k=='peso':w[t,0]*=.95
                    if k=='passivo':q[t]=[0.,0.]
                else:
                    j[g,60]=dict(j[g,60],**({k:'A'} if k!='settimana' else {'h1':0}))
                try: controlla(x,j)
                except AssertionError:errori+=1
                else:raise ValueError(k)
            assert errori==7
            with np.load(f'orig/work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
            for b in (0,48):
                for sc in v.SCENARI:
                    for r in ['T','Q']:
                        key=('lungo' if b==0 else 'breve')+'_'+g+'_'+sc+'_'+r
                        vals,a=n11[key],o11[key]
                        ids,w,q=storico[r]
                        cap=v.tetto(p,base,g,ids,w)
                        def run(av=a,s=vals):
                            return v.conto(p,sc,mesi[b],ids,w,q,base[g+'_br'],cap,dist,s,av)
                        res=run()
                        confronti+=1
                        if sc=='c1' and b==0 and r=='T':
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
    assert confronti==16 and rilevate==5
    print(m,'conti F11 riconciliati',confronti,'anomalie introdotte e rilevate',rilevate,'errori piani rilevati',errori)
