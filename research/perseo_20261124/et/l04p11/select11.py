from build11 import *
from scipy.special import expit,logit
from scipy.optimize import minimize
components=['M','C','R','D','L','P','R147','R347','Initial']
combos={'B':['B'],'MC':['B','M','C'],'MCR':['B','M','C','R']}
modes=['P10']+list(combos)
def weights(t):
    w=1/np.bincount(t)[t];return w/w.sum()
def scaled(z,y,t):
    w=weights(t)
    return min((w@np.logaddexp(0,z/T*(1-2*y)),abs(T-1),T) for T in (1.,.75,1.5))
def fit(x,y,w):
    # Fixed ridge penalty per unit weight. Raw logits, unpenalised intercept.
    x=np.column_stack([np.ones(len(x)),x])
    def fun(b):
        z=x@b
        return w@np.logaddexp(0,z*(1-2*y))+.01*(b[1:]@b[1:]), x.T@(w*(expit(z)-y))+.02*np.r_[0,b[1:]]
    res=minimize(fun,np.zeros(x.shape[1]),jac=True,method='L-BFGS-B',options=dict(gtol=1.e-10,ftol=1.e-14,maxiter=300))
    assert np.max(np.abs(fun(res.x)[1]))<1e-6
    return res.x
def prepare(m):
    q=load('priv9/'+m+'.npz');src=load('priv11/'+m+'.npz');old=load('priv10/'+m+'_locked.npz')
    t=np.repeat(np.arange(10,55),np.diff(q['ptr'])[10:])
    ids=q['ids'][q['ptr'][10]:];cut=q['cut'];key=(cut[t],ids)
    y=src['y'][key];actual=q['y'][key];raw={};trace=[]
    for mode in 'MCRDLPB':
        for seed in [147,347]:
            a=load(('priv10/' if mode=='B' else 'priv11/')+m+'_'+mode+str(seed)+'.npz')
            assert len(a['p'])==len(t) and np.isfinite(a['p']).all()
            assert np.all(a['trace'][:,4]+19<cut[a['trace'][:,0].astype(int)])
            raw[mode+str(seed)]=a['p'][:,1].astype(float)
            if mode=='R':raw['I'+str(seed)]=a['zero'][:,1].astype(float)
            if mode!='B':
                assert len(a['trace'])==52
                for j,ep,steps,ndays,last,loss,lr in a['trace']:
                    trace.append(dict(area=m,model=mode,seed=seed,origin=int(j),epoch=int(ep),steps=int(steps),days=int(ndays),last=int(last),trainLL=loss,lr=lr))
        raw[mode]=.5*(raw[mode+'147']+raw[mode+'347'])
    raw['Initial']=.5*(raw['I147']+raw['I347'])
    z={k:logit(v.clip(1e-7,1-1e-7)) for k,v in raw.items()}
    return q,src,old,t,ids,y,actual,z,trace
def run(m):
    q,src,old,t,ids,y,actual,z,trace=prepare(m);cut=q['cut']
    ext=t>=21;assert np.array_equal(old['month'],t[ext]-21) and np.array_equal(old['ids'],ids[ext])
    base=list(old['names']).index('P10')
    h=old['label'][:,base];p=old['p'][:,base]
    rawp=p[:,2]/(p[:,0]+p[:,2])
    rows=[];stacks=[];comp=[];ab=[];signs=[]
    for j in range(21,55):
        ii=t==j;mask=cut[t]+19<cut[j]
        assert t[mask].max()<j
        preds=[]
        for k in components:
            c={'M':0,'C':1}.get(k,2);v=mask&(y[:,c]>=0)
            loss,_,T=scaled(z[k][v],y[v,c],t[v])
            preds.append(expit(z[k][ii]/T))
            rows.append(dict(area=m,origin=j,date=q['dates'][j],cut=cut[j],last_label=cut[max(t[v])]+19,inner_dates=len(set(t[v])),model=k,T=T,LL=loss,n=sum(v)))
        comp.append(np.column_stack(preds))
        va=mask&((actual==0)|(actual==2));u=(actual[va]//2);w=weights(t[va]);assert len(set(u))==2
        ps=[];hs=[]
        for k,keys in combos.items():
            x=np.column_stack([z[b] for b in keys]);b=fit(x[va],u,w)
            a=expit(b[0]+x[va]@b[1:])
            def ba(th):
                return .5*sum((w[u==g]@((a[u==g]>=th)==g))/w[u==g].sum() for g in (0,1))
            val,_,th=max((ba(i/100),-abs(i-50),i/100) for i in range(35,66,5))
            pred=expit(b[0]+x[ii]@b[1:]);ps.append(pred);hs.append((pred>=th)*2)
            stacks.append(dict(area=m,origin=j,date=q['dates'][j],model=k,n=sum(va),BA=val,threshold=th,intercept=b[0],**dict(zip(keys,b[1:]))))
        ab.append(np.column_stack(ps));signs.append(np.column_stack(hs))
    joined=np.column_stack([rawp,np.vstack(ab)])
    decisions=np.column_stack([h,np.where(h[:,None]==1,1,np.vstack(signs))])
    assert np.all((decisions==1)==(h[:,None]==1))
    np.savez_compressed('priv11/'+m+'_locked.npz',month=old['month'],ids=old['ids'],comp=np.vstack(comp),names=components,ab=joined,h=decisions,modes=modes)
    write(rows,'choices_'+m);write(stacks,'stack_'+m);write(trace,'train_'+m);print(m,joined.shape,flush=True)
if __name__=='__main__':
    subprocess.run(['sha256sum','-c','--quiet','p11/data.sha256','p11/paths.sha256','p11/input.sha256'],check=True)
    for m in areas:run(m)
