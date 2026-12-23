"""L04P2. Caratteristiche da network.py, stime su soli esempi risolti."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
from scipy.special import expit
from scipy.spatial.distance import cdist
from numpy.lib.stride_tricks import sliding_window_view
from pathlib import Path
out=Path('privP2')
labels='S G SG B I G8 C8 L1 L5 NET AVG ORD REV X MP DTW SH IG'.split()
def ridge(A,y,w,Q):
    X=np.column_stack([np.ones(len(A)),A])
    b=np.zeros(X.shape[1])
    pen=np.r_[0,np.full(A.shape[1],.05)]
    for _ in range(40):
        p=expit(X@b)
        g=X.T@(w*(p-y))+pen*b
        if np.max(abs(g))<1e-11:break
        b-=np.linalg.solve(X.T@((w*p*(1-p))[:,None]*X)+np.diag(pen),g)
    assert np.max(abs(g))<1e-9
    return expit(b[0]+Q@b[1:]),b
def sample(n,k):
    k=min(k,n)
    return ((np.arange(k)+.5)*n/k).astype(int)
def windows(x,t):
    return sliding_window_view(x,t,axis=1).transpose(0,1,3,2)
def scaled(a):
    s=a.std(axis=2,keepdims=True)
    return np.divide(a-a.mean(axis=2,keepdims=True),s,out=np.zeros_like(a),where=s>=1e-8)
def distance(x,h):
    # Profilo AB a 4 blocchi su 4 canali.
    a=scaled(windows(x,4)).reshape(-1,16);b=scaled(windows(h,4)).reshape(-1,16)
    mp=cdist(a,b,'sqeuclidean').reshape(len(x),5,len(h),5).min(3).mean(1)
    # DTW esatta con fascia 1.
    D={(-1,-1):0}
    for i in range(8):
        for j in range(max(0,i-1),min(8,i+2)):
            d=cdist(x[:,i],h[:,j],'sqeuclidean')
            mn=np.minimum(D.get((i-1,j),np.inf),D.get((i,j-1),np.inf))
            D[i,j]=d+np.minimum(mn,D.get((i-1,j-1),np.inf))
    return mp,D[7,7]
def analog(X,H,y,sub,ptr,B):
    assert ptr[-1]==len(sub)
    r=H[sub];yy=y[sub];arr=[]
    for j in range(0,len(X),96):
        mp,dtw=distance(X[j:j+96],r)
        def vote(D):
            d=D.round(10);v=np.stack([yy[l+np.argmin(d[:,l:k],axis=1)] for l,k in zip(ptr,ptr[1:])],axis=1)
            return (v.sum(1)+5*B)/(v.shape[1]+5)
        arr.append(np.stack([vote(mp),vote(dtw)],1))
    sh=windows(r,3).reshape(-1,12)
    shapes=sh[sample(len(sh),24)]
    def tr(a):return cdist(windows(a,3).reshape(-1,12),shapes,'sqeuclidean').reshape(len(a),6,-1).min(1)/12
    return np.vstack(arr),tr(H),tr(X)
def obs(o,c,v,d,ids):
    assert d+19<len(c)==len(v)==len(o)
    y=c[d+19,ids]/o[d,ids]-1
    y[~(v[d:d+20,ids]>0).all(0)]=np.nan
    return y
def run(m):
    q=dict(np.load('privP/'+m+'_data.npz'))
    o,c,v,cut,ids,ptr=[q[k] for k in ['o','c','v','cut','ids','ptr']]
    net=dict(np.load(out/(m+'_net.npz')))
    seq,rev,shift,valid=[net[k] for k in ['seq','rev','shift','valid']]
    base=np.load('privP/'+m+'.npz');r=np.load('priv2/'+m+'.npz')
    b=np.load('priv4/'+m+'.npz');keys=b['keys']
    np.testing.assert_array_equal(keys,r['X'][:,[1,-1]])
    np.testing.assert_array_equal(keys[:,0],ids[ptr[21]:])
    np.testing.assert_array_equal(b['day'],np.repeat(cut[21:],np.diff(ptr)[21:]))
    assert np.all(np.diff(cut)>0)
    S=base['calls'][:,0];np.testing.assert_array_equal(S,b['calls'][:,0])
    calls=np.tile(S[:,None],(1,len(labels)))
    calls[:,:3]=base['calls'][:,[0,5,9]]
    prob=np.full(calls.shape,np.nan)
    sign=np.zeros(len(ids),np.int8);prev=np.full(len(r['names']),-1)
    def ix(j):return np.arange(ptr[j],ptr[j+1])
    # Serie allineate solo al verso osservabile nel mese di origine.
    for j,d in enumerate(cut):
        pos=ix(j);kk=ids[pos];assert len(np.unique(kk))==len(kk)
        if j>0 and cut[j-1]+19<d:
            idx=pos[valid[pos]&(prev[kk]>=0)]
            past=obs(o[:d],c[:d],v[:d],cut[j-1],ids[idx])
            take=np.isfinite(past)&(abs(past)>=.03)
            sign[idx[take]]=np.sign(past[take])
        prev.fill(-1);prev[kk]=pos
    V=seq*sign[:,None,None];R=rev*sign[:,None,None]
    def flat(a):return a.reshape(len(ids),-1)
    def withD(a):return np.column_stack((flat(a),shift))
    feat={'I':V[:,:,0],'G8':V[:,:,1],'C8':withD(V[:,:,2]),'L1':V[:,:,3],'L5':V[:,:,4],
          'NET':withD(V[:,:,2:]),'AVG':withD(V.mean(1)),'ORD':withD(np.sort(V,axis=1)),
          'REV':withD(np.concatenate([V[:,:,:3],R],2)),'X':withD(V),'IG':flat(V[:,:,:2])}
    cursor=0;hist=[]
    for j in range(21,55):
        d=cut[j];current=ix(j);active=current[sign[current]!=0]
        while cursor<j and cut[cursor]+19<d:
            k=ix(cursor);k=k[sign[k]!=0]
            y=obs(o[:d],c[:d],v[:d],cut[cursor],ids[k])
            good=np.isfinite(y)&(np.abs(y)>=.03)
            if good.any():hist.append((cursor,k[good],(y[good]*sign[k[good]]<0).astype(float)))
            cursor+=1
        H=np.concatenate([a[1] for a in hist]);y=np.concatenate([a[2] for a in hist])
        counts=np.array([len(a[1]) for a in hist])
        w=np.repeat(1/(len(hist)*counts),counts)
        assert np.isclose(w.sum(),1.) and cut[hist[-1][0]]+19<d and H.max()<ptr[j]
        B=w@y
        enough=len(hist)>=6 and min(y.sum(),len(y)-y.sum())>=10
        end=cut[j-1]+19
        logs.append([m,r['dates'][j-21],d,d-1,d-61,end,int(end<d),cut[hist[-1][0]]+19,len(hist),len(H),int(y.sum()),len(active),len(current),B,int(enough)])
        for k,pos,yy in hist:archive.append([m,j+3,k+3,cut[k]+19,len(yy),int(yy.sum()),1/len(hist)])
        if not (enough and len(active)):continue
        row=active-ptr[21]
        prob[row,3]=B
        for tag,Z in feat.items():
            est,bb=ridge(Z[H],y,w,Z[active])
            prob[row,labels.index(tag)]=est
            if tag=='X':coef.append([m,j+3,*bb])
        sub=np.concatenate([o0+sample(n,16) for o0,n in zip(np.cumsum(np.r_[0,counts[:-1]]),counts)])
        ptr0=np.cumsum(np.r_[0,np.minimum(counts,16)])
        a,u,vv=analog(V[active,:,1:],V[H,:,1:],y,sub,ptr0,B)
        prob[row,14:16]=a
        prob[row,16]=ridge(u,y,w,vv)[0]
        risk=prob[row,3:]
        assert np.isfinite(risk).all()
        calls[row,3:]=np.where(risk<.35,sign[active,None],np.where(risk>.60,-sign[active,None],S[row,None]))
    orient=sign[ptr[21]:]
    assert (abs(calls)==1).all()
    np.savez_compressed(out/(m+'.npz'),keys=keys,calls=calls,labels=labels,prob=prob,active=(orient!=0),orient=orient,seq=seq,shift=shift,regular=net['regular'][ptr[21]:])
    print(m,len(calls),np.sum(orient!=0),flush=True)
if __name__=='__main__':
    logs=[];archive=[];coef=[]
    for m in ['TR','USA','EU']:run(m)
    for name,val,cols in [('trace',logs,'m date cut last_signal last_fit previous_exit previous_closed train_exit months ntrain inversions active n baseline trained'.split()),
       ('train',archive,'m forecast_j origin_j exit n reversed weight'.split()),
       ('coeff',coef,['m','j','intercept']+[k+str(j) for j in range(1,9) for k in ['I','G','C','L1_','L5_']]+['D'])]:
        pd.DataFrame(val,columns=cols).to_csv('p2/'+name+'.csv',index=False,float_format='%.12g')
