from inputs import *
import torch as T
from torch import nn
from torch.nn import functional as F
T.set_num_threads(1);T.use_deterministic_algorithms(True)
archs=['C4','C8','C44','C4D4','D8','Solo','Media']
rates=[.003,.01]
class Model(nn.Module):
    def __init__(self,a):
        super().__init__();self.a=a
        if a=='D8':self.head=nn.Sequential(nn.Linear(36,8),nn.ReLU(),nn.Linear(8,1))
        else:
            width=8 if a=='C8' else 4
            self.first=nn.Linear(16,width)
            if a=='C44':self.second=nn.Linear(8,4)
            self.head=nn.Sequential(nn.Linear(12,4),nn.ReLU(),nn.Linear(4,1)) if a=='C4D4' else nn.Linear(2*width+4,1)
    def forward(self,x):
        if self.a=='D8':return self.head(x).flatten()
        z=x[:,:32].reshape(-1,4,8)
        conv=lambda w,h:F.relu(w(T.cat((F.pad(h[:,:-1],(0,0,1,0)),h),-1)))
        z=conv(self.first,z)
        if self.a=='C44':z=conv(self.second,z)
        return self.head(T.cat((z.mean(1),z[:,-1],x[:,32:]),1)).flatten()
def gradients():
    from torch.func import functional_call
    T.manual_seed(733)
    for a in archs[:5]:
        model=Model(a).double();x=T.randn(7,36,dtype=T.double);y=T.arange(7,dtype=T.double)%2
        names,values=zip(*model.named_parameters())
        def fn(*params):
            h=functional_call(model,dict(zip(names,params)),(x,))
            return F.binary_cross_entropy_with_logits(h,y)+.0005*sum(u.square().sum() for u in params if u.ndim==2)
        print(a,sum(p.numel() for p in values),T.autograd.gradcheck(fn,values),flush=True)
def run(m,part,num):
    n=len(np.load('priv7/'+m+'X.npz')['month'])
    pred=np.full((n,14,24),np.nan,np.float32);traces=[];scales=[]
    for j,date,tr,te,X,Z,Y,W,base,t,last in stages(m):
        if j%num!=part:continue
        print(m,j,len(tr),len(te),flush=True)
        if not len(te):continue
        y,w=[T.tensor(z,dtype=T.float32) for z in [Y,W]]
        for k,a in enumerate(archs):
            B=X.copy();D=Z.copy()
            if a=='Solo':
                for z in [B,D]:
                    z[:,:32].reshape(-1,4,8)[:,:,[1,2,3,4,6]]=0;z[:,34]=0
            if a=='Media':
                # Replace raw steps with their mean, standardize using training means and scales of the collapsed steps
                raw=np.load('priv7/'+m+'X.npz')['X'][:,:32].reshape(-1,4,8).mean(1)
                mu=W@raw[tr];sd=np.sqrt(W@(raw[tr]-mu)**2);sd[sd<1.e-7]=1
                for z,ii in [(B,tr),(D,te)]:z[:,:32]=np.tile(np.clip((raw[ii]-mu)/sd,-6,6),4)
            x=T.tensor(np.vstack([B,D]),dtype=T.float32)
            for l,lr in enumerate(rates):
                ci=2*k+l;pr=np.zeros((len(x),24),np.float32)
                for seed in [107,207]:
                    T.manual_seed(seed);net=Model(a)
                    optim=T.optim.Adam([dict(params=[p for p in net.parameters() if p.ndim>1],weight_decay=.001),dict(params=[p for p in net.parameters() if p.ndim==1])],lr=lr,foreach=False)
                    for e in range(24):
                        optim.zero_grad();logits=net(x[:len(y)])
                        loss=w@F.binary_cross_entropy_with_logits(logits,y,reduction='none')
                        loss.backward();optim.step()
                        with T.no_grad():pr[:,e]+=T.sigmoid(net(x)).numpy()*.5
                assert np.isfinite(pr).all()
                if len(np.unique(Y))<2:pr[:]=base
                pred[te,ci]=pr[len(y):]
                traces.append([j,ci,sum(u.numel() for u in net.parameters()),*(W@(pr[:len(y)]-Y[:,None])**2)])
    np.savez('priv7/'+m+'net'+str(part)+'.npz',pred=pred,traces=traces)
if __name__=='__main__':
    if len(sys.argv)==1:gradients()
    else:run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
