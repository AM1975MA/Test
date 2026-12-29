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
            storici=storico.copy()
            storico.pop("J");storico.pop("K")
            Z=storico['Z']
            voci={u:Z for u in v.REGOLE}
            yh=H[f'lungo_{g}_c1_H_EJ']
            curve=dict.fromkeys(v.CANDIDATI,n13[f'lungo_{g}_c1_Z'])
            forti=yh[mesi[1:]]>=1.1*yh[mesi[:-1]]
            diario={}
            for t,j in enumerate(mesi[:-1]):
                quest=np.flatnonzero(mesi[1:]+5<=j)
                diario[g,t]=dict(giorno=str(d[j]),P='Z',G='Z',N='Z',n=len(quest),
                    ultimo=mesi[quest[-1]+1] if len(quest) else -1,forti=forti[quest].sum(),ammessi=len(v.CANDIDATI))
            for row in diario.values():row.update(dict.fromkeys(v.CANDIDATI[1:],0))
            def controlla(x=voci,j=diario):
                return v.verifica_trasmissione(g,base,p,mesi,x,storico,yh,curve,j)
            _,res=controlla()
            if g!='FULL':continue
            if m=='TR':assert res['ordinari47']==44 and res['forti']==13 and res['ordinari22_23']==22
            # Taglio proporzionale e passivo su tutte le settimane mature
            # di una finestra di test, con quote miste e inattività nei giorni bloccati.
            id0,w0,q0=Z
            finestra=d>=np.datetime64('2021-01-04')
            attivo=finestra&(q0.sum(1)==1)
            indice=attivo&(q0[:,1]>.0)
            assert indice.any()
            sett=(d.astype(int)+3)//7
            xval=voci.copy()
            for u in v.CANDIDATI[1:]:
                q1=q0.copy()
                if u in 'WX':q1[indice,1]-=.25
                else:q1[attivo]*=.75
                xval[u]=id0,w0,q1
            prova_valida={}
            for t,(a,b) in enumerate(zip(mesi[:-1],mesi[1:])):
                counts={k:int((indice if k in 'WX' else attivo)[a:b].sum()) for k in v.CANDIDATI[1:]}
                prova_valida[g,t]=dict(diario[g,t],**counts)
            controlla(xval,prova_valida)
            errori=0
            for k in ('primo','peso','passivo','P','G','N','data','ultimo','ammessi','prematuro','dose','veto','indice','settimana','dipendenza'):
                x=voci.copy()
                j=diario.copy()
                if k in ('primo','peso','passivo'):
                    i,w,q=x['D']=tuple(u.copy() for u in Z)
                    t=np.flatnonzero(w[:,0]>0)[0]
                    if k=='primo':i[t,0]=(i[t,0]+1)%len(p['ix'])
                    if k=='peso':w[t,0]*=.95
                    if k=='passivo':q[t]=[0.,0.]
                elif k in ('ultimo','ammessi'):
                    j[g,60]=dict(j[g,60],**{k:j[g,60][k]+1})
                elif k in ('prematuro','dose','veto','indice','settimana','dipendenza'):
                    x=xval.copy();j=prova_valida.copy()
                    if k=='prematuro':
                        i,w,q=x['A']=tuple(u.copy() for u in xval['A'])
                        q[np.flatnonzero(q0.sum(1)==1)[0]]*=.75
                    if k=='dose':
                        i,w,q=x['A']=tuple(u.copy() for u in xval['A'])
                        q[indice]=q0[indice]-[0,.25]
                    if k=='veto':x['M']=Z
                    if k=='indice':x['W']=xval['A']
                    if k=='settimana':
                        i,w,q=x['A']=tuple(u.copy() for u in xval['A'])
                        a=np.where(attivo)[0];r=a[np.where(np.diff(sett[a])==0)[0][0]]
                        q[r]=q0[r]
                    if k=='dipendenza':x['D']=Z
                else:
                    j[g,60]=dict(j[g,60],**({k:'A'} if k!='data' else {'giorno':'2020-01-01'}))
                try: controlla(x,j)
                except AssertionError:errori+=1
                else:raise ValueError(k)
            assert errori==15
            with np.load(f'orig/work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
            for b in (0,48):
                for sc in v.SCENARI:
                    for r in 'ZJK':
                        key=('lungo' if b==0 else 'breve')+'_'+g+'_'+sc+'_'+r
                        vals,a=n13[key],o13[key]
                        ids,w,q=storici[r]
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
