"""Controprova del supplemento. Riusa la contabilità per eventi del controllo principale."""
from verifica import *
REGOLE='UT OT YT FT RT FR'.split()
def verifica_trasmissione(g,base,p,mesi,voci,T,yh,curve,t,h,yi,coppie,diario,M):
    idsH=np.r_[base['ix'],len(p['ix']),len(p['ix'])+1][base[g+'_ids']]
    H=idsH,base[g+'_w'],np.tile([1.,0.],(len(yi),1))
    sotto=np.r_[False,stallo(curve['T'])[mesi[1:-1]-1]]
    giorni=np.repeat(sotto,np.diff(mesi));a=mesi[:-1]-1
    aumenta=np.array([i>=63 and yi[i]>yi[i-63] and yi[i]/yi[i-63]>yh[i]/yh[i-63] for i in a])
    ids,w,q=T;plans=dict(voci,T=T)
    for k,v in voci.items():
        verifica_piano(v[0],v[1],p)
        assert_same(v[1],w)
        assert coincide(v,T)[:-1][~giorni].all()
    assert coincide(voci['OT'],M)[:-1][giorni].all()
    for k in ('UT','RT'):
        out=ids.copy()
        for i in np.flatnonzero(giorni&(w[:-1,1]>0)):
            if k=='UT':j=M[0][i,1]
            else:
                r=np.searchsorted(h,i,side='right')-1
                if r<0:continue
                l,r2=coppie[r,0];j=r2 if w[i,0]>0 and l==ids[i,0] else l
            if w[i,0]==0 or ids[i,0]!=j:out[i,1]=j
        assert coincide(voci[k],(out,w,q))[:-1].all()
    q1=q.copy()
    for i,b in enumerate(mesi[:-1]):
        if not (aumenta[i] and sotto[i]):continue
        for j in range(b,mesi[i+1]):
            if q[j].sum()==1 and q[j,1]<.75:q1[j]+=[-.25,.25]
    assert coincide(voci['YT'],(ids,w,q1))[:-1].all()
    logH=np.diff(np.log(yh[mesi]));forte=yh[mesi[1:]]/yh[mesi[:-1]]>=1.1
    u={}
    for k,v in curve.items():
        r=np.diff(np.log(v[mesi]))
        u[k]=r+.5*np.minimum(0.,r)-.01*stallo(v)[mesi[1:]]-np.maximum(logH-r,0)*forte
    for i,b in enumerate(mesi[:-1]):
        ix=np.flatnonzero(mesi[1:]+5<=b)
        for k,poss in [('FT',['T','UT','OT','YT']),('FR',['T','RT','YT'])]:
            pick='T'
            if sotto[i] and len(ix)>=12:
                ww=2.**((ix-i)/12);ww=(1/len(ix)+ww/ww.sum())*(1+sotto[ix].astype(int))
                score=[np.average(u[l][ix],weights=ww) for l in poss]
                pick=next(l for l,x in zip(poss,score) if x>=max(score)-1e-12)
            assert diario[g,i][k]==pick and coincide(voci[k],plans[pick])[b:mesi[i+1]].all()
    return H,dict(gruppo=g,stallo=int(sotto.sum()),mesi=len(sotto),errori=0)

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
    src3=Path(os.environ.get('F12_SIM3',src8.parent/'sim3'))
    source=src.parent/'sim12'
    with (np.load(source/f'{m}_piani.npz') as pp,np.load(src3/f'{m}_nav.npz') as n3,np.load(src/f'{m}_piani.npz') as pianificati,np.load(src/f'{m}_nav.npz') as nav,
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
            yi=n3[f'lungo_{g}_c1_I']
            curve={k:nav[f'lungo_{g}_c1_{k}'] for k in ['UT','OT','YT','RT']}
            curve['T']=n11[f'lungo_{g}_c1_T']
            with np.load(source/f'{m}_{g}_fit.npz') as info:
                t,h,coppie=info['t'],info['h'],info['coppie']
            try:
                H,riga=verifica_trasmissione(g,base,p,mesi,voci,T,yh,curve,t,h,yi,coppie,diario,tuple(pp[g+'_M_'+k] for k in ('ids','w','q')))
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
                            altro={'FT':'UT','FR':'RT'}.get(k)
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
