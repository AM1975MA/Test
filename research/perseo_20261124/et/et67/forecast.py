"""ET68. Vary only the response passed to the frozen ET64 REL estimator."""
from tools67 import *
from concurrent.futures import ProcessPoolExecutor
def origin(i):
    f=prior('signals')
    test=f.query('mi==@i').sort_values('market').reset_index(drop=True)
    date=test.month.iloc[0]+'-01'
    # The outcome table is never merged into test.
    y=get('labels')
    past=y[(y.mi<i-1)&(y.end<date)&y.common]
    past=f.merge(past[['mi','market','end']+MODELS],on=['mi','market'],validate='one_to_one').sort_values(['mi','market'])
    assert past.mi.max()==i-2 and past.end.max()<date and (test.known<test.date).all() and (test.cutoff<test.date).all()
    assert test.complete.all() and past[REL+MODELS].notna().all().all()
    n=i-1;mi=past.mi.values
    assert np.array_equal(np.unique(mi),np.arange(n))
    w=np.zeros((501,n))
    ix=blocks(np.random.default_rng([SEED,i]),n,6,500)
    np.add.at(w,(np.arange(1,501)[:,None],ix),1.)
    w[0]=1.
    counts=w[:,mi]
    rows=[];decisions=[]
    for model in MODELS:
        train=past.assign(gap=past[model],win=score(past[model]))
        probs,gains,_,_=fit(train,test,REL,counts)
        for j,r in enumerate(test.itertuples()):
            p=probs[0,j];g=gains[0,j]
            joint=((probs[1:,j]>.5)&(gains[1:,j]>0)).sum()
            direct=bool(p>.5 and g>0)
            local=past[past.market==r.market]
            previous=prior('forecasts').query("model=='REL' and mi==@i and market==@r.market").iloc[0]
            key=dict(market=r.market,month=r.month,mi=i,date=r.date)
            if model=='NETTO':
                decisions.append(dict(**key,A=r.fav,B=r.other,weight_B=1-r.preference,DIRETTO=direct,
                         p_old=1-previous.p,y_old=-(r.preference-.25)*previous.gap_hat,
                         p_local=(1+score(local.NETTO).sum())/(len(local)+2),y_local=local.NETTO.mean()))
            decisions[j][model]=direct and joint>=375
            rows.append(dict(**key,model=model,n=len(past),n_local=len(local),last_plan=past.month.max(),last_end=past.end.max(),
                       last_close=r.cutoff,known=r.known,p=p,p05=np.quantile(probs[1:,j],.05),p95=np.quantile(probs[1:,j],.95),
                       gain=g,g05=np.quantile(gains[1:,j],.05),g95=np.quantile(gains[1:,j],.95),joint=joint,active=decisions[j][model]))
    return rows,decisions
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        batches=list(pool.map(origin,range(24,82)))
    for k,g in zip(['predictions','decisions'],zip(*batches)):
        z=pd.DataFrame(sum(g,[]))
        assert not z.isna().any().any()
        print(k,len(z));save(z,k)
