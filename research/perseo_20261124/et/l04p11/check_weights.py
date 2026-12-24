from train11 import *
from build11 import write
@T.no_grad()
def verify(m):
    q=load('priv9/'+m+'.npz');N=q['y'].shape[1]
    d=q['cut'][-1];i=q['ids'][q['ptr'][54]:];idx=T.tensor(i.astype('int64'))[None];n=len(i)
    mask=T.ones(1,n,1)
    raw=T.tensor(np.load('priv9/'+m+'_X.npy',mmap_mode='r')[d,i],dtype=T.float32)[None]
    ctx=T.tensor(np.load('priv11/'+m+'_ctx.npy',mmap_mode='r')[d,i],dtype=T.float32)[None]
    for k in 'MCRDLP':
        if k in 'MC':x=ctx[:,:,:13 if k=='M' else 27]
        elif k=='D':x=raw
        else:x=T.cat([raw,ctx],2)
        lag=lagged(x) if k in 'RP' else None
        for seed in [147,347]:
            net=make(N,k);file='priv11/'+m+'_'+k+str(seed)
            net.load_state_dict(T.load(file+'.pt',weights_only=True));net.eval()
            p=T.softmax(net(x,idx,mask,lag),2)
            pred=np.load(file+'.npz')['p'][-n:]
            diff=np.max(abs(pred-p[0].numpy()));assert diff<2e-5
            z=dict(area=m,model=k,seed=seed,n=n,pred_error=diff)
            if k in 'RP':
                h=T.tanh(net.enc(T.cat((x,net.id[idx]),2)))
                e=net.edge(h);v=T.cat([T.tanh(e[:,:,16:]),mask],2)
                qy,key=T.softmax(e[:,:,:8]*2,2),T.softmax(e[:,:,8:16]*2,2)
                mat=(qy[0]@key[0].T).fill_diagonal_(0)
                w=mat/mat.sum(1,keepdim=True);assert (w>0).sum()==n*(n-1)
                direct=[message(qy,key,v,mask,True)]+[message(lag[0],a,v,mask,True) for a in lag]
                pp=T.softmax(net.tail(T.cat([h]+direct,2)),2)
                err=float((pp-p).abs().max());assert err<2e-5
                z.update(dense_error=err,nonzero=int((w>0).sum()),median_top10=float(w.topk(10).values.sum(1).median()))
            rows.append(z)
if __name__=='__main__':
    rows=[]
    for m in areas:verify(m)
    write(rows,'checks');print('Verified',len(rows),'models')
