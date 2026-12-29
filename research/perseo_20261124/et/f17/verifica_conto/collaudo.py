"""Verifica su F13 Z e casi di trasmissione sintetici, perturbati solo in memoria."""
from pathlib import Path
import numpy as np
import verifica as v

assert __debug__
for m in ('TR','USA','EU'):
    base,p,d,mesi=v.mercato_esteso(Path('orig'),Path('sim8'),m)
    confronti=0
    rilevate=0
    stats=v.tabella(Path(f'sim13r/{m}_esiti.csv'),lambda r:r['chiave'])
    with (np.load(f'sim13r/{m}_piani.npz') as p13,np.load(f'orig/run/{m}_rischionav.npz') as H,
          np.load(f'sim13r/{m}_nav.npz') as n13,np.load(f'sim13r/{m}_ordini.npz') as o13):
        for g in v.GRUPPI:
            Z=tuple(p13[g+'_Z_'+tag] for tag in ('ids','w','q'))+(np.zeros(len(d),int),)
            voci={u:Z[:3]+(np.full(len(d),v.CANDIDATI.find(u) if u in v.CANDIDATI else 0,int),)
                  for u in v.REGOLE}
            yh=H[f'lungo_{g}_c1_H_EJ']
            curve={(sc,k):n13[f'lungo_{g}_{sc}_Z'] for sc in ('c1','c2') for k in v.CANDIDATI}
            forti=yh[mesi[1:]]/yh[mesi[:-1]]>=1.1
            base_ordini=o13[f'lungo_{g}_c1_Z']
            costi=v.frazioni_costi(mesi,curve['c1','Z'],base_ordini)
            for i,(b,e) in enumerate(zip(mesi[:-1],mesi[1:])):
                mask=(base_ordini['day']>=b)&(base_ordini['day']<e)
                assert abs(costi[i]*curve['c1','Z'][b]-base_ordini[mask]['fee'].sum())<1.e-7
            # Solo M finge un risparmio per collaudare la logica del vincolo.
            costi={k:costi*(.5 if k=='M' else 1.) for k in v.CANDIDATI}
            diario={}
            for t,j in enumerate(mesi[:-1]):
                quest=np.flatnonzero(mesi[1:]+5<=j)
                diario[g,t]=dict(giorno=str(d[j]),P='Z',C='Z',N='Z',n=len(quest),
                    ultimo=mesi[quest[-1]+1] if len(quest) else -1,forti=forti[quest].sum(),
                    ammessi=1+int(costi['Z'][quest].sum()>0))
            def controlla(x=voci,j=diario,c=curve,s=costi):
                return v.verifica_trasmissione(g,base,p,mesi,x,Z,yh,c,s,j)
            _,res=controlla()
            if g!='FULL':continue
            if m=='TR':assert res['ordinari47']==44 and res['forti']==13 and res['ordinari22_23']==22
            t1=next(t for t in range(82) if diario[g,t]['forti']>=2 and diario[g,t]['n']>=12)
            def esercizio(sel,reg='M',t=t1):
                x=voci.copy()
                j=diario.copy()
                x[sel]=tuple(a.copy() for a in voci[sel])
                x[sel][3][mesi[t]:mesi[t+1]]=v.CANDIDATI.index(reg)
                j[g,t]=dict(j[g,t],**{sel:reg})
                return x,j
            for sel in v.MENSILI:controlla(*esercizio(sel))
            controlla(*esercizio('N','S'))
            errori=0
            for k in ('primo','peso','passivo','P','C','N','data','ultimo','forti','n',
                      'modalita','ammessi','prematuro','costoC','costoP','veto1','veto2','incrocio'):
                x=voci.copy()
                j=diario.copy()
                c=curve.copy()
                if k in ('primo','peso','passivo','modalita'):
                    i,w,q,f=x['A']=tuple(u.copy() for u in voci['A'])
                    t=np.flatnonzero(w[:,0]>0)[0]
                    if k=='primo':i[t,0]=(i[t,0]+1)%len(p['ix'])
                    if k=='peso':w[t,0]*=.95
                    if k=='passivo':q[t]=[0.,0.]
                    if k=='modalita':f[t]=0
                elif k in ('ultimo','n','forti','ammessi'):
                    j[g,60]=dict(j[g,60],**{k:j[g,60][k]+1})
                elif k=='prematuro':
                    x,j=esercizio('N','M',t1-1)
                elif k in ('costoC','costoP'):
                    x,j=esercizio(k[-1],'S')
                elif k in ('veto1','veto2'):
                    x,j=esercizio('P')
                    sc='c'+k[-1]
                    c[sc,'M']=curve[sc,'M'].copy()
                    ultimo=mesi[1+np.flatnonzero(forti)[0]]
                    c[sc,'M'][ultimo:]*=.5
                    for t,b in enumerate(mesi[:-1]):
                        if ultimo+5<=b:j[g,t]=dict(j[g,t],ammessi=1)
                    # La stessa scelta resta legittima su C quando M è più economico.
                    u,agg=esercizio('C')
                    for t in range(82):agg[g,t]=dict(agg[g,t],ammessi=j[g,t]['ammessi'])
                    controlla(u,agg,c)
                elif k=='incrocio':
                    x,j=esercizio('P')
                    x['P'][3][mesi[t1]+1]=2
                else:
                    j[g,60]=dict(j[g,60],**({k:'M'} if k!='data' else {'giorno':'2020-01-01'}))
                try: controlla(x,j,c)
                except AssertionError:errori+=1
                else:raise ValueError(k)
            assert errori==18
            with np.load(f'orig/work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
            for b in (0,48):
                for sc in v.SCENARI:
                    key=('lungo' if b==0 else 'breve')+'_'+g+'_'+sc+'_Z'
                    vals,a=n13[key],o13[key]
                    ids,w,q,f=Z
                    cap=v.tetto(p,base,g,ids,w)
                    def run(av=a,s=vals):
                        return v.conto(p,sc,mesi[b],ids,w,q,base[g+'_br'],cap,dist,s,av)
                    res=run()
                    v.confronta(stats[key],vals,d,mesi,b,res)
                    confronti+=1
                    if sc=='c1' and b==0:
                        for k in ['fee','price','qty','day','nav','prefisso_nav','prefisso_evento']:
                            aa=a.copy()
                            vv=vals.copy()
                            if k in ('nav','prefisso_nav'):vv[99]+=.01
                            elif k=='prefisso_evento':aa['fee'][0]+=.01
                            else:aa[k][0]+=.5 if k!='day' else 1
                            try:
                                if k.startswith('prefisso'):
                                    v.prefisso(vv,aa,vals,a,mesi[48],0,1)
                                else:run(aa,vv)
                            except AssertionError:
                                rilevate+=1
                                continue
                            raise ValueError(k)
    assert confronti==8 and rilevate==7
    print(m,'conti Z riconciliati',confronti,'anomalie degli eventi e prefissi rilevate',rilevate,'errori dei piani rilevati',errori,flush=True)
