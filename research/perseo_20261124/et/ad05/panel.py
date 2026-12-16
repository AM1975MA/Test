"""Exact branches from the same pre-order ledger state. No repeated trading through past months."""
from shared import *
import inspect,copy
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp

# Keep all ET28 trading logic. Checkpoint only variables that survive across loop iterations.
FIELDS=('units,au,bu,su,free,at,cd,force_target,lock_until,pending_reentry,tar,executed,'
        'previous_proposal,last_cohort,executed_f,executed_aw,last_i,last_j,last_sig,remaining,'
        'last_proposal_vector,wait_remaining,controller')
def snapshot(state):
    ctrl=state[-1]
    return copy.deepcopy(state,{id(ctrl.x):ctrl.x})
def instrument(src):
    needle='    for k in range(D):'
    assert src.count(needle)==1
    patch=f"""    begin,finish,back,keep,store=q['_branch']
    if back is not None:
        {FIELDS}=snapshot(back)
    for k in range(begin,finish+1):
        if k in keep:store[k]=snapshot(({FIELDS}))"""
    src=src.replace(needle,patch).replace('if k==D-1:', 'if k==finish:')
    assert 'if k==finish:' in src
    return src
def make_engine():
    code=inspect.getsource(C.generate)
    key='    ctx=dict(engine23.simulate.__globals__,budget=budget)'
    assert code.count(key)==1
    code=code.replace(key,'    src=instrument(src)\n'+key[:-1]+',snapshot=snapshot)')
    d=dict(C.generate.__globals__,snapshot=snapshot,instrument=instrument)
    exec(code,d)
    return d['generate']()
fast=make_engine()
def branch(c,targets,start,end,back=None,keep=()):
    q=c.q.copy()
    store={}
    q.update(_branch=(start,end,back,keep,store),_u93_distance=c.dist,_u93_entry=False,_reentry_controller=c.ctrl)
    b=dict(initial=10000.,ticket=1.,impact=.0015,variable=False,rate=None,whole=False,delay_new=False)
    book=fast(q,q['events'],policy='IMMEDIATE',risk_on=True,fee=0.,fast_stop=True,ordinary_alarm=False,
        lock_days=3,exposure_timing="PREVIOUS",stop_timing="PREVIOUS",broker=b,
        stop_friction=0,event_log=[],broker_log=[],selection_hook=lambda h,*args:targets[h].copy())
    return book['ledger'][start:end+1,0].copy()*1e4,store

def features(w):
    # w ends at the observed opening. No horizon length or execution price.
    return dict(balance=w[-1]-1,negative=min(0.,w[-1]-1),age=len(w)-1,
        draw=w[-1]/max(w)-1,lift=w[-1]/min(w)-1,since=len(w)-1-int(np.argmin(w)),
        r1=w[-1]/w[-2]-1,r3=w[-1]/w[-4]-1,rv=np.std(np.diff(np.log(w)),ddof=1))
def task(arg):
    m,i=arg
    c=C.load(m)
    s,e=c.bound[i:i+2]
    base=c.original
    cut=c.cut
    ini=c.states[s]
    sol,_=branch(c,c.solo,s,e,ini)
    small,states=branch(c,cut,s,e,ini,range(s+5,e))
    v=sol/sol[0]
    ref=c.unit.nav
    old=keys('early_inputs',m).iloc[i]
    ep=keys('episodes',m).iloc[i]
    sig=keys('signals',m).iloc[i]
    assert sig.known<sig.date and sig.cutoff<sig.date and str(c.days[s].date())==sig.date
    errs=[v[4]-1-old.current,1-min(v[:5])-old.observed_depth,v[-1]-1-ep.Solo_return,
          1-min(v)-ep.Solo_depth,small[-1]/small[0]-1-ep.Cut_return,1-min(small)/small[0]-ep.Cut_depth]
    assert max(map(abs,errs))<1e-9,(m,i,errs)
    x=[];y=[];checks=[]
    for t in range(s+4,e):
        u=t+1
        z=min(u+5,e)
        j=u-s
        if u==e:
            y.append(dict(span=0))
        else:
            a,_=branch(c,cut,u,z,c.states[u])
            b,_=branch(c,base,u,z,states[u])
            assert abs(a[0]-ref[u])+abs(b[0]-small[j])<1e-7
            va=(a[-1]-ref[z])/a[0]
            vb=(b[-1]-small[z-s])/b[0]
            path=v[j:z-s+1]
            r=path/path[0]-1
            hit=np.flatnonzero(path>=1.)
            y.append(dict(span=z-u,mature=c.days[z],at_u=path[0]-1,touch=int(r.min()<=-.02),
                   persist=int(r.min()<=-.02 and r[-1]<0),depth=-r.min(),rise=r.max(),finish=r[-1],
                   recover=int(len(hit)>0),speed=hit[0] if len(hit) else np.nan,cut=va,back=vb))
            if i%12==0 and t==s+4:
                for kind,ledger in [('cut',a),('back',b)]:
                    target=base[:z+1].copy()
                    if kind=='cut':target[u:z]=cut[u:z]
                    else:target[s:u]=cut[s:u]
                    cc=C.trim(c,z)
                    fresh=C.simulate(cc,target,cc.dist)
                    err=max(abs(fresh.nav[u:]-ledger))
                    assert err<1e-6,(m,i,kind,err)
                    checks.append(dict(market=m,month=MONTH[i],side=kind,nav_error=err))
        x.append(dict(market=m,month=MONTH[i],t=t,date=c.days[t],start=c.days[s],lnvol=sig.lnvol,**features(v[:t-s+1])))
        assert all(abs(a-b)<1.e-10 for a,b in zip(features(sol[:t-s+1]/sol[0]).values(),features(v[:t-s+1]).values()))
    return x,y,checks,dict(market=m,month=MONTH[i],max_ad04_diff=max(map(abs,errs)),revisions=ep.role_changes)

def main():
    parity=[]
    for m in M:
        c=C.load(m)
        parity.extend(C.common(m))
        c.ctrl=C.reentry.Controller('SHOCK_DEPTH',C.reentry.Inputs(c.q,c.bm),0)
        c.cut=reduced(c)
        c.solo=C.target(c,np.zeros(len(MONTH)))
        v,c.states=branch(c,c.original,0,c.n-1,keep=range(c.n-1))
        assert np.max(abs(v-c.unit.nav))<1e-7
    save(parity,'original_check')
    checks=[];logs=[]
    with ProcessPoolExecutor(5,mp_context=mp.get_context('fork')) as pool:
        for m in M:
            xx=[];yy=[]
            for x,y,ch,l in pool.map(task,[(m,i) for i in range(len(MONTH))]):
                xx.extend(x);yy.extend(y);checks.extend(ch);logs.append(l)
            x=pd.DataFrame(xx);y=pd.DataFrame(yy)
            assert x.notna().all().all() and len(x)==len(y)
            save(x,'features_'+m+'.csv.gz')
            save(pd.concat([x[['market','month','t']],y],axis=1),'outcomes_'+m+'.csv.gz')
            print(m,len(x),flush=True)
    save(checks,'branch_check')
    save(logs,'shadow_check')
if __name__=='__main__':main()
