"""Verifica su casi storici F13 e F15 e perturbazioni isolate in memoria."""
from pathlib import Path
import numpy as np
import verifica as v

assert __debug__
for m in ('TR','USA','EU'):
    base,p,d,mesi=v.mercato_esteso(Path('orig'),Path('sim8'),m)
    confronti=0
    rilevate=0
    stats=v.tabella(Path(f'sim13r/{m}_esiti.csv'),lambda r:r['chiave'])
    hstats=v.tabella(Path(f'sim15b/{m}_esiti.csv'),lambda r:r['chiave'])
    with (np.load(f'sim13r/{m}_piani.npz') as p13,np.load(f'orig/run/{m}_rischionav.npz') as H,
          np.load(f'sim13r/{m}_nav.npz') as n13,np.load(f'sim13r/{m}_ordini.npz') as o13,
          np.load(f'sim15b/{m}_piani.npz') as ph,np.load(f'sim15b/{m}_nav.npz') as nh,
          np.load(f'sim15b/{m}_ordini.npz') as oh):
        for g in v.GRUPPI:
            storico={k:tuple(ar[g+'_'+k+'_'+tag] for tag in ('ids','w','q'))+(np.zeros(len(d),int),)
                     for k,ar in [('Z',p13),('h',ph)]}
            Z=storico['Z']
            h=storico['h']
            voci={u:(h if u in 'bdevrx' else Z)[:3]+(np.full(len(d),v.MODI.get(u,0),int),) for u in v.REGOLE}
            yh=H[f'lungo_{g}_c1_H_EJ']
            curve={(sc,k):(nh[f'lungo_{g}_{sc}_h'] if k in 'hbdevrx' else n13[f'lungo_{g}_{sc}_Z'])
                   for sc in ('c1','c2') for k in v.CANDIDATI}
            forti=yh[mesi[1:]]/yh[mesi[:-1]]>=1.1
            diario={}
            for t,j in enumerate(mesi[:-1]):
                quest=np.flatnonzero(mesi[1:]+5<=j)
                diario[g,t]=dict(giorno=str(d[j]),P='Z',C='Z',L='Z',N='Z',n=len(quest),
                    ultimo=mesi[quest[-1]+1] if len(quest) else -1,forti=forti[quest].sum())
            def aggiorna(j,c):
                gap=np.array([[np.diff(np.log(c[sc,k][mesi]/c[sc,'Z'][mesi])) for k in v.CANDIDATI] for sc in ('c1','c2')])
                for i,(b,e) in enumerate(zip(mesi[:-1],mesi[1:])):
                    mask=(mesi[1:]+5<=b)&forti
                    n=((gap[:,:,mask].sum(2)>=np.log(.99)-1.e-12).all(0)).sum()
                    j[g,i]=dict(j[g,i],ammessi=n,**dict.fromkeys('hrvx',(h[2][b:e]!=Z[2][b:e]).any(1).sum()))
            aggiorna(diario,curve)
            def controlla(x=voci,j=diario,c=curve):
                return v.verifica_trasmissione(g,base,p,mesi,x,storico,yh,c,j)
            _,res=controlla()
            if g!='FULL':continue
            if m=='TR':assert res['ordinari47']==44 and res['forti']==13 and res['ordinari22_23']==22
            # Caso con veto certo. Il finanziamento separato non cambia il piano Z,
            # ma un fattore dei mesi forti dimezzato blocca la selezione del piano a.
            t1=next(t for t in range(82) if diario[g,t]['forti']>=2 and diario[g,t]['n']>=12)
            def esercizio(sel):
                x=voci.copy()
                j=diario.copy()
                x[sel]=tuple(a.copy() for a in voci[sel])
                x[sel][3][mesi[t1]:mesi[t1+1]]=1
                j[g,t1]=dict(j[g,t1],**{sel:'a'})
                return x,j
            for sel in v.MENSILI:controlla(*esercizio(sel))
            errori=0
            for k in ('primo','peso','passivo','P','L','C','N','data','ultimo','forti','n',
                      'separato','ottimo','misto','scadenza','veto1','veto2','incrocio'):
                x=voci.copy()
                j=diario.copy()
                c=curve.copy()
                if k in ('primo','peso','passivo'):
                    i,w,q,f=x['o']=tuple(u.copy() for u in voci['o'])
                    t=np.flatnonzero(w[:,0]>0)[0]
                    if k=='primo':i[t,0]=(i[t,0]+1)%len(p['ix'])
                    if k=='peso':w[t,0]*=.95
                    if k=='passivo':q[t]=[0.,0.]
                elif k in ('ultimo','n','forti'):
                    j[g,60]=dict(j[g,60],**{k:j[g,60][k]+1})
                elif k in ('separato','ottimo','misto'):
                    u={'separato':'b','ottimo':'d','misto':'e'}[k]
                    x[u]=tuple(a.copy() for a in voci[u])
                    x[u][3][1]=0
                elif k=='scadenza':
                    x['r']=tuple(a.copy() for a in voci['r'])
                    x['r'][2][0]=[0.,0.]
                elif k in ('veto1','veto2'):
                    x,j=esercizio('C' if k=='veto1' else 'P')
                    sc='c'+k[-1]
                    c[sc,'a']=curve[sc,'a'].copy()
                    c[sc,'a'][mesi[1+np.flatnonzero(forti)[0]]:]*=.5
                    aggiorna(j,c)
                elif k=='incrocio':
                    x,j=esercizio('P')
                    x['P'][3][mesi[t1]+1]=2
                else:
                    j[g,60]=dict(j[g,60],**({k:'a'} if k!='data' else {'giorno':'2020-01-01'}))
                try: controlla(x,j,c)
                except AssertionError:errori+=1
                else:raise ValueError(k)
            assert errori==18
            with np.load(f'orig/work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
            for b in (0,48):
                for sc in v.SCENARI:
                    pref=('lungo' if b==0 else 'breve')+'_'+g+'_'+sc+'_'
                    diff=~v.coincide(Z,h)
                    primo=mesi[b]+int(np.flatnonzero(np.r_[diff[mesi[b]:],True])[0])
                    v.prefisso(nh[pref+'h'],oh[pref+'h'],n13[pref+'Z'],o13[pref+'Z'],primo,mesi[b],int(sc[1]))
                    for r in 'Zh':
                        key=pref+r
                        vals,a=(n13[key],o13[key]) if r=='Z' else (nh[key],oh[key])
                        ids,w,q,f=storico[r]
                        cap=v.tetto(p,base,g,ids,w)
                        def run(av=a,s=vals):
                            return v.conto(p,sc,mesi[b],ids,w,q,base[g+'_br'],cap,dist,s,av)
                        res=run()
                        v.confronta((stats if r=='Z' else hstats)[key],vals,d,mesi,b,res)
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
    assert confronti==16 and rilevate==5
    print(m,'conti Z e h riconciliati',confronti,'anomalie degli eventi rilevate',rilevate,'errori dei piani rilevati',errori,flush=True)
