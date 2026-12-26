import numpy as np
def corr(r):
    # r[D,63,2], sempre e solo i rendimenti delle sedute -63...-1.
    keep=np.isfinite(r).all(2);u,v=np.where(keep[...,None],r,0.).transpose(2,0,1)
    count=keep.sum(1);x=u.sum(1);y=v.sum(1)
    with np.errstate(divide='ignore',invalid='ignore'):
        rho=(count*(u*v).sum(1)-x*y)/np.sqrt((count*(u*u).sum(1)-x*x)*(count*(v*v).sum(1)-y*y))
    return np.where(count<45,np.nan,rho)
def weights(ix,pairs,pre,confirm,rho):
    k=offset+ix
    r=mom[k[:,None,None]-np.arange(64,1,-1)[None,:,None],pre[:,None,:]]
    good=np.isfinite(r).all(2)
    u=np.where(good[...,None],r,0.).sum(1)
    dif=u[:,0]-u[:,1]
    fav=np.where((good.sum(1)>=50)&(abs(dif)>=1.e-12),np.sign(dif),0)
    v=l[k[:,None]-1,pairs][:,None,:]-l[k[:,None,None]-np.array([22,64,127])[None,:,None],pairs[:,None,:]]
    change=v[:,:,0]-v[:,:,1]
    confirmed=np.isfinite(change).all(1)&((change[:,[0,2]]*fav[:,None])>0).all(1)
    w=np.where(confirmed,.5+.25*fav,np.where(fav==0,.5,np.where(fav>0,2/3,1/3)))
    reserve=(rho>=.80)&(~confirm)
    return np.column_stack((w,reserve))
