"""Intervento solo sull'insieme dei candidati esterni. Mai usato per stimare il conto di una metà."""
from motore40 import *
import stato39
def matrice(m):
    # La classifica è calcolata prima delle restrizioni. Pesi, input, liquidità ed ETF di partenza rimangono del catalogo.
    z,a,b,stop=carica('FULL',m)
    L,_,pc,med=w.mercato(m)
    with np.load(S/f'dati_FULL_{m}.npz') as ar:
        ix,ids,alt,use,weights,X,Z,held,y,nav=[ar[k] for k in 'ix ids alt use pesi X Z held y nav'.split()]
    with np.load(Q/f'pred_FULL_{m}.npz') as ar:v=ar['v'][4]
    kk=np.flatnonzero(z['keep']);assert np.array_equal(kk,np.arange(len(kk)))
    features=np.empty((len(ix),len(kk),7));score=np.full((len(ix),len(kk)),-np.inf)
    for i,t in enumerate(ix):
        u,good,r5,turn,px,ret,beta=w.features(L,pc,med,t,kk)
        elig=good&(turn>=47500)&(px<=4750)&(kk!=ids[i,0])&(kk!=ids[i,1])
        features[i]=u[:,[2,3,4,5,6,7,12]]
        score[i,elig]=(u[:,3]-.35*u[:,5])[elig]
        if elig.any():
            assert alt[i,0]==score[i].argmax()
            np.testing.assert_equal(features[i,alt[i,0]],Z[i,0])
        else:assert alt[i,0]<0
    return (z,a,piani(b,stop)[4],ix,ids,alt,use,weights[4],X,held[4],y[4],nav[4],v,score,features)
def job(pair):
    g,m=pair
    if g=='FULL':return [],[]
    z,a,plan,ix,ids,alt,use,pesi,X,held,y,nav,v,score,features=bank[m]
    mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    # Leggere esclusivamente la maschera. carica(g,m) cambierebbe anche le distanze di stop del mercato.
    with np.load(old.mot.q/f'seg_{g}_{m}.npz') as rr:sub=rr['keep']
    k=np.flatnonzero(sub)
    with np.load(old.mot.q/'distanze'/'FULL_I.npz') as rr:old.mot.conto.carica(m)['dist']=rr[m]
    new=k[score[:,k].argmax(1)]
    good=np.isfinite(score[np.arange(len(ix)),new])
    new[~good]=-1
    ext=np.repeat(new[:,None],2,axis=1)
    avail=(alt[:,0]>=0)&sub[alt[:,0]]
    assert np.array_equal(avail,(new>=0)&(new==alt[:,0]))
    newuse=use&good[:,None]
    Z=np.repeat(features[np.arange(len(ix)),new.clip(0),None,:],2,axis=1)
    check=np.full((len(stato39.contesti),len(ix),2,2),np.nan)
    check[stato39.contesti.index((2,0,0)),avail]=y[avail,:,:2]
    yy,fee,orders,held2,_,nav2,stats=stato39.confronti(m,z,a,4,copia(plan),ext,newuse,check)
    np.testing.assert_equal(held,held2);np.testing.assert_equal(nav,nav2)
    ok=newuse&(pesi>0)
    np.testing.assert_equal(yy[ok,0],y[ok,0])
    raw,adj,err,age,b,l,log=verificata(Xdata(X,Z,pesi),ok,ok&~held,ix,mo,yy)
    vf=np.stack([raw,adj,err])
    rows=[];obs=[];cache={}
    for tag in ['SOLO_E','QUALITA']:
        pars=cfg[fixed[tag],3:]
        op=scelta(v,*pars);cap=op.copy();cap[~avail]=0
        altop=scelta(vf,*pars)
        for label,opt,other in [('intero',op,alt[:,0]),('vincolo',cap,alt[:,0]),('nuovo',altop,new)]:
            if label!='intero':assert np.all(sub[other[opt.any(1)]])
            V,f,_,er,act,bits,path=simulate(m,(plan,opt,other,np.zeros(len(ix),int)),ix,end,z['keep'])
            if label=='intero':
                with np.load(Q/f'run_FULL_{m}.npz') as ar:
                    j=list(ar['nomi']).index(tag)
                    np.testing.assert_equal(V,ar['v'][j]);np.testing.assert_equal(act,ar['azioni'][j])
            hit=np.flatnonzero(act);c=(act[hit].astype(int)-1)//4
            orig=ids[hit,c];altid=other[hit]
            assert ((bits[hit]>>c)&1==0).all()
            for u,leg in zip(hit,c):obs.append([m,g,tag,label,ix[u],ids[u,leg],other[u],int(act[u]%4==0)])
            stats0=metric(V,days);ref=metric(nav,days)
            rows.append([m,g,tag,label,len(hit),int(avail[hit].sum()),int(sub[orig].sum()),int((sub[orig]&sub[altid]).sum()),
              *[stats0[k]-ref[k] for k in ref],*stats,int(l[:,0].size),int(log[:,0].size)])
    print(g,m,stats,flush=True)
    return rows,obs
if __name__=='__main__':
    old.mot.mot.s.setup_market()
    bank={m:matrice(m) for m in aree}
    rows,obs=zip(*batch(job))
    r=pd.DataFrame(sum(rows,[]),columns='area gruppo metodo livello segnali disponibile originale entrambi CAGR maxDD Calmar Sortino casi replica ripristini controlli mutati rifit calibrazioni'.split())
    h=pd.DataFrame(sum(obs,[]),columns='area gruppo metodo livello t id alternativo cassa'.split())
    if not sys.argv[1:]:
        assert len(r)==540
        priv('proposte_ampiezza',h)
        salva('ampiezza',r)
