"""ET40–44. Shared time splits, standardized strictly on available histories."""
from data40 import *
MODELS=['C','H','N','R','G','K','X','KX','L','S','XO']
PAIRS=[(r,'C') for r in ['N','R','G','K','X','L','S']]+[('KX','K'),('L','S')]
MARKETS=sorted(M)
def frame():
    s,y,_=dataset('signals32')
    original=s.join(y[['D','diff','event']]).reset_index()
    cx=read40('context')
    assert (cx.USA_latest<cx.date).all() and (cx.EU_latest<cx.date).all()
    original=original.merge(cx[['market','month']+REG],on=['market','month'],validate='one_to_one')
    original['alt']='real'
    a=read40('examples').query("alt!='real'").copy()
    f=pd.concat([original,a],ignore_index=True)
    f['mi']=pd.Index(MONTH).get_indexer(f.month)
    f['group']=pd.Index(MARKETS).get_indexer(f.market)
    f['jan']=(f.month=='2022-01')&(f.market=='USA')
    assert f[FEAT+['D','event','diff']].notna().all().all()
    return f
def calc(mat,Y,v,weight,pen,robust,verify):
    root=np.ones(len(weight));h=0.
    for step in range(101):
        w=weight*root
        b=np.linalg.solve((mat.T*w)@mat+np.diag(pen),(mat.T*w)@Y)
        if not robust:break
        resid=np.linalg.norm(Y-mat@b,axis=1)
        if step==0:h=max(1e-12,1.5*np.median(resid))
        z=np.minimum(1,h/np.maximum(resid,1.e-30))
        if np.max(abs(z-root))<1e-8:break
        if step==100:raise RuntimeError('Huber failed to converge')
        root=z
    if verify:
        u=np.sqrt(w)[:,None]
        exact=np.linalg.lstsq(np.vstack([mat*u,np.diag(np.sqrt(pen))]),np.vstack([Y*u,np.zeros((len(pen),Y.shape[1]))]),rcond=None)[0]
        np.testing.assert_allclose(b,exact,atol=2.e-10,rtol=0.)
    return v@b,root,step
def fit(train,obs,rule,cols,verify):
    # Share one unit of weight among examples on a single market and date.
    wt=1/train.groupby(['month','market']).month.transform('size').values
    mg=train.group.values;tot=wt.sum();groups=np.eye(3)[mg];counts=groups.T@wt
    assert np.all(counts>=22)
    Y=train[['D','diff','event']].values.copy()
    scale=rule in ['N','K','KX'];rob=rule in ['R','K','KX'];local=rule in ['G','K','KX']
    rms=np.sqrt((groups.T@(wt*Y[:,0]**2))/counts) if scale else np.ones(3)
    Y[:,:2]/=rms[mg,None];A=Y[:,0].clip(min=0)**2;B=Y[:,0].clip(max=0)**2
    T=np.column_stack([A,B]);x=train[cols].values;v=obs[cols].values
    mu=np.average(x,weights=wt,axis=0);sd=np.sqrt(np.average((x-mu)**2,weights=wt,axis=0))
    sd[sd<1e-10]=1.
    def transform(x,g):
        z=np.clip((x-mu)/sd,-3,3);base=np.column_stack([np.ones(len(z)),z])
        if rule=='H':return base[:,0:1],np.zeros(1)
        pen=np.r_[0.,np.repeat(tot,len(cols))]
        if not local:return base,pen
        return np.column_stack([base]+[base*(g==j)[:,None] for j in range(3)]),np.r_[pen,np.repeat(counts,base.shape[1])]
    z,p=transform(x,mg);q,_=transform(v,obs.group.values)
    pred,weights,step=calc(z,T,q,wt,p,rob,verify)
    # Separate robust fits on each diagnostic prediction to avoid mixing units.
    dd,_,a=calc(z,Y[:,1:2],q,wt,p,rob,verify);dd=dd[:,0]*rms[obs.group.values]
    prob,_,b=calc(z,Y[:,2:3],q,wt,p,rob,verify);prob=np.clip(prob[:,0],.01,.99)
    val=np.maximum(pred,0);frac=np.divide(.5*val[:,0],val.sum(1),out=obs.base_w.values.copy(),where=val.sum(1)>0)
    assert np.isfinite(frac).all() and (frac>=0).all() and (frac<=.5).all()
    mass=groups.T@(wt*weights*T.sum(1));mass/=mass.sum()
    info=dict(n=len(train),effective_mass=tot,iter=max(a,b,step),down=np.mean(weights<1-1.e-9),jan_weight=np.min(weights[train.jan]) if train.jan.any() else np.nan,
        **{'mass_'+m:z for m,z in zip(MARKETS,mass)})
    return np.column_stack([frac,dd,prob,pred]),info
def apply_rule(f,rule,i,remove=False,verify=False):
    real=f.alt.eq('real')
    tr=f[(f.mi<i-1)&(real|f.alt.eq(rule))&(~f.jan if remove else True)]
    obs=f[real&f.mi.eq(i)].sort_values('market')
    assert len(obs)==3 and tr.end.max()<obs.date.min() and (obs.cutoff<obs.date).all() and tr.mi.max()==i-2
    if rule=='XO':
        v=[]
        for m in MARKETS:
            cols=FEAT+(REG[-1:] if m=='USA' else REG[:-1])
            z,info=fit(tr,obs[obs.market==m],rule,cols,verify);v.extend(z)
        v=np.asarray(v)
    else:v,info=fit(tr,obs,rule,FEAT+(REG if rule in ['X','KX'] else []),verify)
    return obs,v,dict(train_end=tr.end.max(),**info)
def fit_job(job):
    rule,remove=job;f=frame();rows=[]
    for i in range(24,82):
        obs,v,info=apply_rule(f,rule,i,remove,True)
        if i in (24,26,40,54,60,81):
            _,check,_=apply_rule(f[f.mi<=i],rule,i,remove)
            np.testing.assert_allclose(check,v,atol=1.e-12,rtol=0)
        for o,(w,d,p,a,b) in zip(obs.itertuples(),v):
            loss=max(o.D,0)**2*(1-2*w)**2+min(o.D,0)**2*(2*w)**2
            rows.append(dict(rule=rule,remove=remove,market=o.market,month=o.month,date=o.date,cutoff=o.cutoff,fav=o.fav,other=o.other,
                w=w,loss=loss,D=o.D,net=o.diff,pred_net=d,event=o.event,pred_event=p,mse=(o.diff-d)**2,brier=(o.event-p)**2,
                a=a,b=b,zero=w==0,cap=w==.5,**info))
    return rows
def train_all():
    with ProcessPoolExecutor(7) as pool:
        out=list(pool.map(fit_job,product(MODELS,[False,True])))
    rows=pd.DataFrame(sum(out,[]));write40(rows,'forecasts')
    z=rows.query("not remove and rule=='C'").set_index(['month','market'])
    u=get('pred').set_index(['month','market']).loc[z.index]
    for v,r in [('w','w_pooled'),('pred_net','pooled_diff'),('pred_event','pooled_event')]:
        assert np.max(abs(z[v]-u[r]))<1e-10
    print(rows[~rows.remove].groupby(['rule','market'])[['w','loss','mse','brier','zero','mass_EU']].mean().round(7))
    print(rows.groupby('rule').iter.max())
if __name__=='__main__':train_all()
