import sys
sys.path.insert(0,'p9')
from model import *
@T.no_grad()
def attention(m,k):
    q=load('priv9/'+m+'.npz');n=q['y'].shape[1]
    raw=np.load('priv9/'+m+'_X.npy',mmap_mode='r')
    idx=T.from_numpy(q['ids'][q['ptr'][54]:].astype('int64'))[None];d=q['cut'][54]
    x=T.tensor(raw[d,idx.numpy()],dtype=T.float32);mask=T.ones(x.shape[0],x.shape[1],1)
    lag=lagged(x);size=x.size(1)
    for seed in [147,347]:
        net=Graph(n,'G');net.tail[-1]=nn.Linear(12,2);file='priv10/'+m+'_'+k+str(seed)
        net.load_state_dict(T.load(file+'.pt',weights_only=True));net.eval()
        h=T.tanh(net.enc(T.cat((x,net.id[idx]),2)))
        e=net.edge(h);v=T.cat([T.tanh(e[:,:,16:]),mask],2)
        qy,key=T.softmax(e[:,:,:8]*2,2),T.softmax(e[:,:,8:16]*2,2)
        mat=(qy[0]@key[0].T).fill_diagonal_(0)
        w=mat/mat.sum(1,keepdim=True);assert (w>0).sum()==size*(size-1)
        neff=1/(w**2).sum(1)
        direct=[message(qy,key,v,mask,True)]+[message(lag[0],z,v,mask,True) for z in lag]
        z=net.tail(T.cat([h]+direct,2));p=T.softmax(z,2)
        yhat=T.softmax(net(x,idx,mask,lag),2)
        err=float((p-yhat).abs().max())
        assert err<2e-5
        pred=np.load(file+'.npz')['p'][-size:]
        np.testing.assert_allclose(pred,p[0].numpy(),atol=2e-5,rtol=0)
        avg=(v[:,:,:-1].sum(1,True)-v[:,:,:-1])/(size-1)
        alt=T.softmax(net.tail(T.cat([h,avg]+direct[1:],2)),2)
        noedge=T.softmax(net.tail(T.cat([h]+[avg]*4,2)),2)
        perm=T.randperm(size,generator=T.Generator().manual_seed(941))
        yp=T.softmax(net(x[:,perm],idx[:,perm],mask,[z[:,perm] for z in lag]),2)
        perm_err=float((yp-yhat[:,perm]).abs().max());assert perm_err<2e-5
        rows.append(dict(area=m,model=k,seed=seed,date=q['dates'][-1],nodes=size,nonzero=int((w>0).sum()),
            median_effective=float(neff.median()),median_top10=float(w.topk(10).values.sum(1).median()),
            uniform_attention_tv=float((p-alt).abs().sum(2).mean()/2),uniform_all_tv=float((p-noedge).abs().sum(2).mean()/2),
            max_error=err,perm_error=perm_err))
if __name__=='__main__':
    rows=[]
    for m in areas:
        for k in 'ABP':attention(m,k)
    pd.DataFrame(rows).to_csv('p10/attention.csv',index=False,float_format='%.10g')
    print('18 dense graphs and checkpoints verified')
