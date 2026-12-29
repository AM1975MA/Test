"""F13 verifica della conferma a 21 sedute, dipendenze e contabilità."""
from verifica import *
REGOLE=list('JKXYZ')
def verifica_trasmissione(g,base,p,mesi,voci,T,H0,I0,diario,plan0,meta,x):
    idsH=np.r_[base['ix'],len(p['ix']),len(p['ix'])+1][base[g+'_ids']]
    H=idsH,base[g+'_w'],np.tile([1.,0.],(len(H0),1))
    ids,w,q=T;conta={}
    h=meta['w_h'];yes=meta['w_pred'][:,0]>=meta['w_base'][:,0]-1.e-12
    def relativo(j,u):
        return H0[j-1]>H0[j-1-u] and H0[j-1]/H0[j-1-u]>I0[j-1]/I0[j-1-u]
    for k,v in voci.items():
        verifica_piano(v[0],v[1],p);assert_same(v[0],ids);assert_same(v[1],w)
    assert_same(x,voci['X'][2])
    for i,(l,r) in enumerate(zip(mesi,mesi[1:])):
        cand=[j for j in h[yes] if l<=j<r and relativo(j,5)]
        fast=next(iter(cand),-1);slow=next((j for j in cand if relativo(j,21)),-1)
        assert int(diario[g,i]['h1'])==fast and int(diario[g,i]['h21'])==slow
        for k in 'JKYZ':
            flag='R' if k=='K' else 'C'
            assert diario[g,i][flag]==plan0[g,i][flag]
            v=(q if k in 'JK' else x)[l:r].copy()
            if int(plan0[g,i][flag]):
                stop=fast if k=='Y' else slow
                for j in range(l,r if stop<0 else stop):
                    if v[j-l].sum()==1 and v[j-l,1]<.75:v[j-l]+=[-.25,.25]
            assert_same(v,voci[k][2][l:r])
    return H,dict(gruppo=g,revisioni=len(mesi)-1,errori=0)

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
    plan0=tabella(ref13/f'{m}_decisioni.csv',lambda r:(r['gruppo'],int(r['t'])))
    with (np.load(src.parent/'sim12'/f'{m}_piani.npz') as pf,np.load(src3/f'{m}_nav.npz') as n3,np.load(src/f'{m}_piani.npz') as pianificati,np.load(src/f'{m}_nav.npz') as nav,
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
            try:
                with np.load(ref13/f'{m}_{g}_fit.npz') as meta:
                    H,riga=verifica_trasmissione(g,base,p,mesi,voci,T,yh,n3[f'lungo_{g}_c1_I'],diario,plan0,meta,pf[g+'_F_q'])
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
                            altro={'Y':'X','Z':'Y','K':'J'}.get(k)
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
