"""F14. Controllo degli eventi del supplemento con le stesse funzioni di verifica."""
from verifica import *
REGOLE=list("UVWXYE")
CANDIDATI='ZUVWXY'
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
    valori={'E':np.where(forti,-2.*deficit,normale)}
    scelta={k:[] for k in valori}
    maturi=[]
    for i,apr in enumerate(mesi[:-1]):
        js=np.flatnonzero(mesi[1:]+5<=apr)
        ecc=js[forti[js]]
        assert (js<i).all()
        maturi.append((len(js),len(ecc)))
        if len(js)<12 or len(ecc)<2:
            for k in valori:scelta[k].append('Z')
            continue
        fi=np.exp2((js-i)/12.)
        pesi=.5*(1./len(js)+fi/fi.sum())
        rapporto=np.exp(np.sum(esiti[:,ecc]-esiti[0,ecc],axis=1))
        assert rapporto[0]==1.
        for k,r in valori.items():
            voti=np.sum(r[:,js]*pesi,axis=1)
            if k=='E':voti[rapporto<.99*np.exp(-1.e-12)]=-np.inf
            preferito=next(j for j,x in enumerate(voti) if x>=voti.max()-1.e-12)
            scelta[k].append(CANDIDATI[preferito])
    return scelta,forti,maturi


def verifica_trasmissione(g,base,p,mesi,voci,storico,yh,curve,diario):
    n=len(p['days'])
    idsH=np.r_[base['ix'],len(p['ix']),len(p['ix'])+1][base[g+'_ids']]
    wH=base[g+'_w']
    H=idsH,wH,np.tile([1.,0.],(n,1))
    riscontro_H(base,g,idsH,wH)
    Z=storico['Z']
    idsZ,wZ,qZ=Z
    assert_same(wH,wZ)
    assert_same(idsH[:,0],idsZ[:,0])
    giorni=p['days'].astype('datetime64[D]')
    inizio=mesi[:-1]
    fine=mesi[1:]
    t=np.repeat(np.arange(len(inizio)),fine-inizio)
    assert len(t)==n-1
    for i,b in enumerate(inizio):
        assert diario[g,i]['giorno'][:10]==str(giorni[b])
    tutti=dict(voci,**storico)
    riserva=qZ.sum(1)<1.
    for k,(ids,w,q) in tutti.items():
        verifica_piano(ids,w,p)
        assert ids.shape==w.shape==q.shape==(n,2)
        assert np.isin(q,np.arange(5)/4).all() and (q[:,1]<=.75).all() and (q.sum(1)<=1.).all()
        assert ((ids[:,0]!=ids[:,1])|(w.min(1)==0)).all()
        assert_same(ids[:,0],idsZ[:,0])
        assert_same(w,wZ)
        if k not in 'E':assert_same(ids,idsZ)
        if k in 'UVWXY':
            assert coincide(tutti[k],Z)[riserva].all()
    with np.load(sim3/f"{p_area}_nav.npz") as db:
        yi=db[f'lungo_{g}_c1_I']
    # Referenza indipendente dalle previsioni ricalcolata dal calendario.
    settimana=(giorni.astype(int)+3)//7
    scansioni=np.flatnonzero(np.r_[True,np.diff(settimana)!=0])
    scansioni=scansioni[(scansioni>=64)&(scansioni<len(giorni)-1)]
    with np.load(sim14/f'{p_area}_{g}_fit.npz') as db:
        assert_same(scansioni,db['h'])
        previ=db['pred'][:,5];stor=db['base'][:,5]
    for i,apr in enumerate(scansioni):
        stop=scansioni[i+1] if i+1<len(scansioni) else n
        hi=yh[apr-1]/yh[apr-22];ii=yi[apr-1]/yi[apr-22]
        up=yh[apr-1]>yh[apr-6]
        q0=qZ[apr:stop];lib=q0.sum(1)==1
        de=lib&(q0[:,1]>.0)&(ii<1)
        rel=de&(hi>ii)
        us=lib&(ii<1)&(hi<1)&(not up)&(previ[i]<=stor[i]+1.e-12)
        for k in 'UVWXY':
            q=q0.copy()
            if k in 'UVWY':
                sc=de if k=='U' else rel
                q[sc,1]-=.25
                if k=='V' or (k!='U' and up):q[sc,0]+=.25
            if k in 'XY':q[us if k=='X' else us&~rel,0]-=.25
            assert_same(q,voci[k][2][apr:stop])
    for k in 'UVWXY':
        assert_same(voci[k][2][:scansioni[0]],qZ[:scansioni[0]])
    scelte,forti,maturi=vincitori(mesi,yh,curve)
    conta={}
    for k,selected in scelte.items():
        for i,scelta in enumerate(selected):
            row=diario[g,i]
            assert row[k]==scelta,(g,i,k,row[k],scelta,maturi[i])
        for u in set(selected):
            mask=np.asarray(selected)[t]==u
            for matrice,rif in zip(voci[k],tutti[u]):
                assert_same(matrice[:-1][mask],rif[:-1][mask])
        conta['mesi_alternativi_'+k]=sum(x!='Z' for x in selected)
    for k in REGOLE:
        conta['giorni_diversi_'+k]=int((~coincide(voci[k],Z)[:-1]).sum())
    return H,dict(gruppo=g,mesi=len(inizio),ordinari47=int(sum(~forti[:47])),
                  ordinari22_23=int(sum(~forti[24:47])),forti=int(forti.sum()),**conta,errori=0)

def verifica(radice,src8,src13,src,dest,m):
    global p_area
    p_area=m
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
    with (np.load(src/f'{m}_piani.npz') as pianificati,np.load(src/f'{m}_nav.npz') as nav,
          np.load(src/f'{m}_ordini.npz') as ordini,
          np.load(src13/f'{m}_piani.npz') as p13,
          np.load(src13/f'{m}_nav.npz') as n13,np.load(src13/f'{m}_ordini.npz') as o13,
          np.load(radice/f'run/{m}_rischionav.npz') as refnav,np.load(radice/f'run/{m}_rischioordini.npz') as reford):
        assert_same(nav['days'],p['days'])
        assert_same(n13['days'],p['days'])
        assert_same(refnav['days'],p['days'])
        assert set(ordini.files)==set(stats)==set(nav.files)-{'days'}
        for g in GRUPPI:
            with np.load(radice/f'work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
            assert dist.shape[0]==n and dist.shape[1]>=len(p['ix'])
            br=base[g+'_br']
            piani={}
            voci={k:tuple(pianificati[g+'_'+k+'_'+tag] for tag in ('ids','w','q')) for k in REGOLE}
            storico={k:tuple(p13[g+'_'+k+'_'+tag] for tag in ('ids','w','q')) for k in 'Z'}
            yh=refnav[f'lungo_{g}_c1_H_EJ']
            curve={k:(n13 if k in storico else nav)[f'lungo_{g}_c1_{k}'] for k in CANDIDATI}
            try:
                H,riga=verifica_trasmissione(g,base,p,mesi,voci,storico,yh,curve,diario)
            except Exception:
                print('Piani da esaminare',m,g,flush=True)
                raise
            diffZ={k:~coincide(voci[k],storico["Z"]) for k in REGOLE}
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
                    referenza=f'{nome}_{g}_{sc}_Z'
                    zv,za=n13[referenza],o13[referenza]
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
                            diff=inizio+int(np.flatnonzero(np.r_[diffZ[k][inizio:],True])[0])
                            comuniZ=prefisso(v,a,zv,za,diff,inizio,int(sc[1]))
                            altro={'V':'U','W':'V','Y':'W','E':'Y'}.get(k)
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
                            s['saldi_comuni_Z']=comuniZ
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
    base,fonte8,fonte13,fonte,uscita=map(Path,sys.argv[1:6])
    sim3,sim14=map(Path,sys.argv[6:8]);aree=sys.argv[8:] or ['TR','USA','EU']
    aggregati=[verifica(base,fonte8,fonte13,fonte,uscita,area) for area in aree]
    if len(aree)==3 and set(aree)=={'TR','USA','EU'}:
        scrivi(uscita/'totali.csv',aggregati)
