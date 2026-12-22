from stima import *
def verify():
    ref=np.load(tmp/'input.npz')
    L,W,A,P,when,G,phase,groups=[ref[i] for i in ('L','W','A','P','when','G','phase','groups')]
    base=np.load('tmp03/stime.npz')
    rng=np.random.default_rng(20261222)
    checks=[]
    for u in test:
        k=ix[u];prev=ix[u-1]
        cc=c[:k+1].copy();ss=spy[:k+1].copy()
        cc[-1]*=rng.uniform(.1,2.1,n);ss[-1]*=.1234
        # Il giorno del piano è esplicitamente indisponibile per tutti gli input.
        current=calendar(dates[:k+1])
        np.testing.assert_array_equal(current,ix[:u+1])
        pack,seq=step(cc[:-1],ss[:-1],dates[:k],k,prev,P[u-1])
        for x,y in zip(pack[:7],[base['B'][u],base['S'][u],L[u,:,30:],W[u],A[u],P[u],G[u]]):
            np.testing.assert_array_equal(x,y)
        ii=np.flatnonzero(when[:,0]==u)
        assert len(seq)==len(ii)
        for t,(q,p,g) in zip(ii,seq):
            assert q==when[t,1] and prev-1<q<k-1
            np.testing.assert_array_equal(g,groups[t])
            np.testing.assert_array_equal(p,phase[t])
            assert len(np.unique(g))==40 and p.min()>=0 and p.max()<=7
            # Ricostruzione esplicita per campione degli stati di cluster
            for z in range(0,n,97):
                peers=np.flatnonzero((g==g[z])&(np.arange(n)!=z))
                def ret(h,lag=0):
                    if not len(peers):return 0.
                    return (cc[q-lag,peers]/cc[q-lag-h,peers]-1).mean()
                v,l,tr,old,last=ret(5),ret(21),ret(63),ret(5,5),ret(21,5)
                if l>=0:
                    val=4 if v<0 else 1 if last<=0 or tr<=0 else 2 if v>old else 3
                else:
                    val=0 if v>0 else 5 if last>=0 or tr>=0 else 6 if v<old else 7
                assert val==p[z,1]
        checks.append(dict(plan=dates[k],last_close=dates[k-1],weeks=len(ii),signal_ok=True,weekly_ok=True,
              last_target=dates[max(ix[ix+21<k]+21)],later_labels_used=0))
    save(checks,'controlli')
    print('OK',len(checks),sum(x['weeks'] for x in checks),flush=True)
    repeated=[]
    for mode in modes:
        a=np.load(tmp/(mode+'.npz'))
        X=features(L,W,A,mode)
        for t,u in enumerate(test):
            k=ix[u]
            pp=softmax(X[u]@a['coef'][t],axis=1)
            np.testing.assert_allclose(pp,a['prob'][t],rtol=0,atol=1e-12)
            if t not in [0,18,24,33]:continue
            # Tutti i prezzi di apertura odierni e futuri sono assenti.
            op=o[:k].copy()
            current=calendar(dates[:k+1])
            xx=features(L[:u+1],W[:u+1],A[:u+1],mode)
            init=a['coef'][t-1] if t else None
            _,p,mu,valid,_=train(xx,k,current,op,init)
            np.testing.assert_allclose(p,pp,rtol=0,atol=1e-11)
            np.testing.assert_array_equal(np.lexsort((names,-(p@mu))),a['rank'][t])
            repeated.append(dict(model=mode,plan=dates[k],max_diff=abs(p-pp).max(),ranking_ok=True,last_known=dates[valid[-1]+21]))
        print('OK',mode,len(repeated),flush=True)
    save(repeated,'ristime')
    logs=pd.read_csv(out/'tempi.csv')
    assert len(logs)==170 and (logs.last_end<logs.decision).all() and (logs.known<logs.decision).all()
if __name__=='__main__':verify()
