import sys
sys.path.insert(0,'p9')
from model import *
class Common(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(n,12),nn.Tanh(),nn.Linear(12,2))
    def forward(self,x,*args):return self.net(x)
def make(N,mode):
    if mode in 'MC':return Common(13 if mode=='M' else 27)
    net=Graph(N,'G' if mode in 'RP' else 'D')
    if mode!='D':net.enc=nn.Linear(89,16)
    net.tail[-1]=nn.Linear(12,2)
    return net
def train(m,mode,seed):
    start=time.time();T.manual_seed(seed);rng=np.random.default_rng(seed)
    q=load('priv9/'+m+'.npz');Y=q['y'].astype('int64');act=q['activ'];cut=q['cut'];ptr=q['ptr'];ids=q['ids'];N=Y.shape[1]
    raw=np.load('priv9/'+m+'_X.npy',mmap_mode='r')
    assert mode in 'MCRPDL'
    ctx=np.load('priv11/'+m+'_ctx.npy',mmap_mode='r')
    Y=np.load('priv11/'+m+'.npz')['y'][:,:,{'M':0,'C':1}.get(mode,2)].astype('int64')
    nn9=make(N,mode)
    opt=T.optim.AdamW(nn9.parameters(),lr=.003,weight_decay=.01)
    def batch(days):
        valid=act[days];idx=np.flatnonzero(valid.any(0))
        key=(days[:,None],idx[None,:])
        if mode in 'MC':xx=ctx[key][:,:,:13 if mode=='M' else 27].astype('f')
        elif mode=='D':xx=raw[key].astype('f')
        else:xx=np.concatenate([raw[key],ctx[key]],axis=2).astype('f')
        x=T.from_numpy(xx);mask=T.from_numpy(valid[:,idx,None].astype('f'))
        y=Y[days[:,None],idx[None,:]]
        if mode=='P':
            for row,day in zip(y,days):
                use=row>=0
                row[use]=np.random.default_rng(9541+day).permutation(row[use])
        tar=T.from_numpy(y)
        return (x,T.from_numpy(idx).expand(len(days),-1),mask,lagged(x) if mode in 'RP' else None),tar
    def infer(j):
        d=cut[j];a=ids[ptr[j]:ptr[j+1]]
        with T.no_grad():
            x,tar=batch(np.array([d]));order=np.searchsorted(x[1][0].numpy(),a)
            assert np.array_equal(x[1][0].numpy()[order],a)
            return T.softmax(nn9(*x)[0,order],1).numpy()
    trace=[];count=0;pred0=[];pred=[];steps=0
    size={'TR':10,'USA':144,'EU':88}[m] if mode not in 'MC' else 48
    def epoch(end,j,ep):
        nonlocal steps
        days=np.flatnonzero((Y[:end]>=0).any(1));assert days.max()+19<cut[j]
        chunks=np.array_split(days,int(np.ceil(len(days)/size)))
        loss=0;cnt=0
        for z in rng.permutation(len(chunks)):
            dates=chunks[z];x,y=batch(dates)
            opt.zero_grad(set_to_none=True)
            out=nn9(*x)
            ls=F.cross_entropy(out.reshape(-1,2),y.flatten(),ignore_index=-1,reduction='none').reshape(y.shape)
            l=(ls.sum(1)/(y>=0).sum(1)).mean()
            l.backward();T.nn.utils.clip_grad_norm_(nn9.parameters(),1.);opt.step()
            steps+=1;loss+=float(l.detach())*len(dates);cnt+=len(dates)
        assert cnt==len(days) and np.isfinite(loss)
        trace.append((j,ep,steps,cnt,days.max(),loss/cnt,opt.param_groups[0]['lr']))
    for j in range(10,55):pred0.append(infer(j))
    for j in range(10,55):
        end=cut[j]-19
        for ep in range(8 if j==10 else 1):
            count+=1
            for group in opt.param_groups:group['lr']=.003 if count<=8 else (.0015 if count<=24 else .00075)
            epoch(end,j,count)
        pred.append(infer(j))
        if j in [10,21,35,45,54]:print(m,mode,seed,j,round(time.time()-start,1),flush=True)
    file='priv11/'+m+'_'+mode+str(seed)
    np.savez_compressed(file+'.npz',p=np.vstack(pred),zero=np.vstack(pred0),trace=np.array(trace))
    T.save(nn9.state_dict(),file+'.pt')
if __name__=='__main__':train(sys.argv[1],sys.argv[2],int(sys.argv[3]))
