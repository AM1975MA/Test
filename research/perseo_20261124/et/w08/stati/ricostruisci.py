"""Rebuild U44 local official target and U47 frozen control from U20-U27 states, not realized holdings. Run in W08/stati."""
from pathlib import Path
import sys, warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
sys.path.insert(0,str(Path("u45_panieri").resolve()))
from run45 import *
source, previous, run27, replay, stage = import_sources(ROOT)
engine = build_engine(previous.simulate,reentry)
local_input = ROOT/"PERSEO_U40"/"inputs"
local = pd.read_csv(local_input/"LOCAL_SCORES.csv.gz",parse_dates=["signal_date"])
catalog = pd.read_csv(local_input/"TR1846_CLASSIFICATION.csv")
eligible = set(catalog.loc[catalog.tradable,"isin"])
class Observe(LiveVeto):
    def before(self,k,p,h):
        b=super().before(k,p,h)
        tape[k]=b
        if h["e"][k]:
            idx=np.flatnonzero(b>1e-12)
            i=int(h["q"]["d1"][0,k])
            good=self.inputs.x.is_risky & (h["lock_until"]<k) & h["controller"].release
            r=dict(market=name,bps=case[0],date=self.inputs.dates[k],a=None,b=None,w1=None,w2=None)
            if len(idx)==2 and i in idx and good[idx].all():
                j=idx[idx!=i][0];r.update(a=self.inputs.names[i],b=self.inputs.names[j],w1=b[i],w2=b[j])
            pairs.append(r)
        for i in np.flatnonzero((p>1e-12)|(b>1e-12)|(h["lock_until"]>=k)|~h["controller"].release):
            states.append((self.inputs.dates[k],self.inputs.names[i],p[i],b[i],h["lock_until"][i],bool(h["controller"].release[i])))
        return b

class Frozen:
    def before(self,k,p,h):return tape[k].copy()

for name in sys.argv[1:] or GEO:
    print(name,'start',flush=True)
    ctx=new_context(previous,run27,stage,source,name)
    q,dates,signal,corr,benchmark=ctx
    scores,cover,marks=score_table(name,ctx,local,eligible)
    m=prepare_market(name,ctx,scores,cover,marks,previous,replay,engine)
    fit=Predictor(m.items,m.truth)
    activation=next(k for k in m.items if known_gate(fit,m.days[k]))
    m.truth.drop(columns=['native','rich']).to_csv('priv/rami_'+name+'.csv',index=False)
    pd.DataFrame(cover).to_csv('priv/copertura_'+name+'.csv',index=False)
    for case in CASES[:2]:
        key=name+str(case[0])
        tape=np.zeros_like(q['O'],dtype=float);pairs=[];states=[]
        obs=Observe(m.inputs,lambda e,d:fit.choose(e,d,RICH)[0],lambda k:activation<=k<len(dates)-1)
        def run(layer):
            ctl=reentry.Controller('SHOCK_DEPTH',reentry.Inputs(q,benchmark),0)
            def execute(state,events,**kw):
                return engine(dict(state,_decision_observer=layer),events,**kw)
            _,book,_,stops,orders=replay.simulate(previous,execute,q,signal,corr,name,case,ctl)
            err=replay.check_orders(q,book,orders,stops)
            return book['ledger'][:,0],stops,orders,err
        nav,stops,orders,err=run(obs)
        pd.DataFrame(pairs).to_csv('priv/coppie_'+key+'.csv',index=False)
        pd.DataFrame(obs.logs).to_csv('priv/veto_'+key+'.csv',index=False)
        pd.DataFrame(states,columns='date ticker proposal target lock_until released'.split()).to_csv('priv/stati_'+key+'.csv.gz',index=False)
        pd.DataFrame(fit.audits).to_csv('priv/fit_'+key+'.csv',index=False)
        frozen,st,od,er=run(Frozen())
        np.testing.assert_array_equal(nav,frozen)
        assert orders==od
        print(name,case,'ok',len(pairs),len(obs.logs),len(orders),len(stops),max(err),flush=True)
        pd.DataFrame(orders).assign(date=lambda v:dates[v['index']]).to_csv('priv/ordini_'+key+'.csv',index=False)
        pd.DataFrame(stops).to_csv('priv/stop_'+key+'.csv',index=False)
        pd.DataFrame(dict(date=dates,nav=nav,activation=dates[activation],err=max(err),err_frozen=max(er))).to_csv('priv/nav_'+key+'.csv',index=False)
