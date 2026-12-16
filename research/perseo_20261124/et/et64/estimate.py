"""Expanding-origin estimates for ET64 and block refits for ET65."""
from shared import *
from scipy.special import expit
from concurrent.futures import ProcessPoolExecutor
BASE=['preference','r21','r63','vol','rise','ratio','peak']
REL=BASE+['continuity']
REG=REL+['regime','interaction']
def fit(train,test,cols,counts,loo=False):
    # counts: one weight per training row, repeated months share their multiplicity
    k=len(counts)
    h=np.eye(3)[[M.index(m) for m in train.market]]
    ht=np.eye(3)[[M.index(m) for m in test.market]]
    w=counts/(3*((counts@h)@h.T))
    np.testing.assert_allclose(w@h,1/3,atol=1e-14)
    x=train[cols].values; xt=test[cols].values
    good=np.isfinite(x);z=np.nan_to_num(x)
    mu=(w@z)/(w@good)
    dev=np.where(good,z-mu[:,None,:],0.)
    sigma=np.sqrt((w[:,None,:]@(dev*dev))[:,0,:])
    sigma=np.where(sigma<1e-10,1.,sigma)
    def design(v,hv):
        u=(v-mu[:,None,:])/sigma[:,None,:]
        return np.concatenate([np.broadcast_to(hv,(k,)+hv.shape),np.clip(np.nan_to_num(u),-3.,3.)],axis=2)
    a=design(x,h);b=design(xt,ht)
    at=a.swapaxes(1,2)
    penalty=np.diag([.1]*3+[1.]*len(cols))
    y=train.gap.values
    rms=np.sqrt((counts*(y*y))@h/(counts@h))
    assert rms.min()>0
    scaled=np.clip(y/(rms@h.T),-3,3)
    v=np.stack([scaled,abs(scaled)],axis=2)
    coef=np.linalg.solve(at@(w[:,:,None]*a)+penalty,at@(w[:,:,None]*v))
    pred=(b@coef)*(rms@ht.T)[:,:,None]
    beta=np.zeros((k,a.shape[-1],1))
    for step in range(25):
        p=expit((a@beta)[:,:,0])
        g=at@(w*(p-train.win.values))[:,:,None]+.25*penalty@beta
        if abs(g).max()<2e-12:break
        q=at@((w*p*(1-p))[:,:,None]*a)+.25*penalty
        beta-=np.linalg.solve(q,g)
    else:raise ArithmeticError('logit did not converge')
    prob=expit((b@beta)[:,:,0])
    residual=None
    if loo:
        # Each origin omits the entire month across all three markets.
        loc=np.where(counts==0)
        assert np.array_equal(loc[1],np.arange(len(train)))
        estimated=(a[loc]*coef[loc[0],:,0]).sum(1)*(rms[loc[0]]*h).sum(1)
        residual=y-estimated
    return prob,pred[:,:,0],pred[:,:,1],residual
def origin(i):
    f=get('signals')
    lab=get('labels')
    assert f[['market','mi']].equals(lab[['market','mi']])
    test=f.loc[f.mi==i].reset_index(drop=True)
    cutoff=test.month.iloc[0]+'-01'
    eligible=(lab.mi<i-1)&(lab.end<cutoff)&lab.available
    train=f[eligible].join(lab.loc[eligible,['gap','win','end']]).reset_index(drop=True)
    assert train.end.max()<cutoff and train.mi.max()==i-2 and len(train)==3*(i-1)-2
    assert (test.cutoff<test.date).all() and (test.known<test.date).all()
    n=i-1
    mi=train.mi.values
    assert np.array_equal(np.unique(mi),np.arange(n))
    omit=(mi!=np.arange(n)[:,None]).astype(float)
    one=np.ones((1,len(train)))
    rng=np.random.default_rng([SEED,i])
    index=blocks(rng,n,6,500)
    mult=np.zeros((500,n))
    np.add.at(mult,(np.arange(500)[:,None],index),1.)
    rec=[];fitted={};diag=[]
    for rule,cols in [('BASE',BASE),('REL',REL),('REG',REG)]:
        prob,margin,amp,_=fit(train,test,cols,one)
        po,ma,_,e=fit(train,test,cols,omit,True)
        fitted[rule]=prob[0],margin[0]
        if rule=='REL':
            bp,bm,_,_=fit(train,test,cols,mult[:,mi])
        for j,r in enumerate(test.itertuples()):
            m=r.market
            mask=train.market.eq(m)
            past=train[mask];ps=prob[0,j];ms=margin[0,j];direction=np.sign(ps-.5)
            low,high=ms+np.quantile(e[mask],[.1,.9])
            rec.append(dict(mi=i,month=r.month,market=m,date=r.date,cutoff=r.cutoff,model=rule,n=len(train),
                n_local=len(past),last_fit_month=train.month.max(),last_end=train.end.max(),p=ps,gap_hat=ms,
                abs_hat=amp[0,j],lo=low,hi=high,p_ref=(1+past.win.sum())/(2+len(past)),abs_ref=past.gap.abs().mean(),
                loo_flip=(np.sign(po[:,j]-.5)!=direction).mean(),loo_dp=abs(po[:,j]-ps).max(),
                loo_dm=abs(ma[:,j]-ms).max(),loo_gap_flip=(np.sign(ma[:,j])!=np.sign(ms)).mean()))
            if rule=='REL':
                agree=(np.sign(bp[:,j]-.5)==direction)
                sign_margin=(np.sign(bm[:,j])==np.sign(ms))
                pass_margin=(bm[:,j]*direction>.60)
                same=agree&pass_margin
                diag.append(dict(mi=i,market=m,month=r.month,dir_confirm=agree.mean(),sign_confirm=sign_margin.mean(),
                    above_threshold=pass_margin.mean(),joint=same.mean(),p05=np.quantile(bp[:,j],.05),p95=np.quantile(bp[:,j],.95),
                    m05=np.quantile(bm[:,j],.05),m95=np.quantile(bm[:,j],.95),
                    loo_joint=((np.sign(po[:,j]-.5)==direction)&(ma[:,j]*direction>.6)).mean()))
    decisions=[]
    for j,r in enumerate(test.itertuples()):
        p,d=fitted['REL'][0][j],fitted['REL'][1][j]
        direct=np.sign(p-.5)
        mar=direct if direct*d>.6 else 0
        stable=mar if diag[j]['joint']>=.75 else 0
        rules=dict(DIRETTO=direct,MARGINE=mar,STABILE=stable,BASE=np.sign(fitted['BASE'][0][j]-.5),
                   REG=np.sign(fitted['REG'][0][j]-.5),MOM63=np.sign(r.r63),FAVORITO=1)
        if not r.complete:rules=dict.fromkeys(rules,0)
        decisions.append(dict(mi=i,market=r.market,month=r.month,date=r.date,fav=r.fav,other=r.other,
                              **rules,p=p,gap_hat=d,joint=diag[j]['joint'],weight_A=.5+.25*rules['STABILE']))
    return rec,diag,decisions
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        out=list(pool.map(origin,range(24,82)))
    for group,k in zip(zip(*out),['forecasts','stability','directions']):
        z=pd.DataFrame(sum(group,[]))
        assert not z.isna().any().any()
        print(k,len(z));save(z,k)
