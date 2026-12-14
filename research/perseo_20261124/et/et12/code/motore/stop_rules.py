"""Install two opt-in stop parameters after the original U30 transformations."""
import types
import numpy as np
import pandas as pd
import engine23

STOP_METHODS=('INGRESSO','VOL_STOP','STOP_COMBINATO')


def stop_distances(m):
    sigma=np.log(m.close).diff().rolling(63,min_periods=50).std().shift()
    risky=(3*sigma.reindex(m.days)).clip(.055,.12).fillna(.055).to_numpy()
    return np.column_stack((risky,np.full((len(m.days),2),.055)))


def extended_engine(module):
    # U30 already adapts the frozen U24 source. Capture that source before compilation
    # so the native cooldown, broker, locks and observation checks still run verbatim.
    captured=[]
    def record(source,filename,mode):
        captured.append(source)
        return compile(source,filename,mode)
    builder=types.FunctionType(module.build_engine.__code__,dict(module.build_engine.__globals__,compile=record))
    builder(engine23.simulate)
    source,=captured
    for old,new in [
        ('        carried_units=units.copy()', '''        if k==q.get('_u93_reset',-1):
            value=np.dot(units,O[k])+free+bu*O[k,bil]+su*O[k,shv]+(au*O[k,at] if at>=0 else 0.)
            units/=value;free/=value;bu/=value;su/=value;au/=value
        carried_units=units.copy()'''),
        ('threshold=float(q["stop_threshold"][k,t]) if mode in (2,4) else .055',
         '''threshold=q['_u93_distance'][k,t] if '_u93_distance' in q else .055
            reference=O[k,t] if q.get('_u93_entry',False) and carried_units[t]<=1e-14 else PC[k,t]'''),
        ("order=_fill('PREARM_ALL',float(O[k,t]),float(L[k,t]),float(q.get('C',PC)[k,t]),float(PC[k,t])",
         "order=_fill('PREARM_ALL',float(O[k,t]),float(L[k,t]),float(q.get('C',PC)[k,t]),float(reference)"),
        ('controller.stop(k,t,rawfill,float(PC[k,t]),mode)','controller.stop(k,t,rawfill,float(reference),mode)'),
        ('barrier=float(PC[k,t]*(1-threshold))','barrier=float(reference*(1-threshold))'),
        ('opening_breach=bool(O[k,t]<=PC[k,t]*.945)','opening_breach=bool(O[k,t]<=reference*(1-threshold))')]:
        assert source.count(old)==1,old
        source=source.replace(old,new)
    scope=dict(engine23.simulate.__globals__)
    exec(compile(source,'<Perseo U93 opt-in stop>','exec'),scope)
    return scope['simulate']
