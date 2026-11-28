"""Prequential economic veto for the second USA position on matched U38 states."""

from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler


ROOT = Path("review_src").resolve()
sys.path.insert(0,str(ROOT/"perseo_revisione"))
from review_selection import (CASES, START, U43, account, build_engine, context,
                              load_tape, reentry, replay, run27)
from action_engine import BranchRecovery, apply_position, clone_recovery
from fork import recover_snapshot, snapshot, subperiod
from state_features import Features


SCORE = "TOP2_CONTEXT_REVALUE_FUSION"
WARMUP = 24
MIN_EDGE = .002
MAX_HARM = .35
WEAK_GATE = .55
HARM_LEVEL = -.01
WEAK_LEVEL = .0025
KEEP = "KEEP"
RICH = "RICCO"
NATIVE = "NATIVO"
ECON = "ECONOMICO"
MODEL_NAMES = (NATIVE,ECON,RICH)


@dataclass(frozen=True)
class Option:
    name: str
    index: int
    rank: int
    native: np.ndarray
    rich: np.ndarray


@dataclass(frozen=True)
class Event:
    day: int
    donor: int
    native: np.ndarray
    rich: np.ndarray
    options: tuple


def official_scores(q, dates, indices):
    from forward import unique

    fields = ["signal_date","ticker",SCORE]
    old = unique(ROOT/"OLC99_Economic_Top10_20261112","USA_SCORES.csv.gz")
    extra = ROOT/"OLC100_FORWARD_TOP2_20261112"/"USA_OLC19_CONTEXTUAL_FORWARD_SCORES.csv"
    table = pd.concat([pd.read_csv(p,usecols=fields,parse_dates=["signal_date"]) for p in (old,extra)])
    assert not table.duplicated(["signal_date","ticker"]).any()
    cols = list(q["tickers"])
    mapped = {}
    for when,g in table.groupby("signal_date",sort=True):
        if when < dates[0]-pd.Timedelta(days=7):
            continue
        k = dates.searchsorted(when,side="right")
        if k not in indices:
            continue
        score = g.set_index("ticker").reindex(cols)[SCORE].to_numpy()
        ranked = np.argsort(-np.nan_to_num(score,nan=-np.inf),kind="stable")[:10]
        assert np.isfinite(score[ranked]).all() and when<dates[k]
        assert list(ranked[:2]) == [int(q[a][0,k]) for a in ("d1","d2")]
        mapped[k] = when, score, ranked
    assert set(mapped)==set(indices)
    return mapped


class DecisionInputs:
    """All vectors are indexed by the opening, with an explicit prior bar cutoff."""

    def __init__(self,q,scores,benchmark):
        self.x = Features(q,benchmark)
        self.scores = scores
        self.names = self.x.names
        self.dates = self.x.dates
        close = self.x.prices
        ret = np.log(close[1:]/close[:-1])
        daily = np.vstack([np.full(len(self.names),np.nan),ret])
        self.daily = daily
        prior = np.vstack([np.full(len(self.names),np.nan),close[:-1]])
        observed = q.get("observed",np.ones(q["O"].shape,dtype=bool))
        with np.errstate(divide="ignore",invalid="ignore"):
            observed_gap = np.where(observed,np.log(q["O"]/prior),np.nan)
        frame = pd.DataFrame(observed_gap)
        self.gaps = frame.rolling(25,min_periods=18).quantile(.10).shift(1).to_numpy()
        self.breadth = np.r_[np.nan,(observed_gap[:,self.x.is_risky]<-.02).mean(1)[:-1]]

    def together(self,day,first,second):
        paired = self.daily[max(0,day-63):day][:,[first,second]]
        paired = paired[np.isfinite(paired).all(1)]
        if len(paired)<25:
            return 0.
        return float(((paired[:,0]<-.01)&(paired[:,1]<-.01)).mean())

    def event(self,day,target,held):
        if day not in self.scores or not held["e"][day]:
            return None
        u42 = self.x.decision(day,target,held,0,{},set())
        if u42 is None or u42.kind!="MONTH":
            return None
        known,score,ranked = self.scores[day]
        assert known<self.dates[day]
        first, donor = map(int,ranked[:2])
        assert donor==u42.donor
        native = np.r_[score[donor],score[first]-score[donor],
                       score[donor]-score[ranked[2]],score[donor]-score[ranked[-1]]]
        mkt = self.x.benchmark
        together = self.together(day,first,donor)
        x,_ = self.x.position_features(donor,first,day,target,held,-1,held["controller"])
        rich = np.r_[native,self.x.ret[5][day,donor]-self.x.ret[5][day,mkt],
                    self.x.ret[21][day,donor]-self.x.ret[21][day,mkt], self.x.ret[21][day,mkt],
                    self.x.dd21[day,donor],self.x.vol[day,donor],self.gaps[day,donor],
                    self.breadth[day],together,x[11],x[15],x[16]]
        use = np.isfinite(self.x.prices[day-1]) & (held["lock_until"]<day) & self.x.is_risky & ~held["pending_reentry"]
        opts = [("SWAP",int(j),rank) for rank,j in enumerate(ranked[2:],start=3) if use[j] and target[j]<=1e-12]
        keep_old = next((o.destination for o in u42.actions if o.name=="RETAIN"),None)
        if keep_old is not None:
            rr = {j:r for r,j in enumerate(ranked,start=1)}
            opts.append(("RETAIN",int(keep_old),int(rr.get(keep_old,11))))
        profiles = []
        for name, rival, rank in opts:
            competitor = score[rival] if np.isfinite(score[rival]) else 0.
            compact = np.r_[native,competitor,competitor-score[donor],rank/10]
            a,_ = self.x.position_features(donor,rival,day,target,held,-1,held["controller"])
            extra = np.r_[rich[len(native):],a[14],a[-2:],self.x.vol[day,rival]-self.x.vol[day,donor],
                       self.x.dd21[day,rival]-self.x.dd21[day,donor],self.gaps[day,rival]-self.gaps[day,donor],
                       self.together(day,first,rival)-together]
            profiles.append(Option(name,rival,rank,compact,clean(np.r_[compact,extra])))
        return Event(day,donor,native,clean(rich),tuple(profiles))


def clean(x):
    return np.nan_to_num(x,nan=0.,posinf=0.,neginf=0.)


class OneBranch:
    """Continuation from one opening. Operations after that opening are standard."""

    def __init__(self, donor, option):
        self.donor = donor
        self.option = option
        self.active = True

    def before(self, k, target, held):
        if self.option is None:
            return target
        if self.option.name=="RETAIN":
            self.active &= k<6 and held["lock_until"][self.option.index]<k
        if k>1 and held["e"][k]:
            self.active = False
        return apply_position(target,self.donor,self.option.index,1.) if self.active else target


class Collector:
    def __init__(self,inputs):
        self.inputs = inputs
        self.items = {}

    def before(self,day,target,held):
        event = self.inputs.event(day,target,held)
        if event is not None and event.options:
            self.items[day] = (event,snapshot(held),clone_recovery(held["controller"]))
        return target


def branch(engine,bank,item,choice,end):
    event, saved, controller = item
    left = event.day-1
    part = subperiod(bank["q"],left,end+1)
    part.update(_action_resume=recover_snapshot(saved,left),_reentry_controller=BranchRecovery(controller,left),
                _decision_observer=OneBranch(event.donor,choice))
    options = dict(bank["kwargs"],event_log=None,order_log=None,broker_log=None,alarm_log=None)
    select = options["selection_hook"]
    options["selection_hook"] = lambda k,*rest:select(k+left,*rest)
    result = engine(part,bank["events"][left:end+1],**options)
    return result["ledger"][1:,0]


def make_labels(engine,ctx,inputs,marks):
    collector = Collector(inputs)
    previous = run27.previous
    _,book,audit,bank = account(previous,replay,engine,"USA",ctx,CASES[0],collector,True)
    nav = book["ledger"][:,0]
    dates = inputs.dates
    endings = dict(zip(marks,np.r_[marks[1:],len(dates)-1]))
    rows = []
    for k,item in collector.items.items():
        event = item[0]
        stop = endings[k]
        assert stop-k>=5
        control = branch(engine,bank,item,None,stop)
        np.testing.assert_array_equal(control,nav[k:stop+1])
        control_dd = float((control/np.maximum.accumulate(control)-1).min())
        for option in event.options:
            val = branch(engine,bank,item,option,stop)
            assert val[0]==control[0] and (val>0).all()
            edge5 = float(np.log(val[5]/control[5]))
            edge_cycle = float(np.log(val[-1]/control[-1]))
            delta_dd = float((val/np.maximum.accumulate(val)-1).min())-control_dd
            rows.append(dict(day=k,maturity=dates[stop],date=dates[k],action=option.name,ticker=inputs.names[option.index],
                destination=option.index,rank=option.rank,u=.4*edge5+.6*edge_cycle+.25*delta_dd,
                edge5=edge5,edge_cycle=edge_cycle,delta_dd=delta_dd,native=option.native,rich=option.rich,
                is_partial=stop==len(dates)-1))
    truth = pd.DataFrame(rows)
    return collector.items, truth, nav, audit


class Estimate:
    def __init__(self,x,y,weight,binary):
        self.scale = StandardScaler()
        z = self.scale.fit_transform(x,sample_weight=weight)
        fraction = np.average(y,weights=weight)
        if binary and len(np.unique(y))==1:
            self.model = None
            self.prior = (fraction*weight.sum()+1)/(weight.sum()+2)
        elif binary:
            self.model = LogisticRegression(C=.25,max_iter=500).fit(z,y,sample_weight=weight)
        else:
            self.model = Ridge(alpha=40).fit(z,y,sample_weight=weight)
        self.binary = binary

    def __call__(self,x):
        if self.model is None:
            return float(self.prior)
        z = self.scale.transform(np.atleast_2d(x))
        return float(self.model.predict_proba(z)[0,1] if self.binary else self.model.predict(z)[0])


class Predictor:
    def __init__(self,items,truth):
        self.items = items
        self.truth = truth
        self.cache = {}
        self.audits = []
        swap = truth[truth.action=="SWAP"]
        g = swap.groupby("day",sort=True)
        stats = g.agg(maturity=("maturity","first"),median=("edge_cycle","median"),choices=("day","size"))
        self.weak = stats[stats.choices>=4].assign(weak=lambda x:x["median"]>=WEAK_LEVEL)

    def fit(self,info_date,model):
        cutoff = min(info_date,START)
        family = "native" if model==NATIVE else "rich"
        key = (cutoff,family)
        if key not in self.cache:
            self.cache[key] = self._fit(cutoff,family)
        return self.cache[key]

    def _fit(self,cutoff,family):
        mature = self.truth[(self.truth.maturity<cutoff)&~self.truth.is_partial]
        kernels = {}
        for name,g in mature.groupby("action",sort=True):
            n = g.day.nunique()
            if n<WARMUP:
                continue
            w = 1/g.groupby("day").day.transform("size").to_numpy()
            x = np.stack(g[family].to_list())
            kernels[name] = Estimate(x,g.u.to_numpy(),w,False),Estimate(x,g.edge_cycle.to_numpy()<HARM_LEVEL,w,True)
            self.audits.append(dict(cutoff=cutoff,family=family,task=name,n=n,last_maturity=g.maturity.max()))
        sample = self.weak[self.weak.maturity<cutoff]
        gate = None
        if len(sample)>=WARMUP:
            x = np.stack([getattr(self.items[k][0],family) for k in sample.index])
            gate = Estimate(x,sample.weak.to_numpy(),np.ones(len(sample)),True)
            self.audits.append(dict(cutoff=cutoff,family=family,task="WEAK",n=len(sample),last_maturity=sample.maturity.max()))
        return kernels,gate

    def scores(self,event,stamp,name):
        fits,gate = self.fit(stamp,name)
        family = "native" if name==NATIVE else "rich"
        weak = gate(getattr(event,family)) if gate is not None else np.nan
        scores = []
        for option in event.options:
            if option.name not in fits:
                continue
            u,harm = fits[option.name]
            feat = getattr(option,family)
            scores.append((option,u(feat),harm(feat)))
        return weak,scores

    def choose(self,event,stamp,name):
        weak,scores = self.scores(event,stamp,name)
        allowed = [c for c in scores if c[1]>MIN_EDGE and c[2]<MAX_HARM and
                   (c[0].name!="SWAP" or name==ECON or weak>=WEAK_GATE)]
        return (max(allowed,key=lambda r:r[1])[0] if allowed else None),weak,scores


class LiveVeto:
    def __init__(self,inputs,chooser,enabled):
        self.inputs = inputs
        self.chooser = chooser
        self.enabled = enabled
        self.active = None
        self.logs = []

    def before(self,k,target,held):
        new_month = held["e"][k]
        if self.active is not None:
            origin,donor,option = self.active
            if new_month or (option.name=="RETAIN" and (k>=origin+5 or held["lock_until"][option.index]>=k)):
                self.active = None
            else:
                return apply_position(target,donor,option.index,1.)
        if not new_month or not self.enabled(k):
            return target
        event = self.inputs.event(k,target,held)
        if event is None:
            return target
        option = self.chooser(event,self.inputs.dates[k])
        if option is None:
            return target
        self.active = k,event.donor,option
        self.logs.append(dict(date=self.inputs.dates[k],action=option.name,ticker=self.inputs.names[option.index],
                              original=self.inputs.names[event.donor],rank=option.rank))
        return apply_position(target,event.donor,option.index,1.)
