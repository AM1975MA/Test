"""One monthly decision, without knowing the date of the next reset."""
from base import *
from concurrent.futures import ProcessPoolExecutor
from estimate import fit, REL

def predict(i,f,z,replicas=500,single_market=None):
    test=f.loc[f.mi==i].sort_values('market').reset_index(drop=True)
    expected=sorted(M) if single_market is None else [single_market]
    assert list(test.market)==expected and test.month.nunique()==1
    date=test.month.iloc[0]+'-01'
    assert test.complete.all() and (test.known<test.date).all() and (test.cutoff<test.date).all()
    assert test[REL].notna().all().all()
    mature=z[(z.mi<i-1)&(z.end<date)].sort_values(['mi','market'])
    use=mature.loc[mature.common,K+['first','rest','total','days','end']]
    past=f[f.mi<i-1].merge(use,on=K,validate='one_to_one').sort_values(['mi','market'])
    assert (past.end<date).all() and past.mi.max()<=i-2 and past[REL].notna().all().all()
    assert (past.cutoff<past.date).all() and (past.known<past.date).all()
    assert np.isfinite(past[['first','rest','total']]).all().all()
    # Only mature months enter the bootstrap. Preserve simultaneous market outcomes.
    months,inv=np.unique(past.mi,return_inverse=True)
    n=len(months)
    w=np.zeros((replicas+1,n))
    ix=blocks(np.random.default_rng([671216,i]),n,6,replicas)
    np.add.at(w,(np.arange(1,replicas+1)[:,None],ix),1.)
    w[0]=1.
    counts=w[:,inv]
    def estimate(k,mask,rows):
        sub=past.loc[mask]
        train=sub.assign(gap=sub[k],win=old.score(sub[k]))
        return fit(train,test,REL,counts[rows][:,mask])[:2]
    all_obs=np.ones(len(past),bool)
    all_rows=np.ones(len(w),bool)
    p,direct=estimate('total',all_obs,all_rows)
    _,early=estimate('first',all_obs,all_rows)
    long=past.days.to_numpy()>5
    support=np.stack([counts[:,long&(past.market==m).to_numpy()].sum(1) for m in M],axis=1)
    ok=support.min(1)>0
    assert ok[0]
    cond=np.empty_like(direct)
    cond[ok]=estimate('rest',long,ok)[1]
    if (~ok).any():cond[~ok]=estimate('rest',all_obs,~ok)[1]
    out=[]
    for j,r in enumerate(test.itertuples()):
        m=r.market
        hist=mature.loc[mature.market==m].tail(12)
        survival=(1+(hist.days>5).sum())/(2+len(hist))
        late=cond[:,j]*np.where(ok,survival,1.)
        total=early[:,j]+late
        local=past[past.market==m]
        joint=lambda a:int(((a[1:]>0)&(p[1:,j]>.5)).sum())
        active=lambda a:bool(a[0]>0 and p[0,j]>.5 and joint(a)>=375)
        row=dict(market=m,mi=i,month=r.month,date=r.date,known=r.known,cutoff=r.cutoff,A=r.fav,B=r.other,
            n=len(past),n_late=int(long.sum()),n_local=len(local),n_recent=len(hist),recent_long=int((hist.days>5).sum()),
            last_end=mature.end.max(),last_month=past.month.max(),fallback=int((~ok).sum()),
            survival=survival,p=p[0,j],direct=direct[0,j],early=early[0,j],conditional=cond[0,j],
            late=late[0],gain=total[0],uncut=early[0,j]+cond[0,j],local=local.total.mean(),
            local_early=local['first'].mean(),local_late=local.rest.mean(),joint_direct=joint(direct[:,j]),
            joint=joint(total),DUE=active(total),NETTO=active(direct[:,j]))
        if replicas:
            for name,a in [('early',early[:,j]),('late',late),('gain',total)]:
                row[name+'_05'],row[name+'_95']=np.quantile(a[1:],[.05,.95])
        out.append(row)
    return pd.DataFrame(out)

def origin(i):
    f=get('signals',64)
    z=get('segments')
    pred=predict(i,f,z)
    # Physically remove all later signals and unmatured labels.
    check=predict(i,f[f.mi<=i],z[(z.mi<i-1)&(z.end<pred.month.iloc[0]+'-01')])
    pd.testing.assert_frame_equal(pred,check,check_exact=True)
    ref=get('predictions',67).query("model=='NETTO' and mi==@i").sort_values('market')
    assert np.array_equal(pred[K],ref[K]) and np.array_equal(pred.NETTO,ref.active)
    np.testing.assert_allclose(pred.p,ref.p,rtol=0,atol=1.e-12)
    np.testing.assert_allclose(pred.direct,ref.gain,rtol=0,atol=1.e-12)
    assert np.array_equal(pred.joint_direct,ref.joint)
    return pred

if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        out=pd.concat(pool.map(origin,range(24,82)),ignore_index=True)
    assert len(out)==174 and not out.isna().any().any()
    save(out,'forecast')
    print('174 forecasts, exact prefix checks, verified ET68 controls')
