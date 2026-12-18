import sys
sys.path.insert(0,'et137')
from lock import *
from scipy.special import expit,logit,xlogy
from scipy.optimize import minimize
D=Path('et140');K=['market','date'];markets=['USA','EU','TR']
sel={'M':[0],'X':[0,1,2],'D':[0,3,4],'T':[0,5,6],'K':[0,7,8],'B':list(range(9))}
def model(x,t,z,bal=True):
    if len(set(t))<2:return np.full(len(z),.5)
    t=np.array(t,float);w=np.ones(len(t))
    if bal:w=.5/np.where(t,t.mean(),1-t.mean())
    x=np.array(x,float);s=x.std(0);s=np.where(s<1e-10,1,s)
    def norm(a):return np.c_[np.ones(len(a)),np.clip((a-x.mean(0))/s,-3,3)]
    H=norm(x)
    def loss(b):
        l=H@b
        return w@(np.logaddexp(0,l)-t*l)+2*b[1:]@b[1:],H.T@(w*(expit(l)-t))+4*np.r_[0,b[1:]]
    fit=minimize(loss,np.zeros(H.shape[1]),jac=True,method='BFGS',tol=1e-8)
    assert abs(fit.jac).max()<2e-5
    return expit(norm(z)@fit.x)
def predict():
    f=read('forecast');y=read('outcome')
    assert f[K+['ticker']].equals(y[K+['ticker']])
    panel=f[f.ok&f.rep].groupby(K)
    log=[]
    for m in markets:
        a=pd.read_csv('et139/'+m+'.csv',float_precision='round_trip')
        past=[];prev=None;out=[]
        for d,g in a.groupby('date'):
            g=g.sort_values('R',ascending=False).copy()
            assert list(g.R)==list(range(-1,-11,-1))
            p=logit(g.P.values);base=np.average(p,weights=g.q)
            others=panel.get_group((m,d)).drop(g.row)
            assert len(others)>=10 and others.sign.notna().all()
            ready=[r for r in past if r[0]<d]
            h=[r for r in ready if r[1]!=0]
            vals=[r[1]/10 for r in ready]
            ema=np.average(vals,weights=2**(np.arange(len(vals))/3)) if vals else 0
            x=np.array([base,others.sign.mean(),(others.sign>.5).mean(),p.std(),abs(g.P-g.O).mean(),vals[-1] if vals else 0,ema,base**2,base-prev if prev!=None else 0])
            assert np.isfinite(x).all()
            prev=base
            X=np.array([r[2] for r in h]).reshape(-1,9);t=[int(r[1]>0) for r in h]
            for name,j in sel.items():g[name]=model(X[:,j],t,x[None,j])[0]
            Z=np.array([v for r in ready for v in r[3]]).reshape(-1,1)
            u=[v for r in ready for v in r[4]]
            g['U']=model(Z,u,p[:,None],False);g['A']=model(Z,u,p[:,None])
            g['corrected']=expit(logit(g.A)+logit(np.mean(u))) if len(set(u))==2 else .5
            g['J']=expit(p-base+logit(g.B))
            assert np.array_equal(np.argsort(p,kind='stable'),np.argsort(g.J.values,kind='stable'))
            ent=-xlogy(g.J,g.J)-xlogy(1-g.J,1-g.J)
            g['keep']=ent.rank(method='first')<=5
            assert g.keep.sum()==5
            log.append([m,d,len(ready),max([r[0] for r in ready],default=''),len(u),sum(u),len(t),sum(t),*x])
            out.append(g[K+['row','R','P','U','A','corrected',*sel,'J','keep']])
            v=y.loc[g.row]
            if v.valid.all():
                assert v.end.nunique()==1 and v.end.iloc[0]>d
                mask=(v.up|v.dn).values
                past.append((v.end.iloc[0],int(v.up.sum())-int(v.dn.sum()),x,p[mask],v.up.values[mask].astype(int)))
        pd.concat(out).to_csv(D/(m+'.csv'),index=False)
    pd.DataFrame(log,columns=K+'past last events up votes positive mean_logit external breadth dispersion disagreement lag ewma square change'.split()).to_csv(D/'features.csv',index=False)
if __name__=='__main__':predict()
