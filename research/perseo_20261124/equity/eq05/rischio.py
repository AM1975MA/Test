from origine import *
levels=np.array([.25,0.,0.,.25,.60,.85,1.,.45])
models=['EQ02','A','B','C','D','A_m','B_m','C_m','D_m']
def signals(ph,monthly):
    y=levels[ph]
    q=.7**np.arange(len(ph)-1,-1,-1)
    sc=y[-1] if monthly else np.average(y,axis=0,weights=q)
    flag=((ph[-3:]>=4)&(ph[-3:]<=6)).sum(axis=2)>=2
    confirmed=flag.sum(axis=0)>=2
    return sc,sc@np.array([.5,.35,.15]),confirmed
def choice(pair,order,cid,mode,signal):
    s,r,confirmed=signal
    p=pair.copy()
    w=np.full(2,.5)
    if mode=='A':
        ranked=np.r_[p,order[(order!=p[0])&(order!=p[1])]]
        points=np.round(np.arange(len(ranked))+8*r[ranked],12)
        adjusted=ranked[np.argsort(points,kind='stable')]
        a=adjusted[0]
        if set(adjusted[:2])!=set(pair):
            b=next(j for j in adjusted[1:] if cid[j]!=cid[a])
            p[:]=[a,b]
    if mode=='B':
        w*=1-.75*r[p]
    if mode=='C':
        unit=np.rint(r*1e12).astype(np.int64)
        eligible=[i for i in [0,1] if confirmed[p[i]] and unit[p[i]]>=450000000000]
        if eligible:
            z=max(eligible,key=lambda i:unit[p[i]])
            for j in order:
                if j not in p and cid[j]!=cid[p[1-z]] and unit[p[z]]-unit[j]>=200000000000:
                    p[z]=j
                    break
    if mode=='D':
        w*=1-.75*(.5*s[p,2].mean()+.5*s[p,1].mean())
    assert p[0]!=p[1] and np.all(w>0) and w.sum()<=1
    return p,w
def run():
    # Calcolo dei segnali per le 34 decisioni senza mai passare a step dati dal giorno del piano.
    hist=np.load('tmp04/input.npz')
    H,P,when,G=hist['phase'],hist['P'],hist['when'],hist['groups']
    got=[];paths=[];time=[]
    for u in range(test[0]-2,test[-1]+1):
        k=ix[u]
        obs,route=step(c[:k],spy[:k],dates[:k],k,ix[u-1],P[u-1])
        np.testing.assert_array_equal(obs[5],P[u])
        got.append(obs[5])
        if u<test[0]:continue
        valid=np.flatnonzero(when[:,0]==u)
        assert len(valid)==len(route)
        for t,(j,p,g) in zip(valid,route):
            assert ix[u-1]-1<j<k-1 and when[t,1]==j
            np.testing.assert_array_equal(p,H[t])
            np.testing.assert_array_equal(g,G[t])
        tape=np.stack([z[1] for z in route]+[obs[5]])
        paths.append((tape,np.stack(got[-3:])))
        time.append(dict(plan=dates[k],known=dates[k-1],weeks=len(route),
            weekly_closes=' '.join(str(dates[j].date()) for j,_,_ in route),weekly_match=True,month_match=True))
    assert sum(x['weeks'] for x in time)==142
    save(time,'letture')
    print('OK 142 letture e 34 piani',flush=True)
    ref=np.load(tmp/'base.npz')
    p0,mask,ranks,cid=[ref[f] for f in ('pairs','mask','rank','cid')]
    weights=np.zeros((len(models),21,34,2));picks=np.zeros_like(weights,dtype=int)
    tape_log=[];records=[];signals_all=[]
    for t,(week,monthly) in enumerate(paths):
        scores=[signals(week,False),signals(monthly,True)]
        k=plans[t]
        signals_all.append(np.stack([np.column_stack([s,r,z]) for s,r,z in scores]))
        for rep in range(21):
            p=p0[rep,t]
            order=ranks[t][mask[rep,ranks[t]]]
            assert len(order)==mask[rep].sum() and mask[rep,p].all()
            for h,name in enumerate(models):
                signal=scores[int(name.endswith('_m'))]
                q,w=choice(p,order,cid[t],name[0],signal)
                assert mask[rep,q].all()
                if name[0] in 'EBD':np.testing.assert_array_equal(q,p)
                if name[0]=='C':assert len(set(q)-set(p))<=1
                picks[h,rep,t]=q
                weights[h,rep,t]=w
                if rep==0:
                    s,r,z=signal
                    records.append(dict(model=name,plan=dates[k],a=names[q[0]],b=names[q[1]],wa=w[0],wb=w[1],
                        cash=1-w.sum(),risk_a=r[q[0]],risk_b=r[q[1]],changes=len(set(q)-set(p))))
        for j in p0[0,t]:
            s,r,z=scores[0]
            tape_log.append(dict(plan=dates[k],ticker=names[j],rT=s[j,0],rC=s[j,1],rM=s[j,2],risk=r[j],confirm=z[j],
                eligible_C=z[j] and round(r[j],12)>=.45,**{tag:'-'.join(str(1+v) for v in week[:-1,j,l])+'>'+str(week[-1,j,l]+1)
                for l,tag in enumerate('TCM')}))
    save(tape_log,'memoria');save(records,'decisioni')
    np.savez_compressed(tmp/'plans.npz',picks=picks,weights=weights,risk=signals_all,models=models,names=names,plans=plans)
    print('OK',picks.shape)
if __name__=='__main__':run()
