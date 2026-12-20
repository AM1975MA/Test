"""Motore Q bloccato. Salvataggio dello stato prima dell'apertura e ripartenza per intervalli."""
import sys,types,copy
from functools import lru_cache
from base178 import *
sys.path.insert(0,'et173')
from accounts import c,controls,read as native,parity,e
STATE='units au bu su free at cd force_target lock_until pending_reentry tar executed previous_proposal last_cohort executed_f executed_aw last_i last_j last_sig remaining last_proposal_vector wait_remaining controller'.split()
def clone(state):
    u={k:(v.copy() if isinstance(v,np.ndarray) else v) for k,v in state.items()}
    y=u['controller']=copy.copy(state['controller'])
    for k,v in vars(y).items():
        if isinstance(v,np.ndarray):setattr(y,k,v.copy())
    return u
@lru_cache(maxsize=1)
def instrument():
    module=c.engines()[0];buf=[]
    def record(code,filename,mode):
        buf.append(code);return compile(code,filename,mode)
    builder=types.FunctionType(module.build_engine.__code__,dict(module.build_engine.__globals__,compile=record))
    builder(c.engine23.simulate);code,=buf
    def patch(a,b):
        nonlocal code
        assert code.count(a)==1,a
        code=code.replace(a,b)
    # Only the loop limits and the pre-open state differ for the short replays.
    init="    if q['_state'] is not None:\n"+''.join(f"        {v}=q['_state']['{v}']\n" for v in STATE)
    line='    for k in range(D):'
    snap="        if k in q['_observe']:\n            q['_observe'][k]=_clone(dict("+','.join(v+'='+v for v in STATE)+"))"
    patch(line,init+"    for k in range(q['_first'],D):\n"+snap)
    patch('        ledger[k,0]=val','        ledger[k,0]=val\n        if k==q["_cut"] and k<D-1:break')
    anchor="        targets[k]=tar\n        nat=int(q['alt'][0,k]) if risk_on else -1"
    patch(anchor,"        q['_before'][k]=f\n        f*=q['_factor'][k]\n"+anchor)
    env=dict(c.engine23.simulate.__globals__,_clone=clone)
    exec(compile(code,'<ET178 Q D2>','exec'),env)
    return env['simulate']
def load_market(m):
    ref=native('nav').query('market==@m')
    fills=native('eseguiti').query('market==@m')
    models,h=controls(m,ref);pk,t=models['UNICA']
    d=pk.days
    assert (pk.q['alt']<0).all() and (t>=-1.e-12).all() and d[-1]==pd.Timestamp(END)
    return models,h,ref,fills
def modify(pk,t,code):
    x=t.copy()
    for val,s in [(1,'d1'),(2,'d2')]:
        k=np.flatnonzero(code==val);j=pk.q[s][0,k]
        assert (j<x.shape[1]-2).all() and (j>=0).all()
        w=t[k,j]/2;x[k,j]-=w;x[k,-2]+=w
    assert np.allclose(x.sum(1),1.,atol=1.e-10) and x.min()>=-1.e-10
    return x
def start(pk,sc='base'):
    bps,lag,slip=c.CASES[sc]
    q=pk.q.copy()
    if lag:q,_=c.delayed(pk.q,np.zeros((len(pk.days),1)))
    q['_u93_entry']=False
    q['_reentry_controller']=c.src.policy.new_controller(c.engines()[0],pk,q,False,lag)
    return q
def run(pk,t,code,sc='base',snapshot=None,first=0,limit=None,observe=None,original=None,full=True):
    bps,lag,slip=c.CASES[sc]
    assert (not lag or full) and ((snapshot is None and first==0) or snapshot is not None)
    if lag:
        q,tape=c.delayed(pk.q,modify(pk,t,code))
        q['_u93_entry']=False
        q['_reentry_controller']=c.src.policy.new_controller(c.engines()[0],pk,q,False,lag)
        used=np.r_[0,code[:-1]];used[-1]=0
    else:
        q=original.copy() if original is not None else start(pk,sc)
        tape=modify(pk,t,code);used=code
    q['_first']=first;q['_cut']=-1 if limit is None else limit
    q['_state']=clone(snapshot) if snapshot is not None else None
    q['_observe']=observe if observe is not None else {}
    q['_factor']=np.select([used==3,used==4],[.5,0.],1.)
    q['_before']=np.zeros(len(t))
    assert (q['alt']<0).all() and np.isin(used,np.arange(5)).all()
    trades=[];stops=[]
    book=instrument()(q,q['events'],policy='IMMEDIATE',risk_on=True,fee=0.,
          fast_stop=True,ordinary_alarm=False,lock_days=3,exposure_timing='PREVIOUS',stop_timing='PREVIOUS',
          broker=dict(initial=c.INITIAL,ticket=1.,impact=bps/10000),
          stop_friction=slip/10000,event_log=stops,broker_log=trades,
          selection_hook=lambda k,*args:tape[k].copy())
    assert np.allclose(book['ledger'][:,1],q['_before']*q['_factor'],rtol=0.,atol=1.e-12)
    if not full:return book,trades
    nav,fills,err=c.equity_check(q,book,trades,stops,bps)
    assert err<1.e-7 and np.allclose(nav,book['ledger'][:,0]*c.INITIAL,atol=1.e-7,rtol=0.)
    return dict(nav=pd.Series(nav,index=pk.days),fills=fills,book=book,q=q,tape=tape,
                engine_error=err,stops=stops,action=used)
