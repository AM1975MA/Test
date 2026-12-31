"""Calcolo simultaneo delle variabili collettive di F23, una famiglia esclusa per candidato."""
import numpy as np
from stima import distanze,pesi
def collettivo(e,fam,h,a,B,mem,extra):
    bm=int(e['bm'])
    if h<66:return np.zeros((len(B),12))
    op=e['op'][h-66:h]
    valid=e['ok'][h-66:h] & (op>0) & np.isfinite(op)
    good=valid.all(0)
    out=np.zeros((len(B),12))
    if not good[a] or not good[bm]:return out
    i=np.flatnonzero(mem & good & (e['med'][h]>0) & (fam!=fam[a]) & (fam!=fam[bm]))
    ix=i[np.unique(fam[i],return_index=True)[1]]
    J=len(ix)
    if J<=24:return np.stack([extra((h,h+1,a,j))[:-1] for j in B])
    col=np.full(max(fam)+1,J,int);col[fam[ix]]=np.arange(J)
    omit=col[fam[B]]
    lr=np.diff(np.log(np.where(valid,op,1.)),axis=0)
    r=lr[:,ix];idx=lr[:,bm]
    def amp(v,ref):
        order=np.argsort(v,kind='stable')
        ranks=np.empty(J+1,int);ranks[order]=np.arange(J);ranks[-1]=J
        x=v[order];nn=J-(omit<J).astype(int)
        def perc(q):
            t=(nn-1)*q;l=t.astype(int);u=l+1
            L=x[l+(l>=ranks[omit])];U=x[u+(u>=ranks[omit])]
            return L+(U-L)*(t-l)
        br=v>ref
        return perc(.75)-perc(.25),(br.sum()-np.r_[br,False][omit])/nn
    a5=r[-5:].sum(0);s5=idx[-5:].sum()
    w,br=amp(a5,s5);prev,br0=amp(r[-10:-5].sum(0),idx[-10:-5].sum())
    mat=r[-21:]-r[-21:].mean(0)
    norm=np.linalg.norm(mat,axis=0);use=norm>1.e-9
    M=np.divide(mat,norm,out=np.zeros_like(mat),where=use)
    if use.sum()<=22:return np.stack([extra((h,h+1,a,j))[:-1] for j in B])
    ext=np.c_[M,np.zeros(21)]
    K=M@M.T-np.einsum("ij,kj->jik",ext,ext)
    lam=np.linalg.eigvalsh(K).clip(0)
    n=use.sum()-np.r_[use,False]
    prob=(.9*lam+.1)/n[:,None]
    entropy=-(prob*np.log(prob)).sum(1)-(n-21)*.1/n*np.log(.1/n)
    cen=r[:60]-r[:60].mean(0)
    norms=np.linalg.norm(cen,axis=0)
    def network(js):
        target=lr[:,js];Y=target[:60]-target[:60].mean(0)
        cor=Y.T@cen/(np.linalg.norm(Y,axis=0)[:,None]*norms+1.e-15)
        if len(js)==1:
            top=np.argsort(-cor[0],kind='stable')[:6]
            peers=top[np.arange(5)+(np.arange(5)>=np.where(omit[:,None]==top,np.arange(6),6).min(1)[:,None])]
        else:
            ii=np.flatnonzero(omit<J);cor[ii,omit[ii]]=-np.inf
            peers=np.argsort(-cor,kind='stable',axis=1)[:,:5]
        peer=r[:,peers].mean(axis=-1)-idx[:,None];own=target-idx[:,None]
        def coeff(y,x):
            t=x-x.mean(0)
            return np.clip((t*y).sum(0)/((t*t).sum(0)+1.e-6),-2,2)
        lag=coeff(own[1:60],peer[:59]);sync=coeff(own[:60],peer[:60])
        return np.c_[(a5[peers]>s5).mean(1),cor[np.arange(len(js))[:,None],peers].mean(1),
                      lag*peer[-1]/.01,(sync*peer[-5:].sum(0)-own[-5:].sum(0))/.04,lag]
    u=network(B)-network([a])
    out=np.c_[w/.04,(w-prev)/.03,2*br-1,2*(br-br0),prob[omit,-1],(np.exp(entropy)/n)[omit],
              u[:,:2],np.ones(len(B)),u[:,2:]].clip(-3,3)
    out[~good[B]]=0
    return out

def punteggi(feat,t,model,y):
    # Stessa stima di valuta(...,5,...), sola colonna del passaggio intero.
    counts=model['count'][t]
    ds=distanze(feat,model['x'][:counts.max()])
    values=np.zeros(len(feat));mass=0
    for l,mul in enumerate((1,1,2,1,1)):
        n=counts[l]
        if n<12:continue
        values+=mul*(pesi(ds[:,:n],model['km'][t,l])@y[:n,l,-1])
        mass+=mul
    alpha=model['pick'][t,5]/2
    return alpha*(values/mass)+(1.-alpha)*y[:counts[2],2,-1].mean()

def stati(e,h,k,a,B,prev,va,val,cash,gain,age,bp):
    """I dati patrimoniali e quelli di liquidità della decisione restano fissi."""
    op=e['op'];bm=int(e['bm'])
    m=len(B);x=np.empty((m,26));x[:,:5]=[1.,va/prev,0.,cash/prev,gain/.15]
    x[:,2]=val/prev
    c=e['med'][k]*e['pc'][k]
    x[:,5]=np.log10(1+max(0.,c[a])/prev)-2.
    x[:,6]=np.log10(1+np.maximum(0.,c[B])/prev)-2.
    ok=e['ok']
    for i,(r,scale) in enumerate([(1,.02),(5,.04),(21,.08),(63,.15)]):
        ret=np.zeros(len(c))
        if h>r:
            live=ok[h-1]&ok[h-r-1]
            ret[live]=op[h-1,live]/op[h-r-1,live]-1.
        u,v,w=ret[a],ret[B],ret[bm]
        x[:,7+4*i]=u/scale;x[:,8+4*i]=v/scale;x[:,9+4*i]=(u-v)/scale;x[:,10+4*i]=w/scale
        if r==5:spread=v-u
        if r==21:x[:,24]=(abs(w)<=.03)|(np.abs(spread)<=.02)
    x[:,23]=(2*bp/1e4+2/np.minimum(va,val))/.01
    x[:,25]=float(age>=63)
    return x.clip(-3,3)
