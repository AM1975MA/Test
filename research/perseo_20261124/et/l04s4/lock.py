"""Solo forecast S3, maschere S2 e date. Nessun rendimento di test."""
from pathlib import Path
import numpy as np,pandas as pd,subprocess
from scipy.stats import rankdata
subprocess.run('sha256sum --quiet -c s4/input.sha256'.split(),check=True)
out=Path('priv4');out.mkdir(exist_ok=True)
labels=['S','R','B','H10','H20','H30','C','S20','R20','B20']
def sign(a):return np.where(a>=0,1,-1)
def numerator(a):
    assert np.isfinite(a).all()
    return ((2*rankdata(abs(a),method='average')-1)*np.sign(a)).astype(np.int64)
def wf(x,u,names,limit):
    keys=x[:,1].astype(int);t=x[:,-1].astype(int)
    prev=np.full(names,-1);log=[];scores=[];calls=[];prior=[]
    for j in range(limit):
        ix=np.flatnonzero(t==j);n=len(ix);k=keys[ix]
        assert len(np.unique(k))==n and k.min()>=0 and k.max()<names
        a=numerator(u[ix]);b=numerator(x[ix,4]/(x[ix,3]*np.sqrt(20)))
        S=a/(2*n);R=b/(2*n);B=(a+b)/(4*n)
        s=sign(S);r=sign(R);base=sign(B)
        new=np.column_stack([s,r,base,base,base,base,base,s,r,np.where(abs(B)<=.2,0,base)]).astype('int8')
        before=prev[k];has=before>=0
        if j:
            past=last[has]
            assert (past>=0).all()
            old=lastcalls[past]
            cond=np.column_stack([abs(B)<=.1,abs(B)<=.2,abs(B)<=.3,s!=r,abs(S)<=.2,abs(R)<=.2])
            new[has,3:9]=np.where(cond[has],old[:,3:9],new[has,3:9])
        calls.append(new);scores.append(np.c_[S,R,B]);prior.append(before)
        prev.fill(-1);prev[k]=ix
        lastcalls=new;local=np.full(names,-1);local[k]=np.arange(n)
        if j+1<limit:last=local[keys[t==j+1]]
        log.append([n,has.sum(),(~has).sum(),(abs(B)<=.2).sum(),(has&(abs(B)<=.2)).sum(),(new[:,4]!=base).sum()])
    return np.vstack(scores),np.vstack(calls),np.concatenate(prior),np.array(log)
def run(m):
    ref=np.load('priv2/'+m+'.npz');x=ref['X'];t=x[:,-1].astype(int)
    p=np.load('priv3/pred'+m+'.npz');pq=p['pq']
    dates=ref['dates'];names=len(ref['names'])
    log=pd.read_csv('s3/log'+m+'.csv',float_precision='round_trip')
    assert np.array_equal(log.date,dates) and (log.last_exit<log.cutoff).all()
    assert np.array_equal(t,np.repeat(np.arange(34),log.n)) and (x[:,3]>0).all()
    np.testing.assert_array_equal(x[:,4],p['mgr'][:,2])
    np.testing.assert_array_equal(pq[:,0,0,1],log.q0.values[t])
    u=pq[:,0,2,1]-pq[:,0,0,1]
    score,calls,prev,detail=wf(x,u,names,34)
    assert np.array_equal(calls[:,0],sign(u)) and np.array_equal(calls[:,1],sign(x[:,4]))
    assert (abs(calls[:,:9])==1).all()
    valid=prev>=0
    assert (prev[valid]<np.flatnonzero(valid)).all()
    assert np.array_equal(x[prev[valid],1],x[valid,1]) and (t[prev[valid]]+1==t[valid]).all()
    for stop in range(1,35):
        h=(t<stop).sum()
        for actual,chk in zip((score[:h],calls[:h],prev[:h],detail[:stop]),wf(x[:h],u[:h],names,stop)):
            np.testing.assert_array_equal(actual,chk)
    np.savez_compressed(out/(m+'.npz'),calls=calls,labels=labels,score=score,prev=prev,day=log.cutoff.values[t],keys=x[:,[1,-1]].astype(int))
    z=log[['m','j','date','cutoff','last_exit']].copy()
    z['prefix_ok']=True
    z[['n','consecutive','init','uncertain','carry','different_B']]=detail
    return z
frames=[run(m) for m in ['TR','USA','EU']]
z=pd.concat(frames);assert len(z)==102 and z.n.sum()==55088
z.to_csv('s4/chronology.csv',index=False)
print(z.groupby('m').sum(numeric_only=True)[['n','consecutive','init','uncertain','carry','different_B']])
