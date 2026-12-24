"""L04P6. Decisions at open d. Only resolved past outcomes enter estimation."""
import os,sys,subprocess
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
sys.path.insert(0,'p5')
from forecast5 import feature,regression,returns,unit
from pathlib import Path
import numpy as np,pandas as pd
def save(rows,name):pd.DataFrame(rows).to_csv(name,index=False,float_format='%.12g')
areas=['TR','USA','EU']
sym={'USA':'XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()}
sym['TR']=sym['EU']='EXV3 EXV1 EXH1 EXV4 EXH4 EXV5 EXH3 EXH9 EXV6'.split()
labels='S StopV3 Geo Breadth Prop Freq Simple Recent Average Last Outside'.split()
def observed(c,v,d,ids,grp,h=20):
    assert d+h<=len(c)
    z=returns(c[d-1:d+h,ids],v[d-1:d+h,ids]);a,n=unit(z)
    keep=(np.isfinite(z).sum(0)>=.9*h)&(n>1e-12)
    pos=np.nansum(z,axis=0)>0
    return np.array([pos[k].mean() if k.any() else np.nan for k in [keep]+[keep&(grp!=i) for i in range(9)]])
def make(c,v,ix,anc):
    assert len(c)==141
    ids,raw=feature(c,v,ix)
    x=returns(c[:,ids],v[:,ids])
    z=returns(c[:,anc],v[:,anc])[:120]
    cor=[]
    for a in z.T:
        mask=np.isfinite(a[:,None])&np.isfinite(x[:120])
        A=np.where(mask,a[:,None],np.nan);B=np.where(mask,x[:120],np.nan)
        u,sd=unit(A);w,ss=unit(B)
        cor.append(np.where((mask.sum(0)>=80)&(sd>1e-12)&(ss>1e-12),np.sum(u*w,0),-np.inf))
    R=np.array(cor);assert np.isfinite(R.max(0)).all()
    g=R.argmax(0)
    up=np.stack([x[-20:].sum(0),x[-10:-5].sum(0),x[-5:].sum(0)],1)>0
    b=up.mean(0);assert b[0]==raw[3]
    rows=np.zeros((9,9));gap=np.zeros((9,2))
    for i in range(9):
        members=(g==i);n=members.sum();t=len(g)-n
        enough=n>=3 and t>=10
        inside=up[members].mean(0) if n else np.full(3,np.nan)
        outside=up[~members].mean(0) if t else np.full(3,np.nan)
        rows[i]=np.r_[n,t,int(enough),inside,outside]
        if enough:gap[i]=(inside[1:]-outside[1:])*(1-2*int(outside[0]>=.5))
    return ids,g,np.r_[abs(b[0]-.5),raw[1],b],rows,gap
def fit(X,Y,mask,j):
    tr=np.flatnonzero(mask);assert (tr<j).all()
    y=Y[tr];assert np.isfinite(y).all()
    f=(y.sum()+1)/(len(y)+2)
    if len(y)<12 or min(y.sum(),len(y)-y.sum())<2:return f
    return regression(X[tr],y,X[j])[0]
def run(m):
    q=dict(np.load('privP/'+m+'_data.npz'))
    c,v,cut,ids,ptr=[q[k] for k in ['c','v','cut','ids','ptr']]
    anc=np.load('priv3/axes'+m+'.npy');r=dict(np.load('priv2/'+m+'.npz'))
    old=dict(np.load('privP5/'+m+'.npz'))
    dates=pd.read_csv('s3/time'+m+'.csv');assert np.array_equal(cut,dates['first']) and np.array_equal(r['dates'],dates.date[21:])
    assert np.array_equal(ids[ptr[21]:],r['X'][:,1])
    U=[];G=[];B=[];R=[];Z=[];Y=np.full((55,10),np.nan);probs=[];ext=[];k=0
    for j,d in enumerate(cut):
        ix=ids[ptr[j]:ptr[j+1]]
        assert set(anc)<=set(ix)
        u,g,b,rows,gap=make(c[d-141:d],v[d-141:d],ix,anc)
        assert np.array_equal(old['members'][old['ptr'][j]:old['ptr'][j+1]],u)
        U.append(u);G.append(g);B.append(b);R.append(rows);Z.append(gap)
        if j<21:continue
        while k<j and cut[k]+19<d:
            obs=observed(c[:d],v[:d],cut[k],U[k],G[k])
            start=np.r_[B[k][2],R[k][:,6]]
            Y[k]=np.where(np.isfinite(start+obs),(obs>=.5)!=(start>=.5),np.nan)
            k+=1
        assert k==sum(cut+19<d)
        X=np.array(B);z=np.array(Z);tr=np.arange(j+1)<k
        assert np.isfinite(Y[:k,0]).all()
        design=[X[:,:3],X,np.c_[X,z.reshape(j+1,-1)],np.c_[X,z.mean(2)],np.c_[X,z[:,:,1]]]
        p=[(Y[:k,0].sum()+1)/(k+2)]+[fit(a,Y[:,0],tr,j) for a in design]
        probs.append(p);np.testing.assert_allclose(p[:2],old['prob'][j-21,1,:2],atol=1e-10,rtol=0)
        base=dict(m=m,date=dates.date[j],j=j,d=d,last=d-1,train_end=cut[k-1]+19)
        preds.append(dict(**base,n=len(g),train=k,turns=int(Y[:k,0].sum()),**dict(zip(['F','B','C','L','Average','Last'],p))))
        e=np.full((9,2),np.nan)
        for i,symbol in enumerate(sym[m]):
            a=np.array(R)[:,i];eligible=a[:,2]>0
            x=np.c_[a[:,6],abs(a[:,6]-.5),a[:,7:9]]
            t=eligible&tr&np.isfinite(Y[:j+1,i+1]);xx=np.c_[x,z[:,i]]
            if eligible[j]:e[i]=[fit(w,Y[:,i+1],t,j) for w in (x,xx)]
            trace.append(dict(**base,ticker=symbol,train=t.sum(),**dict(zip('n outside valid in20 in_old in_new out20 out_old out_new'.split(),a[j])),C=e[i,0],L=e[i,1]))
        ext.append(e)
    P=np.array(probs);E=np.array(ext)
    grp=np.full(len(r['X']),-1,int);pool=np.full(len(grp),np.nan);offset=0
    for j in range(21,55):
        ix=ids[ptr[j]:ptr[j+1]];sl=slice(offset,offset+len(ix))
        group=np.full(c.shape[1],-1);group[U[j]]=G[j];grp[sl]=group[ix]
        pr=E[j-21,:,1]
        for i in range(9):
            use=(np.arange(9)!=i)&np.isfinite(pr)
            if use.sum()>=3:pool[sl][group[ix]==i]=pr[use].mean()
        offset+=len(ix)
    S,stop,geo,breadth=old['calls'][:,[0,1,4,11]].T
    mth=r['X'][:,-1].astype(int)
    call=lambda t:np.where(t,stop,S)
    C=np.column_stack([S,stop,geo,breadth]+[call(P[mth,h]<.5) for h in [3,0,1,2,4,5]]+[call(pool<.5)])
    assert C.shape==(len(grp),len(labels)) and (abs(C)==1).all()
    np.savez_compressed('priv6/'+m+'.npz',calls=C,labels=labels,prob=P,external=E,rows=R,gap=Z,base=B,ids=np.concatenate(U),ptr=np.cumsum([0]+list(map(len,U))),group=np.concatenate(G),mapping=grp,pool=pool,s=old['s'],regular=old['regular'])
if __name__=='__main__':
    subprocess.run('sha256sum --quiet -c p6/input.sha256'.split(),check=True)
    Path('priv6').mkdir(exist_ok=True)
    for m in areas:
        preds=[];trace=[];run(m)
        save(preds,'p6/pred_'+m+'.csv');save(trace,'p6/group_'+m+'.csv')
        print(m,len(preds),len(trace))

