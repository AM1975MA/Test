import sys,itertools,warnings
sys.path.insert(0,'et137')
from lock import *
from scipy.special import expit
from scipy.stats import rankdata
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
warnings.simplefilter('error',ConvergenceWarning)
D=Path('et143');markets=['USA','EU','TR'];key=['market','date']
cols='mean_logit external breadth dispersion disagreement lag ewma square velocity acceleration delta_sd skew hhi w1 rho q10 q50 q90 interaction scaled signed lo mid hi asym q_out q_gap location shape turnover'.split()
pairs=list(itertools.combinations(range(30),2))
labels=cols+[cols[i]+'+'+cols[j] for i,j in pairs]
terms=['L1','EN'];pen=[8,2,.5]
def readset():
    a=pd.read_csv('et142/features.csv',float_precision='round_trip')
    for p,c in [('et140/extra_lock.csv',['q_out','q_gap']),('et141/extra_lock.csv',['location','shape','turnover']),('et142/predictions.csv',['old'])]:
        b=pd.read_csv(p,float_precision='round_trip')
        a=a.merge(b[key+c],on=key,validate='1:1')
    assert len(a)==174 and np.isfinite(a[cols]).all().all() and np.allclose(a.velocity,a.change)
    y=read('outcome');f=read('forecast')
    assert y[key+['ticker']].equals(f[key+['ticker']])
    rows=[]
    for m in markets:
        by=f[f.market.eq(m)&f.ok&f.rep].groupby('date')
        for d,g in pd.read_csv('et139/'+m+'.csv').groupby('date'):
            v=y.loc[g.row];pool=by.get_group(d);assert len(g)==10 and set(g.row)<=set(pool.index)
            u=int(v.up.sum());l=int(v.dn.sum());ok=v.valid.all()
            rows.append([m,d,len(pool),ok,u if ok else None,l if ok else None,v.end.iloc[0] if ok else '',int(u>l) if ok and u!=l else np.nan])
            if ok:assert v.end.nunique()==1 and v.end.iloc[0]>d
    return a.merge(pd.DataFrame(rows,columns=key+'eligible complete up dn end target'.split()),on=key,validate='1:1').sort_values(['date','market']).reset_index(drop=True)
def scale(x,z):
    mu=x.mean(0);sd=x.std(0);sd[sd<1e-10]=1
    return np.clip((x-mu)/sd,-3,3),np.clip((z-mu)/sd,-3,3)
def ridge(x,t,z):
    # Vectorized Newton fit of all univariate and bivariate ridge models.
    j=np.array([(k,30) for k in range(30)]+pairs)
    u=np.c_[x,np.zeros(len(t))][:,j].transpose(1,0,2)
    H=np.concatenate([np.ones((*u.shape[:2],1)),u],axis=2)
    w=.5/np.where(t,t.mean(),1-t.mean());b=np.zeros((len(j),3));P=np.diag([0,4,4])
    for step in range(40):
        p=expit((H@b[:,:,None])[:,:,0])
        grad=(H.transpose(0,2,1)@((p-t)*w)[:,:,None])[:,:,0]+b@P
        if abs(grad).max()<1e-9:break
        V=H.transpose(0,2,1)@(H*(w*p*(1-p))[:,:,None])+P
        b-=np.linalg.solve(V,grad[:,:,None])[:,:,0]
    assert abs(grad).max()<1e-8
    return expit(b[:,0]+(np.r_[z,0][j]*b[:,1:]).sum(1))
def choose(t,p,mask=None,brier=False):
    if min(t.sum(),len(t)-t.sum())<2 or len(t)<8:return -1
    v=((p-t[:,None])**2).mean(0)
    if brier:return np.argmin(v)
    u=np.sign(p-.5)
    score=np.rint(u[t==1].sum(0)*(t==0).sum()-u[t==0].sum(0)*(t==1).sum())
    if mask is not None:score[~mask]=-np.inf
    return np.lexsort((np.arange(len(v)),v,-score))[0]
def sparse(X,y,lam,alpha):
    H=np.c_[np.ones(len(X)),X];w=.5/np.where(y,y.mean(),1-y.mean())
    L=np.linalg.eigvalsh(H.T@(w[:,None]*H))[-1]/4+lam*(1-alpha)
    b=z=np.zeros(H.shape[1])
    for step in range(30000):
        a=z-(H.T@(w*(expit(H@z)-y))+lam*(1-alpha)*np.r_[0,z[1:]])/L
        a[1:]=np.sign(a[1:])*np.maximum(abs(a[1:])-lam*alpha/L,0)
        if abs(a-z).max()*L<1e-7:return a
        z=a+step/(step+3)*(a-b)
        if (z-a)@(a-b)>0 and step%100==99:z=a
        b=a
    raise ValueError('convergence')
def run():
    a=readset();x=a[cols].values;t=a.target.values
    pred=np.full((174,465),.5);track=np.full((174,2,2,3),.5)
    records=[];coef=[];clock=[]
    for i,r in a.iterrows():
        m=r.market;d=r.date
        valid=(a.end<d)&(a.date.str[:7]<d[:7])&a.target.notna()
        rec=dict(market=m,date=d,old=r.old)
        for pool in [0,1]:
            ix=np.flatnonzero(valid & (True if pool else a.market.eq(m)))
            assert np.all(ix<i)
            y=t[ix];suffix='pool' if pool else ''
            clock.append([m,d,pool,len(ix),a.end.iloc[ix].max() if len(ix) else '',sum(y)])
            if not pool:
                assert len(ix)==r.votes
                rec['freq']=(1+y.sum())/(2+len(y))
                if len(set(y))==2:
                    X,Z=scale(x[ix],x[i]);pred[i]=ridge(X,y,Z)
                mask=np.ones(len(pairs),bool)
                if len(ix)>=8:
                    R=rankdata(x[ix],axis=0);R-=R.mean(0);R/=np.maximum(np.linalg.norm(R,axis=0),1e-12)
                    mask=abs((R.T@R)[np.triu_indices(30,1)])<.8
                for name,ids in [('S',np.arange(30)),('G',np.arange(30,465)),('Gc',np.arange(30,465))]:
                    k=choose(y,pred[ix][:,ids],mask if name=='Gc' else None)
                    rec[name]=pred[i,ids[k]] if k>=0 else .5
                    rec[name+'_id']=labels[ids[k]] if k>=0 else '-'
                    if name=='G':
                        j=pairs[k];best=choose(y,pred[ix][:,j])
                        rec['L']=pred[i,j[best]] if k>=0 else .5
                        rec['L_id']=cols[j[best]] if k>=0 else '-'
            rec['ridge'+suffix]=.5
            if len(set(y))==2:
                X,Z=scale(x[ix],x[i])
                fit=LogisticRegression(C=.25,class_weight='balanced',tol=1e-9,max_iter=500).fit(X,y)
                rec['ridge'+suffix]=fit.predict_proba(Z[None,:])[0,1]
            for j,name in enumerate(terms):
                if pool and j==0:continue
                k=choose(y,track[ix,pool,j,:],brier=True)
                for l,c in enumerate(pen):
                    if len(set(y))<2:continue
                    co=sparse(X,y,c,[1.,.5][j])
                    track[i,pool,j,l]=expit(co[0]+Z@co[1:])
                    if l==k:
                        coef.append([m,d,name+suffix,c,*co])
                        rec[name+suffix+'_size']=int((abs(co[1:])>1e-6).sum())
                rec[name+suffix]=track[i,pool,j,k] if k>=0 else .5
                rec[name+suffix+'_pen']=pen[k] if k>=0 else np.nan
        records.append(rec)
    pd.DataFrame(records).to_csv(D/'policy.csv',index=False)
    pd.DataFrame(clock,columns=key+['pool','n','last','positive']).to_csv(D/'clock.csv',index=False)
    pd.DataFrame(coef,columns=key+['model','penalty','intercept']+cols).to_csv(D/'coefficients.csv',index=False)
    pd.DataFrame(track.reshape(len(a),-1)).to_csv(D/'tuning.csv',index=False)
    import hashlib
    for m in markets:
        mat=pred[a.market==m]
        pd.DataFrame(mat,columns=labels).to_csv(D/(m+'.csv'),index=False,float_format='%.12g')
    print(a.groupby('market').size())
if __name__=='__main__':run()
