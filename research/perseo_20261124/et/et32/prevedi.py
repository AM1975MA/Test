from base import *
L=len(POL)
def bundle():
    a=get('segnali').sort_values(['month','market'])
    e=get('episodi').sort_values(['month','market','j'])
    columns=sorted(M)
    assert len(a)==174 and len(e)==174*L and np.array_equal(e.rule.values.reshape(-1,L),np.tile(POL,(174,1)))
    assert np.array_equal(a[['market','month']].values,e.iloc[::L][['market','month']].values)
    X=a[PRED].to_numpy().reshape(58,3,-1)
    def ys(v):return e[v].values.reshape(58,3,L)
    r=ys('logret');h=ys('floor')
    raw=ys('raw_gap')[:,:,0]
    Y=np.concatenate([r-r[:,:,1:2],h-h[:,:,1:2],np.where(np.isfinite(raw),raw>0,np.nan)[:,:,None],(r[:,:,1]>r[:,:,0])[:,:,None].astype(float)],axis=2)
    return X,Y,columns,a
def fit(x,y,future):
    # Input B x months x markets x features. All target dates strictly precede test.
    B=x.shape[0]
    x=x.reshape(B,-1,x.shape[-1]);y=y.reshape(B,-1,y.shape[-1]);n=x.shape[1]
    nvalid=np.isfinite(y).all(axis=2)
    if not nvalid.all():
        bad=np.isnan(y).any(axis=(0,1))
        assert bad.sum()==1 and bad[-2]
        p,b=fit(x,np.nan_to_num(y),future)
        for i in range(B):
            mask=nvalid[i];pp,bb=fit(x[i:i+1,mask],y[i:i+1,mask],future)
            p[i,:,-2]=pp[0,:,-2];b[i,-2]=bb[0,-2]
        return p,b
    mean=x.mean(axis=1,keepdims=True)
    sd=x.std(axis=1,keepdims=True);sd[sd<1.e-10]=1.
    z=np.clip((x-mean)/sd,-3,3)
    v=np.clip((future[None,:,:]-mean)/sd,-3,3)
    zmean=z.mean(axis=1,keepdims=True)
    z-=zmean;v-=zmean
    yt=y.mean(axis=1,keepdims=True)
    zt=z.transpose(0,2,1)
    coeff=np.linalg.solve(zt@z+n*np.eye(z.shape[2]),zt@(y-yt))
    pred=yt+v@coeff
    pred[:,:,-2:]=np.clip(pred[:,:,-2:],.01,.99)
    return pred,yt[:,0]
def do_fit(i,X,Y):
    n=i-1
    rng=np.random.default_rng(np.random.SeedSequence([20261215,i]))
    block=(rng.integers(n,size=(499,(n+5)//6,1))+np.arange(6))%n
    ix=np.vstack([np.arange(n),block.reshape(499,-1)[:,:n]])
    assert ix.max()==i-2
    return fit(X[ix],Y[ix],X[i])
def pick(pre,lam=.5,gate=True,no3=False):
    score=pre[:,:L]+lam*pre[:,L:L*2]
    if no3:score=score[:,:-2]
    best=score.argmax(1)
    win=int(best[0]);margin=score[:,win]-score[:,0]
    share=float(np.mean(margin[1:]>1.e-12))
    action=win if not gate or share>=.75 else 0
    return action,win,share,margin[0],np.bincount(best[1:],minlength=L)/499.
def main():
    X,Y,markets,a=bundle();pout=[];all_choices=[];check=[]
    for i in range(24,58):
        pr,base=do_fit(i,X,Y)
        if i in (24,35,46,57):
            reduced,_=do_fit(i,X[:i+1],Y[:i-1])
            assert np.array_equal(reduced,pr)
            # independent ridge via augmented least squares
            x=X[:i-1].reshape(-1,X.shape[-1]);y=Y[:i-1].reshape(-1,Y.shape[-1]);d=x.shape[1]
            z=np.clip((x-x.mean(0))/x.std(0),-3,3)
            z0=np.clip((X[i]-x.mean(0))/x.std(0),-3,3)
            B=np.linalg.lstsq(np.vstack([z-z.mean(0),np.sqrt(len(x))*np.eye(d)]),np.vstack([np.nan_to_num(y-y.mean(0)),np.zeros((d,y.shape[1]))]),rcond=None)[0]
            direct=(z0-z.mean(0))@B+y.mean(0)
            direct[:,-2:]=np.clip(direct[:,-2:],.01,.99)
            err=np.nanmax(abs(direct-pr[0]))
            assert err<1.e-10
            check.append(dict(month=MOS[i],last=MOS[i-2],error=err))
        for j,m in enumerate(markets):
            info=a.iloc[i*3+j]
            t=a.iloc[:(i-1)*3]
            assert t.end.max()<info.date and info.cutoff<info.date
            row=dict(market=m,month=MOS[i],date=info.date,training_end=t.end.max(),cutoff=info.cutoff,training_months=i-1,fav=info.fav,other=info.other,third=info.third)
            y=Y[i,j];p=pr[:,j]
            for k,rule in enumerate(POL):
                pout.append(dict(**row,rule=rule,j=k,ret=p[0,k],min=p[0,L+k],ret_base=base[0,k],min_base=base[0,L+k],
                    ret_real=y[k],min_real=y[L+k],p_fav=p[0,-2],p_fav_base=base[0,-2],win_fav=y[-2],p_solo=p[0,-1],p_solo_base=base[0,-1],win_solo=y[-1]))
            for model,signals,lam,gate,no3 in [('Margine',p,.5,True,False),('Storico',base,.5,True,False),('Diretto',p,.5,False,False),
                 ('Due',p,.5,True,True),('Crescita',p,0,True,False),('Protezione',p,1,True,False),('MediaPesi',p,.5,False,False)]:
                action,best,support,edge,votes=pick(signals,lam,gate,no3)
                weights=votes@W if model=='MediaPesi' else W[action]
                realedge=(y[action]-y[0])+lam*(y[L+action]-y[L]) if model!='MediaPesi' else np.nan
                all_choices.append(dict(**row,model=model,proposed=POL[best],choice=POL[action] if model!='MediaPesi' else 'media',
                        support=support,edge=edge,real_edge=realedge,lambda_min=lam,
                        e14=weights[0],primary=weights[1],second=weights[2],extra=weights[3],top_vote=votes.max()))
    save(check,'controlli_fit');save(pout,'previsioni');save(all_choices,'scelte')
    print('previsioni',len(pout),'scelte',len(all_choices),flush=True)
if __name__=='__main__':main()
