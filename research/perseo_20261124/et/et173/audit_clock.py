"""Re-estimate the ET172 residual at each plan on a truncated tape. No future-price rows for fitting."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from scipy.sparse import csr_matrix
sys.path[:0]=['et166','et172']
from data import load,prices
from train import beta,features
D=Path('et173')
# The archive has a dated membership table, not a certificate of first publication.
def factors(W,x):
    num=(W@np.nan_to_num(x).T).T;den=(W@np.isfinite(x).astype(float).T).T
    return num.sum(1,keepdims=True)/den.sum(1,keepdims=True).clip(1),num/np.where(den>0,den,np.nan)
def setup(plan,close):
    i,ids,W,g=plan
    past=np.diff(np.log(close[i-121:i,ids]),axis=0)
    m,h=factors(W,past);b=beta(h,m);h=h-m*b
    B=beta(past,m);C=beta(past-m*B,h[:,g])
    return b,B,C
def X(plan,coeff,close,start,last):
    i,ids,W,g=plan;b,B,C=coeff
    # last excluded. Attach an empty row because the features end one day before the origin.
    lag=np.diff(np.log(close[start-121:last-1,ids]),axis=0)
    m,h=factors(W,lag);r=lag-m*B-(h-m*b)[:,g]*C
    f,s=features(np.vstack([r,np.zeros((1,len(ids)))]),last-start)
    assert f.shape[:2]==(last-start,len(ids))
    return f,s
def audit(m):
    dates,names,o,cl,v=prices(m)
    cl[cl<=0]=np.nan;o[o<=0]=np.nan
    F=load('forecast');F=F[F.ok&(F.market==m)]
    orig=pd.read_csv(D/'features.csv.gz',float_precision='round_trip').query('market==@m')
    log=pd.read_csv('et172/train_'+m+'.csv').query('k==20').set_index('j')
    out=[];pending=[];H=np.zeros((13,13));last_day=-1
    for j,d in enumerate(sorted(F.date.unique())):
        p=np.load(f'et165/{m}{j}.npz');i=int(p['first']);ids=p['tick'];g=p['g'];L=p['yi'].shape[0]
        sub=F[F.date==d].sort_values('ticker')
        _,ix,cnt=np.unique(sub.family_id,return_inverse=True,return_counts=True)
        W=csr_matrix((1/cnt[ix],(g,np.arange(len(g)))))
        assert dates[i]==pd.Timestamp(d) and np.array_equal(names[ids],sub.ticker)
        close=cl[:i];op=o[:i];vol=v[:i]
        tail=[]
        for old,coeff,start,end in pending:
            cut=min(i-19,end)
            if cut>start:
                _,idx,w,group=old;b,B,C=coeff
                originday=np.arange(start,cut)[:,None]
                y=np.log(close[originday+19,idx]/op[originday,idx])
                good=np.logical_and.reduce([vol[originday+k,idx]>0 for k in range(20)])
                y[~good]=np.nan
                mf,gf=factors(w,y);real=y-mf*B-(gf-mf*b)[:,group]*C
                x,s=X(old,coeff,close,start,cut)
                valid=np.isfinite(real)
                t=np.column_stack([np.ones(valid.sum()),x[valid],(real[valid]/s[valid]/np.sqrt(20)).clip(-5,5)])
                H+=t.T@t;last_day=max(last_day,cut-1+19)
            if cut<end:tail.append((old,coeff,max(cut,start),end))
        plan=(i,ids,W,g);coeff=setup(plan,close)
        pending=tail+[(plan,coeff,i,i+L)]
        if j<24:continue
        assert last_day<i and log.loc[j,'trainR']==H[0,0]
        x,s=X(plan,coeff,close,i,i+1)
        mu=H[0,1:]/H[0,0];cov=H[1:,1:]/H[0,0]-np.outer(mu,mu)
        sd=cov.diagonal()[:-1].clip(1.e-12)**.5
        w=np.linalg.solve(cov[:-1,:-1]+.01*np.diag(sd**2),cov[:-1,-1])
        pred=(mu[-1]+(x[0]-mu[:-1])@w)*s[0]*np.sqrt(20)
        block=orig[orig.j==j]
        assert np.array_equal(block.idx,ids)
        err=np.max(abs(pred-block.R.to_numpy()))
        assert err<1.e-9,(m,j,err)
        out.append([m,j,d,dates[i-1],dates[last_day],len(ids),int(H[0,0]),err])
    frame=pd.DataFrame(out,columns='m j date latest_price latest_training_end predictions nfit max_error'.split())
    frame.to_csv(D/f'clock_{m}.csv',index=False)
    print(m,len(out),frame.predictions.sum(),frame.max_error.max())
if __name__=='__main__':audit(sys.argv[1])
