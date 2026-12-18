from learn import *
def fixtures():
    cases=[(1,-1.2,.03,-.05,.5,1.3,3,2),(2,-1,.07,-.04,.5,2,3,2),(1,0,.03,0,.8,1,4,1),(2.3,0,.07,0,.6,2.4,4,1),(1.6,.6,.05,.03,.5,2,3,2),(0,0,0,0,0,.3,2,2),(0,1.5,0,.05,0,.7,2,2),(0,0,0,0,0,1.5,2,2)]
    cases+=[(-z,-b,-r,-u,e,w,n,p) for z,b,r,u,e,w,p,n in cases[:5]]
    q=np.array(classify(*np.array(cases).T))
    assert q.diagonal().all() and not q[5,7] and not q[7,5] and q[0,1] and q[3,1]
    assert not (q[:5]&q[8:]).any()
def audit(m):
    d=inputs(m);day=d['day'];T=len(day);st=np.load(O/(m+'_states.npz'));tr=np.load(O/(m+'_trace.npz'));out=[]
    reg=pd.read_csv(O/(m+'_episodes.csv.gz'))
    valid=d['valid'];good=valid&(d['fam']>=0)
    assert not reg.duplicated(['ticker','first','tag']).any()
    assert reg.hit_days.sum()==sum(((d['mask'][good]&b)>0).sum() for b in bits)
    assert (reg.observed_until>=reg.last_hit).all()
    for bit,tag in zip(bits,tags):
        hit=(d['mask']&bit)>0
        v=good[2:]&good[1:-1]&good[:-2]&hit[2:]&~hit[1:-1]&~hit[:-2]
        assert v.sum()==len(reg[reg.verified&(reg.tag==tag)])
    for h in H:
        end,y,ok=target(d,h)
        trace=tr[str(h)]
        assert (np.diff(trace,axis=0)>=0).all()
        stop=T-end-1
        i,j=np.nonzero((d['risk'][:stop]>0)&ok[:stop])
        code=encode(d['ctx'][i,j])[-1]-offset[-1]
        ref=st['h%d_2026'%h]
        for k,bit in enumerate(bits):
            have=(d['risk'][i,j]&bit)>0
            x=np.bincount(code,weights=have,minlength=1350)
            z=np.bincount(code,weights=have&((y[i,j]&bit)>0),minlength=1350)
            assert np.array_equal(ref[offset[-1]:,k,0],x) and np.array_equal(ref[offset[-1]:,k,1],z)
        assert np.array_equal(ref[0],trace[-1])
        rng=np.random.default_rng(148);take=rng.choice(len(i),size=200,replace=False)
        for t,c in zip(i[take],j[take]):
            val=0
            for u in range(t+(6 if h==610 else 1),t+end+1):
                val|=int(d['mask'][u,c])&~int(d['mask'][u-1,c]|d['mask'][u-2,c])
            assert val==y[t,c]
        cut=np.flatnonzero(day<'2026')[-1]
        resumed=st['h%d_2025'%h].copy()
        for t in range(cut+1,T):update(resumed,d,y,ok,t-end-1)
        assert np.array_equal(resumed,ref)
        out.append([m,h,len(i),ref[0,:,0].sum(),ref[0,:,1].sum(),200,True,True])
    return out
if __name__=='__main__':
    fixtures()
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(audit,markets))
    save(pd.DataFrame(sum(r,[]),columns='m h rows labels positives checked_targets batch_equal resumed_equal'.split()),'audit')
