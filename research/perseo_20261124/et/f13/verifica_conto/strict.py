"""F13 verifica supplementare a soglia stretta. Usa i controlli contabili per eventi."""
from verifica import *
REGOLE='CS VS WS ES LS PS PM'.split()
CANDIDATI='TCVWEUL'
def vincitori(mesi,yh,curve):
    # Le uniche informazioni in ingresso sono i saldi di apertura c1.
    assert set(curve)==set(CANDIDATI)
    esiti=np.stack([np.diff(np.log(curve[k][mesi])) for k in CANDIDATI])
    forti=yh[mesi[1:]]/yh[mesi[:-1]]>=1.1
    hj=np.diff(np.log(yh[mesi]))
    stalli=np.stack([stallo(curve[k])[mesi[1:]] for k in CANDIDATI])
    normale=esiti-.5*np.maximum(0.,-esiti)-.01*stalli
    normale[:,forti]=0.
    deficit=np.maximum(0.,np.maximum(esiti[0],hj)-esiti)
    valori={'G':esiti,'N':normale,'P':np.where(forti,-2.*deficit,normale)}
    scelta={k:[] for k in valori}
    maturi=[]
    for i,apr in enumerate(mesi[:-1]):
        js=np.flatnonzero(mesi[1:]+5<=apr)
        ecc=js[forti[js]]
        assert (js<i).all()
        maturi.append((len(js),len(ecc)))
        if len(js)<12 or len(ecc)<2:
            for k in valori:scelta[k].append('T')
            continue
        fi=np.exp2((js-i)/12.)
        pesi=.5*(1./len(js)+fi/fi.sum())
        rapporto=np.exp(np.sum(esiti[:,ecc]-esiti[0,ecc],axis=1))
        assert rapporto[0]==1.
        for k,r in valori.items():
            voti=np.sum(r[:,js]*pesi,axis=1)
            if k=='P':voti[rapporto<.99]=-np.inf
            preferito=next(j for j,x in enumerate(voti) if x>=voti.max()-1.e-12)
            scelta[k].append(CANDIDATI[preferito])
    return scelta,forti,maturi

def verifica_trasmissione(g,base,p,mesi,voci,T,yh,curve,diario,plan0,ys,meta):
    n=len(p['days'])
    idsH=np.r_[base['ix'],len(p['ix']),len(p['ix'])+1][base[g+'_ids']]
    H=idsH,base[g+'_w'],np.tile([1.,0.],(n,1))
    sotto=np.repeat(np.arange(82),np.diff(mesi))
    ids,w,q=T;conta={}
    passa=np.zeros(82,bool)
    h=meta['m_h'];z=meta['m_pred'][:,0];lim=meta['m_base'][:,0]
    passa[np.searchsorted(mesi,h)]=(z>lim+1.e-12)&(z>=.75-1.e-12)
    tutti={k:voci[k+'S'] for k in 'CVWEL'};tutti.update(U=plan0['U'],T=T)
    for k,v in voci.items():
        verifica_piano(v[0],v[1],p);assert_same(v[0][:,0],ids[:,0])
    for i,yes in enumerate(passa):
        assert int(diario[g,i]['regime'])==yes
        a,b=mesi[i:i+2]
        for k in 'CVWEL':
            ref=plan0[k] if yes else plan0['U'] if k=='L' else T
            assert coincide(tutti[k],ref)[a:b].all(),(g,i,k)
    for name,pool,pnl in [('PM',plan0,curve),('PS',tutti,ys)]:
        pick,forti,maturi=vincitori(mesi,yh,pnl)
        for i,k in enumerate(pick['P']):
            q0=k+'S' if name=='PS' and k in 'CVWEL' else k
            assert diario[g,i][name]==q0,(g,i,name,q0)
            assert coincide(voci[name],pool[k])[mesi[i]:mesi[i+1]].all()
        conta[name]=sum(k!='T' for k in pick['P'])
    return H,dict(gruppo=g,**conta,passa=int(passa.sum()),errori=0)

def verifica(radice,src8,src11,src,dest,m):
    assert m in ('TR','USA','EU')
    base,p,d,mesi=mercato_esteso(radice,src8,m)
    n=len(d)
    stats=tabella(src/f'{m}_esiti.csv',lambda r:r['chiave'])
    assert len(stats)==32*len(SCENARI)*len(REGOLE)
    diario=tabella(src/f'{m}_decisioni.csv',lambda r:(r['gruppo'],int(r['t'])))
    assert len(diario)==len(GRUPPI)*82
    dettagli=[]
    controlli=[]
    trasmissione=[]
    src3=Path(os.environ.get('F13_SIM3',src8.parent/'sim3'))
    ref13=src.parent/'sim13'
    with (np.load(ref13/f'{m}_piani.npz') as pp,np.load(ref13/f'{m}_nav.npz') as n13,np.load(src3/f'{m}_nav.npz') as n3,np.load(src/f'{m}_piani.npz') as pianificati,np.load(src/f'{m}_nav.npz') as nav,
          np.load(src/f'{m}_ordini.npz') as ordini,
          np.load(src11/f'{m}_piani.npz') as p11,
          np.load(src11/f'{m}_nav.npz') as n11,np.load(src11/f'{m}_ordini.npz') as o11,
          np.load(radice/f'run/{m}_rischionav.npz') as refnav,np.load(radice/f'run/{m}_rischioordini.npz') as reford):
        assert_same(nav['days'],p['days'])
        assert_same(n3['days'],p['days'])
        assert_same(n11['days'],p['days'])
        assert_same(refnav['days'],p['days'])
        assert set(ordini.files)==set(stats)==set(nav.files)-{'days'}
        for g in GRUPPI:
            with np.load(radice/f'work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
            assert dist.shape[0]==n and dist.shape[1]>=len(p['ix'])
            br=base[g+'_br']
            piani={}
            voci={k:tuple(pianificati[g+'_'+k+'_'+tag] for tag in ('ids','w','q')) for k in REGOLE}
            T=tuple(p11[g+'_T_'+tag] for tag in ('ids','w','q'))
            yh=refnav[f'lungo_{g}_c1_H_EJ']
            assert_same(yh,n3[f'lungo_{g}_c1_H'])
            curve={k:n13[f'lungo_{g}_c1_{k}'] for k in CANDIDATI[1:]}
            curve['T']=n11[f'lungo_{g}_c1_T']
            try:
                plan0={k:tuple(pp[g+'_'+k+'_'+tag] for tag in ('ids','w','q')) for k in CANDIDATI[1:]}
                plan0['T']=T
                ys={k:nav[f'lungo_{g}_c1_{k}S'] if k in 'CVWEL' else curve[k] for k in CANDIDATI}
                with np.load(ref13/f'{m}_{g}_fit.npz') as meta:
                    H,riga=verifica_trasmissione(g,base,p,mesi,voci,T,yh,curve,diario,plan0,ys,meta)
            except Exception:
                print('Piani da esaminare',m,g,flush=True)
                raise
            diffT={k:~coincide(voci[k],T) for k in REGOLE}
            trasmissione.append(dict(area=m,**riga))
            for k,(ids,w,q) in voci.items():
                cambia=~coincide(voci[k],H)
                piani[k]=(ids,w,q,cambia,tetto(p,base,g,ids,w))
            for b in ([0,48] if g=='FULL' else [0]):
                nome='lungo' if b==0 else 'breve'
                inizio=mesi[b]
                for sc in SCENARI:
                    blocco=[]
                    rif=f'{nome}_{g}_{sc}_H_EJ'
                    refv,refa=refnav[rif],reford[rif]
                    referenza=f'{nome}_{g}_{sc}_T'
                    tv,ta=n11[referenza],o11[referenza]
                    parita={}
                    for k in REGOLE:
                        chiave=f'{nome}_{g}_{sc}_{k}'
                        r=stats[chiave]
                        assert (r['area'],r['gruppo'],r['scenario'],r['periodo'],r['regola'])==(m,g,sc,nome,k)
                        v,a=nav[chiave],ordini[chiave]
                        ids,w,q,cambia,cap=piani[k]
                        try:
                            primo=inizio+int(np.flatnonzero(np.r_[cambia[inizio:],True])[0])
                            comuni=prefisso(v,a,refv,refa,primo,inizio,int(sc[1]))
                            # A parità di istruzioni trasmesse nelle prime sedute i conti
                            # devono avere identica sequenza di movimenti fino alla divergenza.
                            diff=inizio+int(np.flatnonzero(np.r_[diffT[k][inizio:],True])[0])
                            comuniT=prefisso(v,a,tv,ta,diff,inizio,int(sc[1]))
                            altro={'WS':'CS','LS':'WS','PM':'PS'}.get(k)
                            if altro is not None:
                                vv,aa=parita[altro]
                                coincide_con=coincide(voci[k],voci[altro])[inizio:]
                                idx=inizio+int(np.flatnonzero(np.r_[~coincide_con,True])[0])
                                prefisso(v,a,vv,aa,idx,inizio,int(sc[1]))
                            parita[k]=(v,a)
                            s=conto(p,sc,inizio,ids,w,q,br,cap,dist,v,a)
                            confronta(r,v,d,mesi,b,s)
                            s['ordini_fuori_pannello_F06']=int((~np.isin(a['id'],base['ix'])).sum())
                            s['saldi_comuni_H']=comuni
                            s['saldi_comuni_T']=comuniT
                        except Exception:
                            print('Anomalia',m,chiave,flush=True)
                            raise
                        blocco.append(s)
                    dettagli.extend(blocco)
                    controlli.append(dict(area=m,periodo=nome,gruppo=g,scenario=sc,**riepilogo(blocco)))
    assert len(dettagli)==len(stats) and len(controlli)==128
    dest.mkdir(parents=True,exist_ok=True)
    scrivi(dest/f'conti_{m}.csv',controlli)
    scrivi(dest/f'piani_{m}.csv',trasmissione)
    res=dict(area=m,**riepilogo(dettagli))
    print(res,flush=True)
    return res

if __name__=='__main__':
    base,fonte8,fonte11,fonte,uscita=map(Path,sys.argv[1:6])
    aree=sys.argv[6:] or ['TR','USA','EU']
    aggregati=[verifica(base,fonte8,fonte11,fonte,uscita,area) for area in aree]
    if len(aree)==3 and set(aree)=={'TR','USA','EU'}:
        scrivi(uscita/'totali.csv',aggregati)
