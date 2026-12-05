"""Reconstruction of the U96 daily phase model from the four saved protocols."""
import warnings
from pathlib import Path
import sys
import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(PROJECT / "u46"), str(PROJECT / "u92")]
from universe import cluster_sample
from bars import metadata

PHASE = ["crollo", "rialzo", "rimbalzo", "respiro", "altro"]
BM = {"EU": "EXSA.DE", "USA": "SPY", "TR": "IE00B5BMR087"}
# Unit-scale features plus intercept. Ridge uses 24 pseudo-observations per line.
FEATURES = ["bias", "slope21", "curve21", "fit21", "slope63", "curve63", "fit63",
            "drawdown", "drop_to_trough", "rebound_speed", "atr", "signed_volume",
            "benchmark", "peer", "relative", "volatility"]
K = len(FEATURES)
H = 10
BASIS = {}
for period in (21, 63):
    t = np.linspace(-1, 1, period)
    basis = np.stack([np.ones(period), t, t**2 - np.mean(t**2)]).T
    BASIS[period] = np.linalg.pinv(basis), np.sum(basis**2, axis=0)

def cluster_month(logc, close, volume, families, t):
    past = np.diff(logc[t-127:t], axis=0)
    obs = np.isfinite(past).sum(0)
    adv = np.nanmedian(close[t-63:t] * volume[t-63:t], axis=0)
    reps = pd.DataFrame(dict(j=np.arange(len(obs)), obs=obs, adv=adv, fam=families))
    reps = reps.loc[(obs >= 100) & np.isfinite(close[t-1])]
    reps = reps.sort_values(["obs", "adv", "j"], ascending=[False, False, True]).drop_duplicates("fam")
    ids = reps.j.to_numpy()
    local, labels, _ = cluster_sample(past[:, ids], np.ones(len(ids), bool))
    ids = ids[local]
    mapping = dict(zip(families[ids], labels))
    groups = np.array([mapping.get(f, -1) for f in families])
    representative = dict(zip(families[ids], ids))
    own_rep = np.array([representative.get(f, -1) for f in families])
    return ids, groups, own_rep

def design(logc, ret, true_range, volume, bm, t, reps, groups, own_rep):
    w = logc[t-63:t]
    r = ret[t-63:t]
    vol = np.nanstd(r, axis=0)
    scale = np.maximum(0.002, vol)
    v10 = scale * np.sqrt(H)
    p = w[-1]
    obs = np.isfinite(w).all(0) & (vol > 1e-6) & np.isfinite(p)
    factors = []
    for period in (21, 63):
        y = w[-period:] - w[-period]
        base, length = BASIS[period]
        _, slope, curve = base @ y
        fit = (slope**2 * length[1] + curve**2 * length[2]) / np.maximum(np.var(y, axis=0)*period, 1e-14)
        factors.extend([slope/(scale*np.sqrt(period)), curve/(scale*np.sqrt(period)), fit])
    # Locate the recent trough and the peak BEFORE it; only prior closes enter.
    short = w[-21:]
    k = np.argmin(np.where(np.isfinite(short), short, np.inf), axis=0)
    low = np.min(short, axis=0)
    peak = np.maximum.accumulate(short, axis=0)[k, np.arange(w.shape[1])]
    decline = np.expm1(low-peak)
    dd = np.expm1(p - np.max(w, axis=0))
    rebound_speed = (p-low) / (scale*np.sqrt(np.maximum(1,20-k)))
    atr = np.nanmean(true_range[t-14:t], axis=0)/np.maximum(np.nanmean(true_range[t-63:t], axis=0),1e-12)
    volume21 = volume[t-21:t]
    signed = np.nansum(np.sign(r[-21:])*volume21, axis=0)/np.maximum(1,np.nansum(volume21,axis=0))
    move = p - w[-21]
    bmove = move[bm] / (scale[bm] * np.sqrt(20))
    good = reps[np.isfinite(move[reps])]
    peer = np.zeros(len(groups))
    if len(good):
        total = np.bincount(groups[good],weights=move[good], minlength=groups.max()+1)
        count = np.bincount(groups[good], minlength=groups.max()+1)
        # Exclude own family representative as well as duplicate tradable lines.
        by_family = np.full(len(groups), np.nan)
        by_family[good] = move[good]
        keep = groups >= 0
        own_move = by_family[own_rep[keep]]
        own = np.isfinite(own_move)
        peer[keep] = (total[groups[keep]] - np.nan_to_num(own_move)) / np.maximum(1,count[groups[keep]]-own)
    x = np.column_stack([np.ones(len(vol)),*factors, dd/v10,decline/v10,rebound_speed,atr-1,signed,
                         np.full(len(vol),bmove),peer/(scale*np.sqrt(20)),(move-move[bm])/(scale*np.sqrt(20)),v10/.05])
    prior_drop = (decline <= -np.maximum(.07,1.5*v10)) | (dd <= -np.maximum(.07,1.5*v10))
    dip = dd <= -0.5*v10
    obs &= np.isfinite(x).all(1)
    return np.nan_to_num(x).clip(-5,5), obs, v10, prior_drop, dip

def outcome(opens, t, v10, drop, dip):
    path = opens[t:t+H+1] / opens[t] - 1
    complete = np.isfinite(path).all(0)
    hit_down = path[1:] <= -np.maximum(.05,1.3*v10)
    hit_up = path[1:] >= np.maximum(.03,.9*v10)
    down = np.where(hit_down.any(0),hit_down.argmax(0),H+1)
    up = np.where(hit_up.any(0),hit_up.argmax(0),H+1)
    # A pause stabilises if it ends at/above the starting open or
    # recovers at least half the deepest subsequent dip within ten opens.
    low = np.min(path,axis=0)
    pause = dip & (path[-1] >= 0.5*low)
    label = np.select([down < up, (up < down)&drop, up < down, pause],[0,2,1,3],default=4)
    y = np.column_stack([path[-1].clip(-.25,.25),np.eye(5)[label]])
    return complete, y, label, path[-1]

class PhaseModel:
    def __init__(self,n):
        self.gram=np.zeros((n,K,K)); self.rhs=np.zeros((n,K,6))
        self.count=np.zeros(n,int); self.coef=np.zeros_like(self.rhs)
        self.pool=np.zeros((K,6))
        self.conditional=np.zeros((2,n,5))
        self.history_rates=np.zeros_like(self.conditional)
        omit={"curve21","curve63","fit21","fit63","drop_to_trough","rebound_speed"}
        self.simple=np.array([i for i,f in enumerate(FEATURES) if f not in omit])
        self.simple_coef=np.zeros((n,len(self.simple),6))
    def add(self,x,y,mask,dip,drop):
        a,b = x[mask],y[mask]
        self.gram[mask] += a[:,:,None]*a[:,None,:]
        self.rhs[mask] += a[:,:,None]*b[:,None,:]
        self.count[mask]+=1
        for group,condition in enumerate((dip,drop)):
            take=mask&condition
            self.conditional[group,take]+=y[take,1:]
    def fit(self):
        penalty=np.eye(K); penalty[0,0]=0.1
        self.pool=np.linalg.solve(self.gram.sum(0)+24*penalty,self.rhs.sum(0))
        self.coef=np.linalg.solve(self.gram+24*penalty,self.rhs+24*penalty@self.pool)
        ix=self.simple; gram=self.gram[:,ix][:,:,ix];rhs=self.rhs[:,ix];pen=penalty[np.ix_(ix,ix)]
        prior=np.linalg.solve(gram.sum(0)+24*pen,rhs.sum(0))
        self.simple_coef=np.linalg.solve(gram+24*pen,rhs+24*pen@prior)
        for group,counts in enumerate(self.conditional):
            pooled=(counts.sum(0)+1)/(counts.sum()+5)
            self.history_rates[group]=(counts+12*pooled)/(counts.sum(1,keepdims=True)+12)
    def predict(self,x,personal,reduced=False):
        if reduced:
            z=np.einsum("ni,nij->nj",x[:,self.simple],self.simple_coef)
        else:
            z=np.einsum("ni,nij->nj",x,self.coef) if personal else x@self.pool
        p=z[:,1:].clip(1e-5,1)
        return np.column_stack([z[:,0].clip(-.25,.25),p/p.sum(1,keepdims=True)])

def load_bars(cache,market,end):
    with np.load(Path(cache)/(market+".npz")) as f:
        dates = pd.DatetimeIndex(f["dates"])
        n = dates.searchsorted(pd.Timestamp(end),side="right")
        names=f["names"]
        o,h,l,c,v = [f[k][:n] for k in ["open","high","low","close","volume"]]
    fam=metadata(market).family.reindex(names).to_numpy()
    assert pd.notna(fam).all()
    return dates[:n],names,fam,o,h,l,c,v
