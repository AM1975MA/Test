import sys
sys.path.insert(0,'p9')
from daily import *
def write(x,n):pd.DataFrame(x).to_csv('p11/'+n+'.csv',index=False,float_format='%.12g')
def peers(r,ok,active):
    n=len(active);idx=np.flatnonzero(active&(ok.sum(0)>=60))
    out=np.full((n,8),n,np.int16)
    if len(idx)<4:return out
    u=ok[:,idx].astype(float);x=r[:,idx];k=u.T@u
    sx=x.T@u;v=(x*x).T@u-sx*sx/k.clip(1)
    rho=(x.T@x-sx*sx.T/k.clip(1))/np.sqrt(v.clip(1e-14)*v.T.clip(1e-14))
    np.fill_diagonal(rho,0)
    rho=np.where((rho>=.3)&(rho<.98)&(k>=60),rho,0)
    top=np.argsort(-rho,axis=1,kind='stable')[:,:8]
    out[idx,:top.shape[1]]=np.where(np.take_along_axis(rho,top,axis=1)>0,idx[top],n)
    assert not (out==np.arange(n)[:,None]).any()
    return out
def run(m):
    q=load('priv9/'+m+'.npz');src=load('privP/'+m+'_data.npz')
    act=q['activ'];Y=q['y'];D,N=Y.shape;cut=q['cut']
    x=np.load('priv9/'+m+'_X.npy',mmap_mode='r')
    c,v,o=src['c'],src['v'],src['o'];ok=(v>0)&(c>0)&np.isfinite(c);ok[1:]=ok[1:]&ok[:-1];ok[0]=False
    with np.errstate(divide='ignore',invalid='ignore'):
        ret=np.where(ok,np.log(c)-np.log(np.roll(c,1,axis=0)),0).clip(-.35,.35)
        fut=np.where(Y>=0,c[19:19+D]/o[:D]-1,np.nan)
    ctx=np.lib.format.open_memmap('priv11/'+m+'_ctx.npy','w+',dtype='float16',shape=(D,N,27))
    z=np.full((D,N,3),np.nan);local=np.zeros((D,N),bool)
    epochs=np.r_[np.arange(2,cut[0],21),cut];nets=[];cols=np.r_[0:5,50:58]
    for j,d in enumerate(epochs):
        e=epochs[j+1] if j+1<len(epochs) else D
        a=slice(max(0,d-120),d)
        links=peers(ret[a],ok[a],act[d]);nets.append(links)
        for t in range(d,e):
            i=np.flatnonzero(act[t]);nn=links[i];f=fut[t];valid=np.isfinite(f)
            if len(i)<2:continue
            u=np.zeros((N+1,13));u[i]=x[t][i][:,cols]
            mc=(u.sum(0)-u[i])/(len(i)-1)
            w=np.r_[act[t],False][nn];cnt=w.sum(1)
            cc=u[nn].sum(1)/cnt.clip(1)[:,None]
            ctx[t,i]=np.column_stack([mc,np.where((cnt>=3)[:,None],cc-mc,0),cnt/8])
            y0=np.nan_to_num(f)
            market=(y0.sum()-y0[i])/(valid.sum()-valid[i]).clip(1)
            count=np.r_[valid,False][nn].sum(1)
            group=np.where(count>=3,np.r_[y0,0][nn].sum(1)/count.clip(1),market)
            good=valid[i]&(valid.sum()>1);local[t,i]=(count>=3)&good
            z[t,i[good]]=np.column_stack([market,group-market,f[i]-group])[good]
    ctx.flush();assert np.isfinite(ctx).all()
    good=np.isfinite(z[:,:,0]);np.testing.assert_allclose(z.sum(2)[good],fut[good],atol=1e-12)
    target=np.where(np.isfinite(z)&(np.abs(z)>1e-12),z>0,-1).astype('i1')
    np.savez_compressed('priv11/'+m+'.npz',y=target,local=local,epochs=epochs,links=np.stack(nets),returns=z)
    print(m,D,N,len(nets),flush=True)
if __name__=='__main__':run(sys.argv[1])
