"""Secondary diagnostics on frozen predictions. No forecast sees future residual size."""
from score11 import *
rows=[]
for m in areas:
    q=load('priv9/'+m+'.npz');src=load('priv11/'+m+'.npz');z=load('priv11/'+m+'_locked.npz')
    t=z['month'];ids=z['ids'];p=z['comp'][:,2:]
    key=q['cut'][21:][t],ids;sign=src['y'][key][:,2];ret=src['returns'][key][:,2]
    true=q['y'][key];local=src['local'][key]
    for threshold in (0,.01,.03):
        for scope,mask in [('cat',true>=0),('local',local),('absolute_extreme',(true==0)|(true==2))]:
            ok=mask&(sign>=0)&(abs(ret)>=threshold)
            mat=daily(t,sign,p,ok)
            for i,k in enumerate(components[2:]):
                rows.append(dict(area=m,scope=scope,threshold=threshold,n=ok.sum(),model=k,**met(mat[:,i].sum(0))))
write(rows,'sensitivity')
