"""Build causal pair characteristics and choose replacements from matured account outcomes."""

from collections import defaultdict
from dataclasses import dataclass

import numpy as np
from scipy.stats import rankdata

from veto import Estimate


EARLY = "A_LOCALE_DA_INIZIO"
PARITY = "A_LOCALE_U51"
INDIVIDUAL = "B_INDIVIDUALE"
JOINT = "B_CONGIUNTO"
FREE = "COPPIA_LIBERA"
LEARNED = (INDIVIDUAL, JOINT, FREE)
ARMS = (PARITY, EARLY, *LEARNED)
HARM = -.01


@dataclass(frozen=True)
class Choice:
    pair: tuple[int, int]
    move: object
    x: np.ndarray


@dataclass(frozen=True)
class State:
    market: str
    k: int
    end: int
    date: object
    maturity: object
    known: object
    held: tuple[int, int]
    base: tuple[int, int]
    variants: tuple[Choice, ...]
    options: tuple[tuple[int, int], ...]
    weights: np.ndarray
    saved: tuple | None
    controller: object
    outcomes: np.ndarray | None = None


def feature_table(prices, k, scores, old, target, reference, options):
    ids=np.array(list(dict.fromkeys(j for pair in (reference,*options) for j in pair)))
    lookup={j:i for i,j in enumerate(ids)}
    if k<22 or not np.isfinite(scores[ids]).all():
        return np.full((len(options),7),np.nan)
    past=np.log(prices[max(0,k-64):k,ids])
    recent=past[-21:]
    eligible=np.isfinite(recent).sum(axis=0)>=15
    high=np.max(np.where(np.isfinite(recent),recent,-np.inf),axis=0)
    draw=np.where(eligible,past[-1]-high,np.nan)
    rnk=(rankdata(scores[ids])-1.)/(len(ids)-1.)
    characteristics=np.stack((past[-1]-past[-6],past[-1]-past[-22],draw),axis=1)
    returns=np.diff(past,axis=0)

    def metrics(pair):
        ix=[lookup[j] for j in pair]
        donors=[j for j in old if j not in pair]
        added=[j for j in pair if j not in old]
        weight={j:target[j] for j in pair if j in old}
        weight.update((j,target[d]) for d,j in zip(donors,added))
        raw_weight=np.array([weight[j] for j in pair])
        aggregate=(raw_weight/raw_weight.sum())@characteristics[ix]
        matched=returns[:,ix]
        matched=matched[np.isfinite(matched).all(axis=1)]
        if len(matched)<25 or np.std(matched,axis=0).min()<1e-8:
            return np.full(7,np.nan)
        correlation=np.corrcoef(matched.T)[0,1]
        joint=(matched<-.01).all(axis=1).mean()
        return np.r_[rnk[ix].mean(),aggregate, sum(target[d] for d in donors), correlation, joint]

    base=metrics(reference)
    return np.array([metrics(pair)-base for pair in options])


class Model:
    def __init__(self, history):
        self.history=history
        self.cache={}

    def fit(self, date, full):
        key=(date,full)
        if key not in self.cache:
            self.cache[key]=self._fit(date,full)
        return self.cache[key]

    def _fit(self, date, full):
        grouped=defaultdict(list)
        for episode in self.history:
            if episode.maturity<date:
                grouped[episode.date.to_period("M")].append(episode)
        months=sorted(grouped)[-48:]
        if len(months)<24:
            return None
        x=[]
        y=[]
        weights=[]
        used=[]
        n=7 if full else 5
        for m in months:
            for episode in grouped[m]:
                x.append(np.vstack([c.x[:n] for c in episode.variants]))
                y.append(episode.outcomes)
                weights.append(np.full(len(episode.outcomes),1./(len(grouped[m])*len(episode.outcomes))))
                used.append(episode.maturity)
        x,y,w=np.vstack(x),np.concatenate(y),np.concatenate(weights)
        assert np.isclose(w.sum(),len(months))
        target=(y-.5*np.maximum(-y,0.)).clip(-.15,.15)
        return Estimate(x,target,w,False),Estimate(x,y<HARM,w,True),max(used),len(months)

    def propose(self, episode, arm):
        full=arm!=INDIVIDUAL
        trained=self.fit(episode.date,full)
        if trained is None:
            return None
        value,risk,mature,n=trained
        restricted=[i for i,c in enumerate(episode.variants) if arm==FREE or episode.base[0] in c.pair]
        if not restricted:
            return None
        width=7 if full else 5
        best=max(restricted,key=lambda i:value(episode.variants[i].x[:width]))
        x=episode.variants[best].x[:width]
        edge,prob=value(x),risk(x)
        return best,edge,prob,mature,n,edge>.002 and prob<.4
