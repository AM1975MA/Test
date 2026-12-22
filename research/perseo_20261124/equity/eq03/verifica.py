from modello import *
q=dict(np.load(tmp/'stime.npz'))
coef=np.load(tmp/'coefficienti.npz')
logs=pd.read_csv(out/'tempi.csv',parse_dates=['decision','known','last_target'])
assert (logs.known<logs.decision).all() and (logs.last_target<logs.decision).all()
assert (logs.months>=12).all()
assert np.isfinite(q['pred'][:,test]).all()
assert (q['pred'][:,test]>0).all()
assert np.all(np.diff(q['means'][test],axis=1)>0)
for ii in range(len(ix)):
    assert np.unique(q['G'][ii]).size==40
    assert np.all(q['S'][ii,:,2]==q['S'][ii,0,2])
    z=ix[ii]
    for j1 in range(0,n,37):
        subset=np.flatnonzero(q['G'][ii]==q['G'][ii,j1])
        subset=subset[subset!=j1]
        assert len(subset)==q['N'][ii,j1]
        peers=[(c[z-1,subset]/c[z-1-t,subset]-1).mean() if len(subset) else 0 for t in (21,63)]
        assert sign(*peers)==q['S'][ii,j1,1]
# Verifica su tutte le date di test: input troncati e ultima seduta alterata.
checks=[]
for u in test:
    k=ix[u]
    cc=c[:k+1].copy()
    ss=spy[:k+1].copy()
    cc[-1]*=np.random.default_rng(k).uniform(.05,3,n)
    ss[-1]*=3
    for v,new in zip(('B','S','G','N'),info(cc,ss,k)):
        np.testing.assert_array_equal(new,q[v][u])
    past=ix+21<k
    oo=o[:k]
    ret=oo[ix[past]+21]/oo[ix[past]]-1
    lab=bins(ret)
    np.testing.assert_array_equal(ret,q['Y'][past])
    freq=np.bincount(lab.ravel(),minlength=7)/lab.size
    np.testing.assert_allclose(freq,q['freq'][u])
    mm=np.array([np.clip(ret[lab==l],-1,1).mean() for l in range(7)])
    np.testing.assert_allclose(mm,q['means'][u])
    # Ricalcolo per ticker del vantaggio Brier con esiti risolti.
    acc=np.zeros(n)
    num=np.zeros(n)
    for t in np.flatnonzero(past):
        if not np.isfinite(q['pred'][0,t,0,0]):continue
        L=lab[t]
        ph=score(q['pred'][0,t])
        bh=q['freq'][t,4:].sum()/(1-q['freq'][t,3])
        acc+=(L!=3)*(((L>3)-bh)**2-((L>3)-ph)**2)
        num+=L!=3
    np.testing.assert_allclose(acc/(12+num)*100,q['H'][u,:,0],atol=1e-12)
    checks.append(dict(date=dates[k],last_signal=dates[k-1],last_end=dates[ix[past][-1]+21],months=past.sum(),
        min_peers=q['N'][u].min(),isolated=(q['N'][u]==0).sum(),history_ok=True,changed_bar_ok=True))
save(checks,'controlli')
recheck=[]
for mi,mode in enumerate(modes):
    D=design(q['B'],q['S'],q['H'],mode)
    for u in test:
        stored=coef[mode+'_'+str(u)]
        pred=softmax(D[u]@stored,axis=1)
        np.testing.assert_allclose(pred,q['pred'][mi,u],atol=1e-12)
        if u not in test[[0,18,24,33]]:continue
        k=ix[u]
        past=ix+21<k
        obs=o[:k]
        y=obs[ix[past]+21]/obs[ix[past]]-1
        Y=np.eye(7)[bins(y)]
        prev=mode+'_'+str(u-1)
        start=coef[prev] if prev in coef.files else None
        w,err=model(D[past].reshape(len(y)*n,-1),Y.reshape(len(y)*n,7),start)
        rep=softmax(D[u]@w,axis=1)
        np.testing.assert_allclose(pred,rep,rtol=0,atol=1e-11)
        recheck.append(dict(model=mode,decision=dates[k],max_abs_diff=abs(pred-rep).max(),derivative=err))
    print(mode,flush=True)
save(recheck,'ristime')
print('OK',len(checks),len(recheck))
