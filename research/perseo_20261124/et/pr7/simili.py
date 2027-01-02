"""Esperimento supplementare PR7E, senza capienza, solo prezzi passati."""
from conferma import *
from functools import lru_cache
def procedura(e):
    market(e);bm=int(e['bm']);n,N=e['op'].shape
    listing=pd.to_datetime(e['meta'].listing,errors='coerce').values
    @lru_cache(maxsize=None)
    def possibili(t,orig):
        if t<64:return ()
        i=(e['cnt'][t-1]-e['cnt'][t-64]==63)&(listing<=e['days'][t-1])
        if not i[orig]:return ()
        i[bm]=False;i[orig]=False;ix=np.flatnonzero(i)
        x=e['r'][t-63:t,orig];c=e['r'][t-63:t,ix]
        assert np.isfinite(x).all() and np.isfinite(c).all()
        if x.std()<1e-10:return ()
        corr=(x-x.mean())@c/len(x)/x.std()/c.std(0).clip(min=1e-10)
        dev=np.sqrt(np.mean((c-x[:,None])**2,axis=0))
        ok=(corr>=.90)&(dev<=.5*x.std())
        return tuple(ix[ok][np.argsort(dev[ok],kind='stable')])
    def proc(j,w,att,amm,backup=None):
        a,b=j.copy(),w.copy();memo={};log=np.zeros(w.shape,int)
        for t in range(len(j)):
            pos=[i for i in range(2) if w[t,i]>0]
            use={j[t,i] for i in pos if amm[j[t,i]]}
            prev=memo;memo={}
            miss=[i for i in pos if not amm[j[t,i]]]
            if not miss:continue
            if att[t]>0:
                for i in sorted(miss,key=lambda k:(-w[t,k],j[t,k])):
                    orig=j[t,i]
                    r=prev.get(orig,-1)
                    if r<0 or r in use or not e['ok'][t-1,r]:
                        r=next((x for x in possibili(t,orig) if amm[x] and x not in use),-1)
                    memo[orig]=r
                    if r>=0:a[t,i]=r;use.add(r);log[t,i]=1
            if backup is not None:
                jj,ww=backup
                avail=[x for x,y in zip(jj[t],ww[t]) if y>0 and x not in use]
            else:avail=[]
            for i in miss:
                if log[t,i]>0:continue
                if avail:a[t,i]=avail.pop(0);log[t,i]=2
                else:b[t,i]=0;log[t,i]=3
        assert amm[a[b>0]].all() and not np.any((a[:,0]==a[:,1])&(b.min(1)>0))
        return a,b,log
    return proc
def main():
    lib.init();e=area('TR');mo=e['mo']
    u,A,j,w,q,av,same,bw=leggi()
    old=np.load('priv6/calcolo.npz')
    top=pd.read_csv(PV/'contributi.csv').query("modello=='G6B' and ritardo==2").iloc[:3].id.to_numpy()
    ex=~np.isin(np.arange(len(u)),top)
    comp=np.load(PV/'incroci.npz');run=procedura(e)
    bf,t0,_,_,Q0=lib.PRE(e,'FULL',lib.F[0])
    rows=[];out={};sint=[];coppie=[];mi=[];diff=[]
    for h,g in enumerate(G):
        fn,t,_,_,Q=lib.PRE(e,g,lib.F[0])
        def prova(label,ref,amm,base,f,b,backup):
            jj,ww,log=run(j[base],w[base],b[:,0],amm,backup)
            if h in [0,1,7,30]:
                for cut in [192,817,1493]:
                    p=run(j[base,:cut],w[base,:cut],b[:cut,0],amm,None if backup is None else tuple(x[:cut] for x in backup))
                    for src,ver in zip([jj,ww,log],p):np.testing.assert_array_equal(src[:cut],ver)
            for d in [2,1,0]:
                py=h in (0,1,2,29,30)
                y,o,c,err=execute(f,t['Z'],b,jj,ww,'n'+str(d),py)
                assert (amm[o['id']]|(o['id']==int(e['bm']))).all()
                refnav=comp[g+'_'+str(d)+'_'+ref]
                name=g+'_'+label+str(d);out[name]=y;out[name+'o']=o
                wt=bw[base,:-d-1];stat=log[:-d-1]
                rows.append(dict(gruppo=g,ritardo=d,prova=label,rif=ref,**metrics(y,mo),**trace(e,y,o),errore=err,python=int(py),prima=refnav[-1],diff=y[-1]-refnav[-1],assente=wt[stat>0].sum(),simile=wt[stat==1].sum(),cassa_fallback=wt[stat==3].sum()))
        if h:
            prova('simile','mancanti',A[h-1],0,bf,Q0,(j[h],w[h]))
            prova('simileC','cassa',A[h-1],0,bf,Q0,None)
        prova('tolti','meno3',ex&A[h-1] if h else ex,h,fn,Q,None)
    save(rows,'proxy',True);np.savez_compressed(PV/'proxy.npz',**out)
    tab=pd.DataFrame(rows)
    for (d,k),x in tab.groupby(['ritardo','prova'],sort=False):
        for zona,gs in [('TR',G[:1]),('media30',G[1:])]:
            a=x[x.gruppo.isin(gs)]
            if not len(a):continue
            assert len(a)==len(gs)
            sint.append(dict(paniere=zona,ritardo=d,prova=k,base=a.rif.iloc[0],**a[['prima','saldo','diff','r22','r47','r13','vol','calo','cassa']].mean().to_dict(),copertura=100*a.simile.sum()/max(1e-12,a.assente.sum()),in_cassa=100*a.cassa_fallback.sum()/max(1e-12,a.assente.sum()),vince=(a['diff']>1e-7).sum(),n=len(gs),errore=a.errore.max(),controlli_python=a.python.sum()))
            if d==2:richieste(zona+k,np.mean([out[g+'_'+k+str(d)] for g in gs],axis=0))
    save(sint,'simili')
    for d in [2,1,0]:
        for model in ['G6B','RQK']:
            arg=dict(ritardo=d,modello=model)
            end=np.array([old[g+'n'+str(d)+model][-1] for g in G[1:]])
            counts=A[:,top].sum(1)
            for n in range(4):
                sel=end[counts==n]
                if len(sel):mi.append(dict(**arg,nomi=n,n=len(sel),media=sel.mean(),mediana=np.median(sel),minimo=sel.min(),massimo=sel.max()))
            for k,mask in zip([1,2,3,123],[*A[:,top].T,counts>=2]):
                assert (mask[::2]^mask[1::2]).all()
                f=np.where(mask[::2],end[::2],end[1::2]);b=np.where(mask[::2],end[1::2],end[::2])
                diff.append(dict(**arg,nome=k,presente=f.mean(),assente=b.mean(),scarto=(f-b).mean(),mediana_scarto=np.median(f-b),vince=(f>b).sum(),n=15))
    save(mi,'presenze3');save(diff,'coppie3')
if __name__=='__main__':main()
