"""Exploratory diagnostics only. Use frozen scores and no fitted test thresholds."""
from select10 import *
subprocess.run(['sha256sum','-c','--quiet','p10/locked.sha256'],check=True)
rows=[];out=[]
for m in areas:
    a=load('priv10/'+m+'_locked.npz');q=load('priv9/'+m+'.npz');Y=q['y']
    u=(Y==2).sum(1);v=u+(Y==0).sum(1)
    sub=[]
    for j,d in enumerate(q['cut'][21:]):
        ix=a['month']==j
        y=Y[d,a['ids'][ix]];ev=(y==0)|(y==2)
        if not ev.any():continue
        dates=np.flatnonzero(v[:d-19]>0);freq=(1+(u[dates]/v[dates]).sum())/(2+len(dates))
        r=dict(area=m,date=q['dates'][j+21],hist=freq,rate=(y[ev]==2).mean(),BrierHist=((freq-(y[ev]==2))**2).mean())
        for i,k in enumerate(a['names'][:6]):
            p=a['p'][ix,i];s=p[:,2]/(p[:,0]+p[:,2])
            # Replace every sign forecast by the average across all eligible ETFs BEFORE looking at labels.
            r['flat'+k]=((s.mean()-(y[ev]==2))**2).mean()
            r['raw'+k]=((s[ev]-(y[ev]==2))**2).mean()
        sub.append(r);rows.append(r)
    df=pd.DataFrame(sub)
    x=pd.read_csv('p10/months_'+m+'.csv').pivot(index='date',columns='model',values='signAUC')
    assert len(df)==34
    for name,diff in [('AUCvsInit',x.P10-x.Init),('AUCvsShuffle',x.P10-x.Shuffle),('BrierHist',df.BrierHist-df.rawP10),('BrierFlat',df.flatP10-df.rawP10)]:
        for L in (3,6):
            rng=np.random.default_rng(814+L)
            ix=((rng.integers(0,34,size=(10000,(34+L-1)//L))[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
            sample=diff.to_numpy()[ix];den=np.isfinite(sample).sum(1);val=np.nansum(sample,1)[den>0]/den[den>0]
            lo,hi=np.quantile(val,[.025/4,1-.025/4])
            out.append(dict(area=m,metric=name,L=L,adv=diff.mean(),lo=lo,hi=hi,wins=(diff>0).sum(),n=diff.count(),brierFlat=df.flatP10.mean(),brierHist=df.BrierHist.mean()))
write(rows,'reference_months');write(out,'exploratory')
