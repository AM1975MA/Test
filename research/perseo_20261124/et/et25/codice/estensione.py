"""ET25B. Sensibilità dopo la prima lettura, protocollo 9a55170. Nessuna sostituzione."""
from diagnosi import *
from numpy.lib.stride_tricks import sliding_window_view
def extra(m,a,X):
    d,names,cl,op=dati(m)
    valid=np.isfinite(cl+op)&(cl>0)
    z=np.full((len(X),9),np.nan);z[:,:6]=abs(X[:,:6])
    grp=np.searchsorted(a['j'],np.arange(len(names)+1));count=0
    for j in range(len(names)):
        l,h=grp[j:j+2]
        if l==h:continue
        pos=np.flatnonzero(valid[:,j])
        s=np.searchsorted(pos,a['i'][l:h]-1)
        ret=np.diff(np.log(cl[pos,j]))
        for k,r in enumerate([5,10,21]):
            sd=sliding_window_view(ret,r)[s-r].std(1,ddof=1)
            z[l:h,6+k]=np.log(np.maximum(sd,1e-6))
        if j%13==0 or count<4:
            for t in (l,h-1):
                cc=cl[:a['i'][t],j];cc=cc[valid[:a['i'][t],j]]
                vol=[np.log(max(np.std(np.diff(np.log(cc[-r-1:])),ddof=1),1.e-6)) for r in (5,10,21)]
                np.testing.assert_allclose(z[t,6:],vol,atol=1.e-9)
                count+=1
    assert np.isfinite(z).all()
    return z,count
def projected(g,w):
    n=g[-1,-1];mean=g[-1,:-1]/n
    mat=g[:-1,:-1]/n-np.outer(mean,mean)
    ids=np.r_[0:17,36:45,17:36] if w else np.arange(36)
    r=len(ids)-19
    sd=np.sqrt(np.maximum(mat.diagonal()[ids],1.e-12))
    S=mat[np.ix_(ids,ids)]/np.outer(sd,sd)
    R=mat[ids,45:]/sd[:,None]
    C=S[:r,:r];D=S[:r,r:]
    b=regress(C,R[:r]);p=regress(C,D,1.e-8)
    cross=D-C@p
    E=S[r:,r:]-D.T@p-p.T@cross
    F=R[r:]-p.T@R[:r]-cross.T@b
    if E.diagonal().min()<1.e-8:return None
    sigma=np.sqrt(np.maximum(E.diagonal(),1.e-12))
    coeff=[]
    for s in ([BLOCKS[0],BLOCKS[3],BLOCKS[4]] if w else [BLOCKS[1],BLOCKS[4]]):
        z=sigma[s]
        coeff.append((s,regress(E[s,s]/np.outer(z,z),F[s]/z[:,None],len(z))))
    def evalp(X):
        x=(X[:,ids]-mean[ids])/sd
        base=mean[45:]+x[:,:r]@b
        raw=(x[:,r:]-x[:,:r]@p)/sigma
        res=np.clip(raw,-5.,5.)
        fo=np.stack([base]+[base+res[:,s]@cf for s,cf in coeff],axis=1)
        fo[:,:,0]=np.clip(fo[:,:,0],.01,.99)
        if w:return fo[:,:,2]
        old=np.stack([base]+[base+raw[:,s]@cf for s,cf in coeff],axis=1)
        old[:,:,0]=np.clip(old[:,:,0],.01,.99)
        return fo,raw,old
    return evalp
def train(m,a,ix,X,extra9):
    d,names,cl,op=dati(m)
    W=np.column_stack([X,extra9])
    y=a['r21'];known=np.isfinite(y);i=a['i'];j=a['j'];mo=a['mo']
    month,_=calendario(d);cuts=np.searchsorted(month,list(Q))
    grp=np.searchsorted(j,np.arange(len(names)+1))
    total=np.zeros((len(cuts),49,49))
    ind=np.full((len(ix),4),np.nan,'f4')
    pool=np.full_like(ind,np.nan)
    robust=np.full((len(ix),3,3),np.nan,'f4')
    rawmax=np.full(len(ix),np.nan);field=np.full(len(ix),-1)
    original=np.load(DEST/f'{m}_21.npz')['singolo'][:,[0,2,5]]
    err=0
    for jj in range(len(names)):
        s,t=grp[jj:jj+2]
        if s==t:continue
        ib=np.searchsorted(i[s:t],cuts-21)+s
        er=np.searchsorted(mo[s:t],list(Q)+[len(MONTHS)])+s
        g=np.zeros((49,49))
        for q,stop in enumerate(ib):
            start=ib[q-1] if q else s
            tr=np.flatnonzero(known[start:stop])+start
            if len(tr):
                assert i[tr[-1]]+21<cuts[q]
                Z=np.column_stack((W[tr],targets(y[tr]),np.ones(len(tr))))
                update=Z.T@Z
                total[q]+=update;g+=update
            left,right=er[q:q+2]
            if right<=left or g[-1,-1]<252:continue
            pos=np.searchsorted(ix,left);rg=slice(pos,pos+right-left)
            x=W[left:right]
            fnw=projected(g,True);fn=projected(g,False)
            if fnw is None or fn is None:past=np.flatnonzero(known[s:stop])+s
            if fnw is None:ind[rg]=direct(W[past],targets(y[past]),x,True)[1][:,[0,1,4,5],2]
            else:ind[rg]=fnw(x)
            if fn is None:
                full,limited,raw=direct(W[past],targets(y[past]),x)
                clipped=limited[:,[0,2,5]];old=full[:,[0,2,5]]
            else:clipped,raw,old=fn(x)
            robust[rg]=clipped
            rawmax[rg]=abs(raw).max(1);field[rg]=abs(raw).argmax(1)
            er1=(abs(old-original[rg])/(1+abs(old))).max()
            err=max(err,er1)
    assert err<1.e-6,err
    assert np.array_equal(np.isnan(ind[:,0]),np.isnan(original[:,0,0]))
    tot=total.cumsum(0)
    for q,cut in enumerate(cuts):
        ids=np.flatnonzero((mo[ix]>=3*q)&(mo[ix]<3*q+3))
        assert np.sum((i+21<cut)&known)==tot[q,-1,-1]
        pool[ids]=projected(tot[q],True)(W[ix[ids]])
    assert np.isfinite(pool).all()
    np.savez(DEST/f'{m}_B.npz',singolo=ind,comune=pool,robusto=robust,massimo=rawmax,colonna=field)
    return err
def main():
    allx=[];contrast=[];stress=[];extremes=[];checks=[]
    for m in MK:
        print(m,'inizio',flush=True)
        a,ix,X=dati25(m);d,names,cl,op=dati(m)
        z,count=extra(m,a,X);err=train(m,a,ix,X,z)
        del z,X
        mo=a['mo'][ix];j=a['j'][ix];i=a['i'][ix];n=len(names)
        with np.load(DEST/f'{m}_B.npz') as data:
            ind,pool,rob,raw,field=[data[k] for k in ['singolo','comune','robusto','massimo','colonna']]
        checks.append([m,count,err,np.nanmax(raw),np.sum(raw>5)])
        for horizon in ('21','M'):
            y=a['r'+horizon][ix]
            for mode in ('singolo','comune','comune_appaiato'):
                base=pred(m,21,'singolo' if mode=='singolo' else 'comune')
                b=(ind if mode=='singolo' else pool).astype(float)
                ok=np.isfinite(y+b[:,0])
                if mode=='comune_appaiato':ok&=np.isfinite(ind[:,0])
                avg=moments(j,mo,ok,n)
                loss={f:avg((abs(y[ok])-b[ok,k])**2) for k,f in enumerate(['W','WD','WK','WG'])}
                for f in ['H','B','L','D','K']:
                    loss[f]=avg((abs(y[ok])-base[ok,MOD.index(f),2])**2)
                for aug,ref in [('WD','W'),('WK','W'),('WG','W')]+([('D','L'),('K','L')] if mode=='singolo' else []):
                    delta=loss[ref]-loss[aug]
                    inside=(mode!='comune_appaiato' and horizon=='21')
                    if inside:allx.append(delta)
                    contrast.append([m,mode,horizon,aug,ref,ok.sum(),loss['H'].mean(),loss['B'].mean(),loss[ref].mean(),
                        loss[aug].mean(),delta.mean(),100*delta.mean()/loss[ref].mean(),delta[:24].mean(),delta[24:].mean(),
                        (delta.sum()-delta.max())/(T-1),inside])
                if mode=='singolo':
                    target=targets(y[ok])
                    for r,metric in enumerate(MET[:3]):
                        l=avg((target[:,r]-rob[ok,0,r])**2).mean()
                        for k,mod in enumerate(['V','G'],1):
                            old=avg((target[:,r]-base[ok,MOD.index(mod),r])**2).mean()
                            new=avg((target[:,r]-rob[ok,k,r])**2).mean()
                            stress.append([m,horizon,metric,mod,l,old,new,100*(1-old/l),100*(1-new/l)])
                del base
        for h in [1,21]:
            y=a['r'+str(h)][ix];f=pred(m,h,'singolo')
            ok=np.isfinite(y+f[:,0,0]);ids=np.flatnonzero(ok)
            bands=j[ok]*T+mo[ok];num=np.bincount(bands,minlength=n*T)
            weights=1/(num[bands]*(num.reshape(n,T)>0).sum(0)[mo[ok]]*T)
            assert np.isclose(weights.sum(),1.)
            for met in (1,2):
                v=targets(y[ok])[:,met]
                ctrl=f[ok,MOD.index('L'),met].astype(float)
                for mod in ['V','G']:
                    exp=f[ok,MOD.index(mod),met].astype(float)
                    cost=(v-ctrl)**2*weights;extra_loss=(v-exp)**2*weights-cost
                    worst=np.argsort(-extra_loss)[:5]
                    for rk,k in enumerate(worst):
                        pos=ids[k]
                        extremes.append([m,h,MET[met],mod,rk+1,names[j[pos]],str(d[i[pos]].date()),v[k],ctrl[k],exp[k],
                         cost.sum(),extra_loss.sum(),extra_loss[k],100*extra_loss[k]/cost.sum(),bool(a['clean'][ix[pos]]),
                         raw[pos] if h==21 else np.nan,field[pos] if h==21 else -1])
            del f
        del a
        print(m,'fine',checks[-1])
    table=pd.DataFrame(contrast,columns='market modo h variante controllo n H B base esteso delta gain_pct prima dopo senza famiglia'.split())
    keep=table.famiglia
    assert sum(keep)==24
    obs,se,c=conf(np.stack(allx),6)
    np.testing.assert_allclose(table.loc[keep,'delta'],obs,atol=1.e-14)
    table.loc[keep,'lo']=obs-c*se;table.loc[keep,'hi']=obs+c*se;table.loc[keep,'cut']=c
    salva(table,'B_modulo.csv')
    salva(pd.DataFrame(checks,columns='market prefissi errore_relativo massimo oltre5'.split()),'B_verifiche.csv')
    salva(pd.DataFrame(stress,columns='market h metrica modello base integrale limitato gain_pct lim_pct'.split()),'B_sensibilita.csv')
    salva(pd.DataFrame(extremes,columns='market h metrica modello posizione ticker data esito L stima mse_L costo_totale costo_caso impatto_pct pulito residuo_max indice'.split()),'B_estremi.csv')
if __name__=='__main__':main()
