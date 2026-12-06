"""Checkpoint del motore nativo. Nessuna modifica alle transizioni o alla contabilità."""
import copy
import types
import numpy as np
from dati import market,native
from market import engine23

# Persistent state of the IMMEDIATE executor at the end of the prior session.
STATE=('units au bu su free at cd force_target lock_until pending_reentry tar executed '
       'executed_f executed_aw last_i last_j last_sig last_proposal_vector').split()

def checkpoint_engine(module):
    captured=[]
    def record(source,filename,mode):
        captured.append(source)
        return compile(source,filename,mode)
    builder=types.FunctionType(module.build_engine.__code__,dict(module.build_engine.__globals__,compile=record))
    builder(engine23.simulate)
    source,=captured
    needle='    for k in range(D):'
    assert source.count(needle)==1
    code="""
    start=q.get('_start',0)
    end=q.get('_end',D-1)
    if '_snapshot' in q:
        STATE_TUPLE=copy.deepcopy(q['_snapshot'][0])
        for key,value in q['_snapshot'][1].items():setattr(controller,key,copy.deepcopy(value))
    for k in range(start,end+1):
        if k in q.get('_review_dates',()):
            fields={key:copy.deepcopy(val) for key,val in vars(controller).items() if key!='x'}
            q['_checkpoints'][k]=(copy.deepcopy((STATE_TUPLE,)),fields)
""".replace('STATE_TUPLE',','.join(STATE))
    source=source.replace(needle,code)
    mark='        if k==D-1:'
    assert source.count(mark)==1
    source=source.replace(mark,"        if '_end' in q and k==end:return val*10000.\n"+mark)
    ns=dict(engine23.simulate.__globals__,copy=copy)
    exec(compile(source,'<U109 checkpoint>','exec'),ns)
    return ns['simulate']

def raw(q,engine,hook,fee,controller,trades=None,stops=None,ticket=1.):
    q['_reentry_controller']=controller
    return engine(q,q['events'],policy='IMMEDIATE',risk_on=True,fee=0.,fast_stop=True,ordinary_alarm=False,
        lock_days=3,exposure_timing='PREVIOUS',stop_timing='PREVIOUS',
        broker=dict(initial=10000.,ticket=ticket,impact=fee/10000),stop_friction=0.,
        event_log=stops,broker_log=trades,selection_hook=hook)

def move(row,old,dest):
    tar=row.copy();weight=tar[old].copy()
    tar[old]=0.;tar[dest]+=weight
    return tar
