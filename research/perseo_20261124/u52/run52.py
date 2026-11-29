"""Verify local A across start dates and compare causal pair models on U44."""

from dataclasses import replace
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path[:0]=[str(Path(p).resolve()) for p in ("u51_ranking_integrale","u47_robustezza")]
from run51 import RankedCore, Rotation, rotation
from core47 import CASES, GEO, Recorder, Study, Table, load_prices
from universe import prepare
from action_engine import BranchRecovery, clone_recovery
from fork import recover_snapshot, snapshot, subperiod
from pair52 import ARMS, EARLY, FREE, LEARNED, PARITY, Choice, Model, State, feature_table


OUT=Path(__file__).resolve().parent/"results"
U51=Path("u51_ranking_integrale/results")


def native_schedule(market, marks, raw):
    frames={raw.dates[f.day]:f for f in prepare(raw).frames}
    translate=np.array([market.inputs.names.index(n) for n in raw.names])
    schedule={}
    for k,end in zip(marks[:-1],marks[1:]):
        date=market.days[k]
        if k not in market.scores or date not in frames:
            continue
        known,native,_=market.scores[k]
        assert known<date
        ids=translate[frames[date].asset]
        eligible=ids[np.isfinite(native[ids])&market.inputs.x.is_risky[ids]]
        order=eligible[np.argsort(-native[eligible],kind="stable")[:10]]
        if len(order)>=2:
            schedule[k]=(end,order,known)
    return schedule


class Capture(Recorder):
    def __init__(self, market, fit, activation, schedule, original_dates, collecting):
        super().__init__(market,fit,activation)
        self.market=market
        self.schedule=schedule
        self.original_dates=original_dates
        self.collecting=collecting
        self.plans={EARLY:{},PARITY:{}}
        self.native=[]

    def before(self,k,target,held):
        result=super().before(k,target,held)
        if k not in self.schedule or not held["e"][k]:
            return result
        end,ranking,known=self.schedule[k]
        a=int(held["q"]["d1"][0,k])
        slots=np.flatnonzero(result>1e-12)
        valid=self.inputs.x.is_risky & (held["lock_until"]<k) & held["controller"].release
        roster=tuple(int(j) for j in ranking if valid[j])
        if len(slots)!=2 or a not in slots or not valid[slots].all() or len(roster)<2:
            return result
        b=int(slots[slots!=a][0])
        current=(a,b)
        primary=next(j for j in roster if j!=b)
        reference=(primary,b)
        date=self.market.days[k]
        move=rotation(end,current,reference)
        same_window=date in self.original_dates
        if move.transfers:
            self.plans[EARLY][k]=move
            if same_window:
                self.plans[PARITY][k]=move
        self.native.append(dict(date=date,known=known,first=self.inputs.names[a],second=self.inputs.names[b],
                                chosen_first=self.inputs.names[primary],changed=bool(move.transfers),u51_window=same_window))
        if k==0:
            return result
        available=list(dict.fromkeys((*roster[:5],b)))
        candidates=tuple(pair for pair in combinations(available,2) if set(pair)!=set(reference))
        inputs=self.inputs.x.prices
        scores=self.market.scores[k][1]
        vectors=feature_table(inputs,k,scores,current,result,reference,candidates)
        variants=tuple(Choice(pair,rotation(end,current,pair),x) for pair,x in zip(candidates,vectors) if np.isfinite(x).all())
        if variants:
            self.states[k]=State(self.market.name,k,end,date,self.market.days[end],known,current,reference,variants,
                                 candidates,result.copy(),snapshot(held) if self.collecting else None,
                                 clone_recovery(held["controller"]) if self.collecting else None)
        return result


def branch(study, bank, tape, episode, move):
    left,end=episode.k-1,episode.end
    q=subperiod(bank["q"],left,end+1)
    schedule={1:Rotation(end-left,move.transfers)} if move.transfers else {}
    controller=BranchRecovery(episode.controller,left)
    core=RankedCore(tape[left:end+1],schedule,0)
    q.update(_action_resume=recover_snapshot(episode.saved,left),_reentry_controller=controller,
             _decision_observer=core,_u47_overlay=None)
    keywords=dict(bank["kwargs"],event_log=None,order_log=None,broker_log=None,alarm_log=None)
    original=keywords["selection_hook"]
    keywords["selection_hook"]=lambda k,*args:original(k+left,*args)
    return study.engine(q,bank["events"][left:end+1],**keywords)["ledger"][1:,0]


def paired(study, market, capture, bank, base, table):
    names=market.inputs.names
    archived={}
    for e in capture.states.values():
        plain=branch(study,bank,capture.tape,e,Rotation(e.end,()))
        np.testing.assert_array_equal(plain,base[e.k:e.end+1])
        a_branch=branch(study,bank,capture.tape,e,rotation(e.end,e.held,e.base))
        a_edge=float(np.log(a_branch[-1]/plain[-1]))
        edges=[]
        for n,c in enumerate(e.variants):
            nav=plain if not c.move.transfers else branch(study,bank,capture.tape,e,c.move)
            assert np.isfinite(nav).all() and (nav>0).all() and nav[0]==plain[0]==a_branch[0]
            edge=float(np.log(nav[-1]/a_branch[-1]))
            edges.append(edge)
            table.data["RAMI"].append(dict(market=e.market,date=e.date,known=e.known,maturity=e.maturity,
                local_a=names[e.base[0]],u44_b=names[e.base[1]],alternative_1=names[c.pair[0]],
                alternative_2=names[c.pair[1]],index=n,fixed_a=e.base[0] in c.pair,
                delta_log_nav=edge,a_vs_u44=a_edge,**{f"x{i}":v for i,v in enumerate(c.x,1)}))
        archived[e.k]=replace(e,outcomes=np.asarray(edges),saved=None,controller=None)
        fixed=max((v for v,c in zip(edges,e.variants) if e.base[0] in c.pair),default=0.)
        table.data["ORACLE"].append(dict(market=e.market,date=e.date,maturity=e.maturity,
            choices=len(edges),a_vs_u44=a_edge,fixed_a=max(0.,fixed),free_pair=max(0.,max(edges))))
    return archived


def decide(market, capture, states, model, table, nominal):
    plans={rule:dict(capture.plans[EARLY]) for rule in LEARNED}
    names=market.inputs.names
    for e in states.values():
        for rule in LEARNED:
            result=model.propose(e,rule)
            if result is None:
                continue
            index,value,harm,known,months,changed=result
            c=e.variants[index]
            assert max(known,e.known)<e.date
            if changed:
                plans[rule].pop(e.k,None)
                if c.move.transfers:
                    plans[rule][e.k]=c.move
            if nominal:
                table.data["PREVISIONI"].append(dict(market=e.market,date=e.date,rule=rule,known=e.known,
                    last_maturity=known,months=months,maturity=e.maturity,index=index,
                    local_a=names[e.base[0]],new1=names[c.pair[0]],new2=names[c.pair[1]],accepted=changed,
                    expected=value,p_harm=harm,real_edge=e.outcomes[index]))
    return plans


def audit(contexts, model):
    cut=pd.Timestamp("2024-07-01")
    mutated=Model([replace(e,outcomes=np.full_like(e.outcomes,-.37)) if e.maturity>=cut else e for e in model.history])
    reports={}
    for name,(market,captures,states) in contexts.items():
        e=next(v for v in states.values() if v.date>=cut)
        if e.date!=cut:
            disturbed=Model([replace(v,outcomes=np.full_like(v.outcomes,-.37)) if v.maturity>=e.date else v for v in model.history])
        else:
            disturbed=mutated
        prices=market.inputs.x.prices[:e.k+1].copy()
        prices[-1]*=1.37
        vector=feature_table(prices,e.k,market.scores[e.k][1],e.held,e.weights,e.base,e.options)
        rebuilt=tuple(Choice(p,rotation(e.end,e.held,p),x) for p,x in zip(e.options,vector) if np.isfinite(x).all())
        assert [c.pair for c in e.variants]==[c.pair for c in rebuilt]
        np.testing.assert_array_equal(np.vstack([c.x for c in rebuilt]),np.vstack([c.x for c in e.variants]))
        for rule in LEARNED:
            before=model.propose(e,rule)
            after=disturbed.propose(replace(e,variants=rebuilt),rule)
            assert before is not None and before==after and before[3]<e.date
        reports[name]=dict(date=e.date,candidates=len(rebuilt),invariant_predictions=len(LEARNED))
    return reports


def main():
    table=Table()
    study=Study()
    relevant=pd.read_csv(U51/"QUALITA.csv",parse_dates=["date"])
    parent=pd.read_csv(U51/"NAV.csv",parse_dates=["date"],float_precision="round_trip")
    contexts={}
    history=[]
    for name in GEO:
        market,fit,activation,marks=study.market(name)
        raw,_=load_prices(name)
        schedule=native_schedule(market,marks,raw)
        same_dates=set(relevant.loc[relevant.market.eq(name),"date"])
        captures={}
        for case in CASES[:2]:
            bps=case[0]
            collect=bps==15
            capture=Capture(market,fit,activation,schedule,same_dates,collect)
            book,_,bank=study.run(market,case,capture,save=collect)
            nav=book["ledger"][:,0].copy()
            study.check(market,case,nav,False)
            del book
            table.data["SCELTE_A"].extend(dict(market=name,bps=bps,**r) for r in capture.native)
            if collect:
                states=paired(study,market,capture,bank,nav,table)
                history.extend(states.values())
                capture.states.clear()
            captures[bps]=capture,nav
        contexts[name]=(market,captures,states)
        print(name,len(schedule),len(states),len(captures[15][0].plans[EARLY]),"date, stati appaiati e cambi di A",flush=True)
    model=Model(history)
    report=audit(contexts,model)
    for name,(market,captures,states) in contexts.items():
        selected={bps:dict(**capture.plans,**decide(market,capture,states if bps==15 else capture.states,model,table,bps==15))
                  for bps,(capture,_) in captures.items()}
        for case in CASES:
            bps,lag,slip,confirm=case
            capture,ordinary=captures[bps]
            tape=capture.tape
            if lag:
                tape=np.vstack((tape[:1],tape[:-1]))
            control,details,_=study.run(market,case,RankedCore(tape,{},lag))
            base=control["ledger"][:,0].copy()
            if not lag:
                np.testing.assert_array_equal(base,ordinary)
            table.record(market,"U44",case,base,base,details)
            del control
            for rule in ARMS:
                plans=selected[bps][rule]
                core=RankedCore(tape,plans,lag)
                book,details,_=study.run(market,case,core)
                nav=book["ledger"][:,0].copy()
                if rule==PARITY:
                    ref=parent.loc[parent.market.eq(name)&parent.rule.eq("NATIVO_SOLO_A")&parent.bps.eq(bps)&
                                   parent.lag.eq(lag)&parent.slip.eq(slip)&parent.confirm.eq(confirm)]
                    np.testing.assert_array_equal(ref.date.to_numpy(),market.days.to_numpy())
                    np.testing.assert_array_equal(nav,ref.nav.to_numpy())
                table.record(market,rule,case,nav,base,dict(details,planned=len(plans),adopted=core.adopted(book)))
                del book
        print(name,"conti e parità U51 verificati",flush=True)
    OUT.mkdir(exist_ok=True)
    for key,rows in table.data.items():
        pd.DataFrame(rows).to_csv(OUT/f"{key}.csv",index=False)
    (OUT/"QA_CAUSALE.json").write_text(json.dumps(report,indent=2,default=str)+"\n")


if __name__=="__main__":
    main()
