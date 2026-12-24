from daily import *
import torch as T,time
from torch import nn
import torch.nn.functional as F
T.set_num_threads(1)
T.set_num_interop_threads(1)
def message(q,k,v,mask,dense=False):
    # Positive kernel, full day, exclude self exactly. Include sum in last channel.
    km=k*mask
    if dense:
        a=q@km.transpose(1,2)
        a=a.masked_fill(T.eye(q.size(1),dtype=T.bool)[None],0)
        z=a@v
    else:
        z=q@(km.transpose(1,2)@v)-(q*km).sum(-1,True)*v
    return z[:,:,:-1]/z[:,:,-1:].clamp_min(1e-5)
def audit():
    T.manual_seed(15)
    for lag in (False,True):
        q,k,v=[T.randn(3,19,d,dtype=T.double,requires_grad=True) for d in (8,8,4)]
        u=T.ones(3,19,1,dtype=T.double)
        if lag:q,k=[T.cat([u,F.normalize(x,dim=2)],2) for x in (q,k)]
        else:q,k=[F.softplus(x) for x in (q,k)]
        mask=(T.rand(3,19,1)>.25).double();v=T.cat([v,u],2)
        a,b=[message(q,k,v,mask,h) for h in [False,True]]
        diff=[(a-b).abs().max().item()]
        ga,gb=[T.autograd.grad(z.square().sum(),[q,k,v]) for z in [a,b]]
        diff.extend((x-y).abs().max().item() for x,y in zip(ga,gb))
        assert max(diff)<1e-9;print(lag,diff)
class Graph(nn.Module):
    def __init__(self,n,mode):
        super().__init__();self.mode=mode
        self.id=nn.Parameter(T.zeros(n,4));self.enc=nn.Linear(62,16)
        self.edge=nn.Linear(16,20)
        self.tail=nn.Sequential(nn.Linear(32,12),nn.Tanh(),nn.Linear(12,3))
    def forward(self,x,idx,mask,lag=None):
        h=T.tanh(self.enc(T.cat((x,self.id[idx]),2)))
        if self.mode=='D':return self.tail(T.cat([h,T.zeros_like(h)],2))
        e=self.edge(h);ones=T.ones_like(mask)
        v=T.cat([T.tanh(e[:,:,16:]),ones],2)
        if self.mode=='U':
            z=(v*mask).sum(1,True)-v*mask
            avg=z[:,:,:-1]/z[:,:,-1:].clamp_min(1)
            return self.tail(T.cat([h]+[avg]*4,2))
        # Asymmetric learned attention. Key and query distributions over eight channels.
        q,k=T.softmax(e[:,:,:8]*2,2),T.softmax(e[:,:,8:16]*2,2)
        att=message(q,k,v,mask)
        msg=[att]+[message(lag[0],z,v,mask) for z in lag]
        return self.tail(T.cat([h]+msg,2))
def lagged(x):
    channels=[]
    for h in [0,1,5]:
        y=x[:,:,h:20+h];valid=x[:,:,25+h:45+h]
        a=y-valid*(y.sum(2,True)/valid.sum(2,True).clamp_min(1))
        channels.append(T.cat([T.ones_like(a[:,:,:1]),F.normalize(a,dim=2,eps=1.e-6)],2))
    return channels
if __name__=='__main__':audit()
