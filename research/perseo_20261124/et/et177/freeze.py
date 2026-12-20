"""ET177 · modelli a finestra espansiva e scelte della prima azione per piano."""
from common import *
from scipy.optimize import minimize
from scipy.special import softmax,logsumexp
ARMS=['H','S','P','J','D']
PROBS=['p0','p1','p2','p3'];KEY=['m','plan','date','known','used','nav_date','a','b','age','cut','available','B','weak_a','weak_b','cost_a','cost_b']
def design(a,names):
    flipped=[k[:-1]+('b' if k[-1]=='a' else 'a') if k.endswith(('_a','_b')) else k for k in names]
    return np.vstack([a[names].to_numpy(float),a[flipped].to_numpy(float)])
def normalize(X,w):
    mu=w@X; scale=np.sqrt(w@((X-mu)**2))
    scale=np.where(scale<1.e-10,1.,scale)
    return mu,scale
def logit(X,y,w):
    def loss(b):
        b=b.reshape(-1,4)
        scores=X@b
        prob=softmax(scores,axis=1)
        val=w@(logsumexp(scores,axis=1)-(scores*y).sum(1))+.05*(b[1:]**2).sum()
        grad=X.T@(w[:,None]*(prob-y));grad[1:]+=.1*b[1:]
        return val,grad.ravel()
    f=minimize(loss,np.zeros(X.shape[1]*4),method='L-BFGS-B',jac=True,
            options=dict(ftol=1.e-14,gtol=1.e-10,maxiter=500))
    assert f.success and abs(f.jac).max()<2.e-6
    return f.x.reshape(-1,4)
def fit(d,allrows,q):
    earlier=allrows.loc[allrows.date<q]
    y=outcomes(d,earlier,q)
    a=earlier.merge(y,on='date',validate='1:1')
    a=a[a.available&a.valid]
    assert len(a)>60 and a.renew.max()<q and a.y.nunique()==4
    mo=a.date.str[:7]
    w=1/(mo.groupby(mo).transform('size').to_numpy()*mo.nunique())
    w=np.tile(w/2,2)
    assert abs(w.sum()-1)<1.e-12
    yy=a.y.to_numpy(int);uy=np.eye(4)[np.r_[yy,np.array([0,2,1,3])[yy]]]
    ret=a[['ret_a','ret_b']].to_numpy();rr=np.vstack([ret,ret[:,::-1]])
    models={};base=w@uy;avg=w@rr;coef=[]
    for name,cols in [('p',FULL),('s',SMALL)]:
        raw=design(a,cols);mu,sd=normalize(raw,w)
        X=np.column_stack([np.ones(len(w)),(raw-mu)/sd])
        b=logit(X,uy,w);g=None
        if name=='p':
            g=np.linalg.solve(X.T@(w[:,None]*X)+np.diag([0]+[.25]*len(cols)),X.T@(w[:,None]*rr))
        models[name]=(cols,mu,sd,b,g)
        for i,col in enumerate(['constant']+cols):
            coef.append(dict(m=d['m'],cut=q,model=name,variable=col,mean=0 if i==0 else mu[i-1],
                        scale=1 if i==0 else sd[i-1],**{'b'+str(k):b[i,k] for k in range(4)},
                        r_a=g[i,0] if name=='p' else np.nan,r_b=g[i,1] if name=='p' else np.nan))
    hist=dict(m=d['m'],cut=q,last=a.renew.max(),months=mo.nunique(),plans=a.plan.nunique(),windows=len(a),
            zero=(yy==0).sum(),one=((yy==1)|(yy==2)).sum(),both=(yy==3).sum())
    return (base,avg,models),hist,coef
def predict(model,g):
    base,avg,models=model
    v=g[KEY].copy();ok=g.available;n=ok.sum()
    for i in range(4):v['f'+str(i)]=base[i]
    v['mean']=avg[0]
    for name,(cols,mu,sd,b,r) in models.items():
        raw=design(g[ok],cols)
        X=np.column_stack([np.ones(n*2),(raw-mu)/sd])
        pr=softmax(X@b,axis=1)
        assert np.allclose(pr[:n],pr[n:][:,[0,2,1,3]],atol=2.e-6)
        for i in range(4):v.loc[ok,name+str(i)]=(pr[:n,i]+pr[n:,[0,2,1,3][i]])/2
        if name=='p':
            ret=X@r
            assert np.allclose(ret[:n],ret[n:,::-1],atol=1.e-10)
            v.loc[ok,['pred_a','pred_b']]=(ret[:n]+ret[n:,::-1])/2
    v['prob_a']=v.p1+v.p3;v['prob_b']=v.p2+v.p3
    return v
def decisions(t):
    x=t.copy()
    a=x.available&x.weak_a&(x.pred_a< -x.cost_a)
    b=x.available&x.weak_b&(x.pred_b< -x.cost_b)
    simple=a.astype(int)+2*b.astype(int)
    joint=(a&(x.prob_a>.5)).astype(int)+2*(b&(x.prob_b>.5)).astype(int)
    for k,s in [('H',x.B*3),('P',joint.where(joint==3,0)),('S',joint.where(joint!=3,0)),('J',joint),('D',simple)]:
        active=s.ne(0);first=active&(active.groupby(x.plan).cumsum()==1)
        x['signal_'+k]=s;x[k]=s.where(first,0)
        assert x[x[k]!=0].plan.is_unique
    assert (x.loc[x.J!=0,'J']==(x.S+x.P)[x.J!=0]).all()
    return x
def go(d,rows,until=None):
    records=[];history=[];coef=[]
    t=rows[(rows.date>=START)&(rows.date<=(until or END))]
    for q,g in t.groupby('cut'):
        model,st,c=fit(d,rows,q);history.append(st);coef.extend(c)
        records.append(predict(model,g))
    return decisions(pd.concat(records,ignore_index=True)),history,coef
def execute():
    plans=[];history=[];coef=[];xx=[]
    prior=rd('et176/signals.csv')
    for m in M:
        d=source(m);w=build(d)
        z,h,c=go(d,w)
        sub=prior.loc[prior.m==m]
        for k in ['a','b','plan','date','used','known','weak_a','weak_b','available','B']:
            assert np.array_equal(sub[k],z[k])
        print(m,len(w),len(z),z.available.sum(),z.B.sum(),(z[ARMS]!=0).sum().to_dict(),flush=True)
        plans.append(z);history.extend(h);coef.extend(c);xx.append(w)
    data=pd.concat(plans,ignore_index=True)
    assert len(data)==479 and data.B.sum()==98 and len(history)==36
    save(pd.concat(xx,ignore_index=True),'features.csv.gz');save(history,'training.csv')
    save(coef,'coefficients.csv');save(data,'predictions.csv')
    actions=data[KEY+ARMS]
    save(actions,'decisions.csv')
if __name__=='__main__':execute()
