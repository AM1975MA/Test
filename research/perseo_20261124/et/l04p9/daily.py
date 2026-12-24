import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,sys,subprocess
from pathlib import Path
areas=['TR','USA','EU']
def check(*names):
    for k in names:subprocess.run(['sha256sum','-c','--quiet','p9/'+k+'.sha256'],check=True)
def save(x,f):pd.DataFrame(x).to_csv('p9/'+f+'.csv',index=False,float_format='%.10g')
def load(f):return dict(np.load(f))
def build(m):
    q=load('privP/'+m+'_data.npz');c,v,o,cut,ids,ptr=[q[k] for k in ('c','v','o','cut','ids','ptr')]
    T=int(cut[-1])+1;N=c.shape[1];r=load('priv2/'+m+'.npz')
    ok=(v>0)&(c>0)&np.isfinite(c);activ=np.zeros((T,N),bool)
    def trail(x,n):
        s=np.vstack([np.zeros((1,N)),np.cumsum(x[:T],0,dtype=float)])
        return s[:T]-s[np.maximum(0,np.arange(T)-n)]
    activ[:cut[0]]=trail(ok,20)[:cut[0]]>0
    for j,d in enumerate(cut):
        h=cut[j+1] if j<54 else T;a=ids[ptr[j]:ptr[j+1]];activ[d:h,a]=True
        assert np.array_equal(a,np.sort(a)) or len(set(a))==len(a)
    activ[:2]=False
    valid=np.zeros_like(ok);valid[1:]=ok[1:]&ok[:-1]
    with np.errstate(divide='ignore',invalid='ignore'):
        R=np.where(valid,np.log(c)-np.log(np.roll(c,1,axis=0)),0).clip(-.35,.35)
        ret=c[19:T+19]/o[:T]-1
    vs=np.concatenate([np.zeros((1,N),int),np.cumsum(v>0,0,dtype=np.int32)],0)
    good=(vs[20:T+20]-vs[:T]==20)&np.isfinite(ret)&(o[:T]>0)&(c[19:T+19]>0)
    y=np.where(good&activ,1+(ret>=.03).astype(int)-(ret<=-.03).astype(int),-1).astype('i1')
    y0=np.load('priv3/y'+m+'.npy')
    tar=np.concatenate([y[d,ids[ptr[j]:ptr[j+1]]] for j,d in enumerate(cut) if j>=21])
    assert np.array_equal(tar,np.where(np.isfinite(y0),1+(y0>=.03).astype(int)-(y0<=-.03).astype(int),-1))
    extra=[]
    for n in [5,20,60,120]:
        cnt=trail(valid,n);total=trail(R,n);ss=trail(R**2,n);sd=np.sqrt(np.maximum(0,ss/cnt.clip(1)-(total/cnt.clip(1))**2))
        extra.extend([(total/np.sqrt(cnt.clip(1))/sd.clip(.001)).clip(-5,5)/2,
             np.where(cnt>=2,np.log(sd.clip(.0005)/.01).clip(-3,3),0)])
        if n==60:scale=sd.clip(.002)
    X=np.lib.format.open_memmap('priv9/'+m+'_X.npy','w+',dtype='float16',shape=(T,N,58))
    for k in range(25):
        d=k+1
        X[:d,:,k]=0;X[:d,:,25+k]=0
        X[d:,:,k]=(R[:T-d]/scale[d:]).clip(-5,5)
        X[d:,:,25+k]=valid[:T-d]
    for k,f in enumerate(extra):X[:,:,50+k]=f
    X.flush();del X
    dates=pd.read_csv('s3/time'+m+'.csv').date.to_numpy(str)
    np.savez_compressed('priv9/'+m+'.npz',y=y,activ=activ,cut=cut,ids=ids,ptr=ptr,dates=dates)
    rows=[]
    for j,d in enumerate(cut):
        a=y[:d-19];n=(a>=0).sum(1)
        rows.append(dict(area=m,j=j,date=dates[j],origin=d,latest_feature=d-1,latest_train=d-20,train_end=d-1,
            dates=sum(n>0),rows=sum(n),pre_P01=(a[:cut[0]]>=0).sum(),n_tickers=sum((a>=0).any(0)),
            nodes=activ[d].sum(),
            ordered_pairs=activ[d].sum()*(activ[d].sum()-1)))
    save(rows,'sizes_'+m)
    print(m,rows[21],rows[-1],flush=True)
if __name__=='__main__':check('input');build(sys.argv[1])
