"""Le caratteristiche non ricevono aperture. Le etichette sono in una funzione separata."""
from opportunita import *
from scipy.stats import rankdata
def gruppo(R,J,valid):
    a=R[:,J];use=np.isfinite(a);x=a[use,None];b=R[use]
    ok=np.isfinite(b);n=ok.sum(0);nn=n.clip(1);b=np.where(ok,b,0)
    sx=(ok*x).sum(0);sy=b.sum(0)
    num=(x*b).sum(0)-sx*sy/nn
    den=np.sqrt((((x*x*ok).sum(0)-sx*sx/nn)*((b*b).sum(0)-sy*sy/nn)).clip(0))
    rho=num/den.clip(1.e-14)
    k=np.flatnonzero(valid&(n>=40)&(den>1.e-13)&(rho>=.35)&(np.arange(len(n))!=J))
    return k[np.argsort(-rho[k],kind='stable')[:5]]
def stampa(L,pc,med,ix,ids,alt,attivi,keep):
    k=np.flatnonzero(keep);loc=np.full(len(keep)+2,-1);loc[k]=np.arange(len(k))
    X=np.zeros((len(ix),2,19));mask=np.zeros(X.shape[:2],bool);hist={};li=[];check=0
    for i,t in enumerate(ix):
        c=L[t:t+64,k];assert c.shape[0]==64
        r5,r21,r63=[c[-1]-c[-1-h] for h in (5,21,63)]
        draw=c[-1]-c[-22:].max(0);good=np.isfinite(r21)&np.isfinite(r63)
        r=np.full(len(k),np.nan)
        if good.any():r[good]=(rankdata(r21[good])+rankdata(r63[good])-1.)/(2*good.sum())
        js=loc[ids[t]];fresh={}
        for j in js:
            if j<0:continue
            init,age,count,prev=hist.get(j,(r[j],0,0,np.nan))
            fresh[j]=(init,age+1,count+int(r[j]>.70),r[j])
        if alt[i]<0:hist=fresh;li.append([]);continue
        X0,ok,_,turn,px,ret,_=w.features(L,pc,med,t,k)
        can=ok&(turn>=47500)&(px<=4750)&(k!=ids[t,0])&(k!=ids[t,1])
        target=np.argmax(np.where(can,X0[:,3]-.35*X0[:,5],-np.inf))
        assert can.any() and k[target]==alt[i];check+=1
        li.append(k[ok])
        for h,j in enumerate(js):
            if not attivi[i,h] or j<0 or j not in hist:continue
            init,age,count,prev=hist[j]
            if not np.isfinite([init,r[j],prev,r[target]]).all():continue
            gr=gruppo(np.diff(c[:59],axis=0),j,np.isfinite(draw)&np.isfinite(r5))
            vals=[np.median(r5[gr]),(r5[gr]>0).mean(),np.median(draw[gr]),0.] if len(gr)>=3 else [0.,.5,0.,1.]
            X[i,h]=[0.,np.log1p(max(0.,np.nan_to_num(turn[j]))/4750),np.log1p(turn[target]/4750),(r21[ok]>0).mean(),
                init,np.log1p(age),count/age,r[j]-init,r[j]-prev,r5[j]-np.nanmedian(r5),r[j]-r[target],
                r5[j],r21[j],draw[j],np.sqrt(np.mean(np.minimum(ret[:,j],0.)**2)),*vals]
            mask[i,h]=True
        hist=fresh
    assert np.isfinite(X).all()
    return X,mask,li,check
def etichette(ap,ix,ids,alt,li,mask):
    y=np.full((*mask.shape,3),np.nan);returns=y.copy()
    for i,t in enumerate(ix):
        if not mask[i].any() or t+6>=len(ap):continue
        with np.errstate(divide='ignore',invalid='ignore'):
            rf=ap[t+6]/ap[t+1]-1
        k=li[i];kk=k[np.isfinite(rf[k])];med=np.median(rf[kk]);other=rf[alt[i]]
        for h in np.flatnonzero(mask[i]):
            rr=rf[ids[t,h]]
            if np.isfinite([rr,med,other]).all():
                y[i,h]=[rr<=med,rr<other,rr<0];returns[i,h]=[rr,med,other]
    return y,returns
def job(pair):
    g,m=pair;z,a,b,stop=carica(g,m);L,ap,pc,med=bank[m]
    ids=b[0][0];ix=a['ix'];alt=a['alt'];end=z['mo'][-1];att=continuano(ids,a)
    X,ok,li,check=stampa(L,pc,med,ix,ids,alt,att,z['keep'])
    cut=z['mo'][48];n=sum(ix<cut)
    Xs,oks,_,_=stampa(L[:cut+63],pc[:cut],med[:cut],ix[:n],ids[:cut],alt[:n],att[:n],z['keep'])
    np.testing.assert_equal(X[:n],Xs);np.testing.assert_equal(ok[:n],oks)
    Y,rr=etichette(ap[:end+1],ix,ids,alt,li,ok)
    pesi=np.stack([bb[1][ix] for bb in b]);use=ok&(pesi[2]>0)
    np.savez_compressed(Q/f'X_{g}_{m}.npz',X=X,ok=ok,ix=ix,alt=alt,pesi=pesi,Y=Y,ritorni=rr)
    row=[g,m,len(ix),n,check,att.sum(),ok.sum(),use.sum(),(use&(X[:,:,18]==0)).sum(),(use&~np.isfinite(Y[:,:,0])).sum()]
    print(*row,flush=True);return row
if __name__=='__main__':
    bank={m:w.mercato(m) for m in aree}
    data=batch(job)
    if not sys.argv[1:]:salva('verifica_segnali',data,'gruppo area revisioni prefisso alternative presenti forza attivi gruppo_ok senza_esito'.split())
