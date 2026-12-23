"""L04P1. L'archivio di esiti priv3 viene aperto solo dallo scoring."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
from scipy.stats import rankdata
from scipy.spatial.distance import cdist
from pathlib import Path
out=Path('privP')
labels='S R P I M G F SI SM SG SF SX'.split()
def features(close):
    assert close.shape[0]==181
    r=np.diff(np.log(close),axis=0)
    a=r[:120]
    valid=np.isfinite(a).sum(0)>=100
    mu=np.nanmean(a,axis=0);sd=np.nanstd(a,axis=0)
    valid&=sd>1e-8
    Z=np.zeros_like(r)
    Z[:,valid]=np.nan_to_num((r[:,valid]-mu[valid])/sd[valid]).clip(-6,6)
    train=Z[:120]-Z[:120].mean(0);today=Z[120:]
    gram=train@train.T
    vals,U=np.linalg.eigh(gram)
    vals=vals[::-1];assert vals[5]>1e-8
    V=(train.T@U[:,::-1][:,:6])/np.sqrt(vals[:6])
    np.testing.assert_allclose(V.T@V,np.eye(6),atol=1e-9)
    def project(W):
        h=today@W@W.T-today*(W**2).sum(1)
        h[:,~valid]=0.
        return h
    market=project(V[:,:1]);group=project(V[:,1:])
    full=project(V)
    np.testing.assert_allclose(market+group,full,atol=1e-10)
    p=np.stack([today,market,group,full],2)
    feat=np.stack([p[-k:].sum(0)/np.sqrt(k) for k in [5,10,20,40,60]],2)
    X=2*(rankdata(feat,axis=0,method='average')-.5)/len(feat)-1
    assert np.isfinite(X).all()
    return X,[len(valid),int(valid.sum()),vals[0]/vals.sum(),vals[1:6].sum()/vals.sum(),
              (vals[5]-vals[6])/vals[5],np.isfinite(r[120:]).mean()]
def outcome(o,c,v,i,ids):
    assert i+19<len(c)==len(o)==len(v)
    y=c[i+19,ids]/o[i,ids]-1
    y[~(v[i:i+20,ids]>0).all(0)]=np.nan
    return y
def predict(H,X,w):
    # La media e' presa sui mesi, le due classi vengono sottratte.
    out=np.empty((len(X),4))
    for k in range(4):
        for j in range(0,len(X),128):
            a=cdist(X[j:j+128,k],H[:,k],metric='sqeuclidean')
            a*=-1/1.6
            np.exp(a,out=a)
            out[j:j+128,k]=a@w
    return out
def signed(q):return np.sign(q)*(rankdata(abs(q),axis=0)-.5)/len(q)
def run(m):
    z=dict(np.load(out/(m+'_data.npz')))
    cut,ptr,ids,o,c,v=[z[k] for k in ['cut','ptr','ids','o','c','v']]
    r=np.load('priv2/'+m+'.npz');b=np.load('priv4/'+m+'.npz')
    sc=np.load('sc/privsc/'+m+'.npz');P=sc['scores'][:,list(sc['labels']).index('P')]
    keys=b['keys'];S,R=b['score'][:,:2].T
    np.testing.assert_array_equal(keys,r['X'][:,[1,-1]])
    np.testing.assert_array_equal(keys,sc['keys'])
    l=pd.read_csv('s3/log'+m+'.csv');s3=pd.read_csv('s3/time'+m+'.csv')
    np.testing.assert_array_equal(l.cutoff,cut[21:])
    np.testing.assert_array_equal(s3['first'],cut)
    assert (l.last_exit<l.cutoff).all() and (s3.last_feature<cut).all()
    assert len(cut)==55 and (np.diff(cut)>0).all() and cut.min()>=181
    rng=np.random.default_rng(23061);X=[];past=[];j=0;rows=[]
    def names(u):return ids[ptr[u]:ptr[u+1]]
    for t,d in enumerate(cut):
        q=names(t);assert len(np.unique(q))==len(q)
        # Interfaccia a prefisso, nessuna lettura della seduta d.
        F,info=features(c[:d][-181:,q]);X.append(F)
        spec.append([m,t+3,s3.date[t],d,d-180,d-61,d-60,d-1,*info])
        if t<21:continue
        pos=np.flatnonzero(keys[:,1]==t-21)
        np.testing.assert_array_equal(q,keys[pos,0]);assert (b['day'][pos]==d).all()
        while j<t and cut[j]+19<d:
            y=outcome(o[:d],c[:d],v[:d],cut[j],names(j))
            use=np.isfinite(y)&(np.abs(y)>=.03)
            y=y[use]>0;rise=y.sum();fall=len(y)-rise
            if min(rise,fall)>0:
                past.append((X[j][use],np.where(y,1/rise,-1/fall),cut[j]+19,j))
            j+=1
        hist=np.concatenate([a[0] for a in past]);w=np.concatenate([a[1] for a in past])/len(past)
        assert abs(w.sum())<1e-10 and abs(abs(w).sum()-2)<1e-10 and past[-1][2]<d
        pred=predict(hist,F,w)
        rank=signed(pred)
        mix=(2*S[pos,None]+rank)/3
        placebo=(2*S[pos]+rng.permutation(rank[:,2]))/3
        score=np.column_stack([S[pos],R[pos],P[pos],pred,mix,placebo])
        rows.append(score)
        logs.append([m,s3.date[t],d,d-1,past[-1][2],j,len(past),len(w),len(q),d-past[-1][2]])
        for _,ww,ex,k in past:weights.append([m,t+3,k+3,ex,int((ww>0).sum()),int((ww<0).sum()),1/len(past)])
    score=np.vstack(rows);assert np.isfinite(score).all()
    calls=np.where(score>=0,1,-1).astype('int8')
    np.testing.assert_array_equal(calls[:,:2],b['calls'][:,:2])
    np.savez_compressed(out/(m+'.npz'),calls=calls,labels=labels,score=score,features=np.concatenate(X))
    print(m,len(calls),logs[-1],flush=True)
if __name__=='__main__':
    subprocess.run('sha256sum --quiet -c p1/prepared.sha256'.split(),check=True)
    spec=[];logs=[];weights=[]
    for m in ['TR','USA','EU']:run(m)
    for name,rows,cols in [('spectrum',spec,'m j date cut fit_first fit_last signal_first signal_last n active pc1 pc2_6 gap6 complete'),
                            ('trace',logs,'m date cut last_feature last_exit mature used extremes n lag'),
                            ('weights',weights,'m target_j train_j exit rise fall weight')]:
        pd.DataFrame(rows,columns=cols.split()).to_csv('p1/'+name+'.csv',index=False,float_format='%.12g')
