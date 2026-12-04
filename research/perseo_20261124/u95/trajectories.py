"""Walk-forward matching of observed ETF paths to strictly matured local episodes."""
from dataclasses import dataclass
from pathlib import Path
import argparse
import warnings

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
BM = {'EU': 'EXSA.DE', 'USA': 'SPY', 'TR': 'IE00B5BMR087'}
HORIZONS = np.array([5, 10, 21, 42, 63])
NODES = np.arange(0, 64, 3)
METHODS = ['STATO', 'FORMA', 'INVERSA', 'FORMA_ATR']
FIRST = pd.Timestamp('2020-01-02')
LAST = pd.Timestamp('2026-11-02')
CUT = pd.Timestamp('2024-06-14')


@dataclass
class Panel:
    data: pd.DataFrame
    calendar: pd.DatetimeIndex
    state: np.ndarray
    shape: np.ndarray
    prices: np.ndarray
    future: np.ndarray
    rank21: np.ndarray
    groups: list


def bridge(path):
    line = np.linspace(0, 1, len(path))[:, None] * path[-1]
    return (path - line) / np.maximum(np.std(np.diff(path, axis=0), axis=0)*np.sqrt(63), .025)


def roll_mean(values, width, minimum):
    count = np.isfinite(values)
    cs = np.vstack([np.zeros(values.shape[1]), np.nancumsum(values, axis=0)])
    ns = np.vstack([np.zeros(values.shape[1]), np.cumsum(count, axis=0)])
    total = ns[width:] - ns[:-width]
    return np.where(total >= minimum, (cs[width:]-cs[:-width])/np.maximum(total, 1), np.nan)


def build(market, cache, cutoff):
    prefix = '_prefix' if cutoff == CUT else ''
    roster = pd.read_pickle(cache / (market+prefix+'.pkl'))
    with np.load(cache/(market+'.npz')) as bars:
        full = pd.DatetimeIndex(bars['dates'])
        n = full.searchsorted(cutoff, side='right')
        dates, names = full[:n], pd.Index(bars['names'])
        opening, close, high, low = [bars[key][:n] for key in ['open','close','high','low']]
    # Past-only carry for at most two missing closes. Raw openings are never filled for labels.
    raw = pd.DataFrame(close).where(close > 0)
    filled = raw.ffill(limit=2).to_numpy()
    b = names.get_loc(BM[market])
    parts, states, shapes, prices, targets = [], [], [], [], []
    for day, frame in roster[roster.date <= cutoff].groupby('date', sort=True):
        k = dates.get_loc(day)
        if k < 127:
            continue
        js = names.get_indexer(frame.ticker)
        assert np.all(js >= 0)
        jsb = np.r_[js, b]
        hist = filled[k-127:k, jsb]
        raw_hist = close[k-64:k, jsb]
        valid = np.isfinite(raw_hist[-1]) & (np.isfinite(raw_hist).sum(axis=0)>=60)
        logp = np.log(hist)
        ret = np.diff(logp, axis=0)
        path = logp[-64:]-logp[-64]
        relative = path - path[:, -1:]
        vol = ret[-63:].std(axis=0)
        # Each node in the risk path uses only returns up to its own closing date.
        risk = np.sqrt(np.maximum(roll_mean(ret**2, 14, 14)-roll_mean(ret, 14, 14)**2, 0))[-64:]
        log_risk = np.log(np.maximum(risk, .0005)/np.maximum(vol, .0005))/.6
        tr = np.maximum.reduce([high[k-126:k,jsb]-low[k-126:k,jsb],
                                abs(high[k-126:k,jsb]-hist[:-1]),
                                abs(low[k-126:k,jsb]-hist[:-1])])
        atr = roll_mean(tr,14,12)[-64:]/roll_mean(tr,63,56)[-64:]
        shape = np.stack([bridge(path)[NODES], bridge(relative)[NODES], log_risk[NODES],
                          np.log(np.maximum(atr[NODES], .02))/.4], axis=2).transpose(1,0,2)
        state = np.column_stack([path[-1]/.15,(logp[-1]-logp[-22])/.08,relative[-1]/.12,
                                 np.log(np.maximum(vol*np.sqrt(252),.01)/.20)/.7,log_risk[-1]])
        valid &= np.isfinite(shape).all(axis=(1,2)) & np.isfinite(state).all(axis=1)
        if not valid[-1]:
            continue
        keep = valid[:-1]
        if keep.sum() < 8:
            continue
        data = frame.loc[keep, ['date','ticker','family','cluster']].copy()
        data['k'] = k
        data['return63'] = np.expm1(path[-1,:-1][keep])
        data['vol63'] = vol[:-1][keep]*np.sqrt(252)
        yy = np.full((len(data),len(HORIZONS)), np.nan)
        for j,h in enumerate(HORIZONS):
            if k+h < n:
                yy[:,j] = opening[k+h,js[keep]]/opening[k,js[keep]]-1
        parts.append(data)
        states.append(state[:-1][keep])
        shapes.append(shape[:-1][keep])
        prices.append(np.exp(path[:,:-1][:,keep].T))
        targets.append(yy)
    data = pd.concat(parts,ignore_index=True)
    future = np.concatenate(targets)
    rank = pd.Series(future[:,2]).groupby(data.date).rank(pct=True).to_numpy()
    groups = list(data.groupby('date',sort=True).indices.items())
    return Panel(data, dates, np.concatenate(states), np.concatenate(shapes).astype('float32'),
                 np.concatenate(prices), future, rank, groups)


def match(panel, query, archive):
    """Same twelve months for all methods, one representative and one vote per month."""
    distances, neighbors = [], []
    for tree, ix in archive:
        distance, loc = tree.query(panel.state[query], k=6)
        distances.append(distance/np.sqrt(panel.state.shape[1]))
        neighbors.append(ix[loc])
    ds = np.stack(distances,axis=1)
    ids = np.stack(neighbors,axis=1)
    selected = np.argsort(ds[:,:,0],axis=1,kind='stable')[:,:12]
    rows = np.arange(len(query))[:,None]
    ds = ds[rows,selected]
    ids = ids[rows,selected]
    base = panel.shape[query]
    reversed_path = base[:,::-1,:3].copy()
    reversed_path[:,:,:2] *= -1
    selected_ids = {name: [] for name in METHODS}
    for lo in range(0,len(query),96):
        sl = slice(lo,lo+96)
        candidates = panel.shape[ids[sl]]
        diff = candidates-base[sl,None,None]
        distance = np.mean(diff**2,axis=3)
        ordinary = np.sqrt(distance[:,:,:,:3].mean(axis=-1))
        extended = np.sqrt(distance.mean(axis=-1))
        backwards = np.sqrt(np.mean((candidates[:,:,:,:,:3]-reversed_path[sl,None,None])**2,axis=(3,4)))
        for method, metric in [('STATO',ds[sl]),('FORMA',ds[sl]+ordinary),
                               ('INVERSA',ds[sl]+backwards),('FORMA_ATR',ds[sl]+extended)]:
            j = np.argmin(metric,axis=2)
            selected_ids[method].append(np.take_along_axis(ids[sl],j[:,:,None],axis=2)[:,:,0])
    return {key:np.concatenate(blocks) for key,blocks in selected_ids.items()}


def run(market, cache, work, cutoff):
    p = build(market,cache,cutoff)
    archive = []
    for date, ix in p.groups:
        valid = ix[np.isfinite(p.future[ix]).all(axis=1)]
        if len(valid)>=6:
            archive.append((p.data.k.iloc[ix[0]], cKDTree(p.state[valid]),valid))
    records, examples = [], []
    example_date = max((d for d,ix in p.groups if p.data.k.iloc[ix[0]]+63 < len(p.calendar)),default=None)
    for date, query in p.groups:
        if date < FIRST:
            continue
        k = p.data.k.iloc[query[0]]
        # Earliest raw price used even by the ATR state is k-127.
        known = [(tree,ix) for origin,tree,ix in archive if origin+63 < k-127]
        if len(known)<12:
            continue
        by_method = match(p,query,known)
        for method, ids in by_method.items():
            f = p.future[ids]
            q = np.quantile(f,[.1,.5,.9],axis=1)
            data = p.data.loc[query,['date','ticker','family','cluster','return63','vol63']].copy()
            data['method'] = method
            data['score'] = p.rank21[ids].mean(axis=1)
            data['rank_actual'] = p.rank21[query]
            data['n_months'] = len(known)
            for j,h in enumerate(HORIZONS):
                data[f'y{h}'] = p.future[query,j]
                for z,quant in enumerate(['q10','q50','q90']):
                    data[f'{quant}_{h}'] = q[z,:,j]
            records.append(data)
            if market=='EU' and method=='FORMA' and date==example_date and cutoff==LAST:
                pair = sample_pair(p,query)
                for i in pair:
                    ix = query[i]
                    ticker = p.data.ticker.iloc[ix]
                    for near in ids[i]:
                        assert p.data.k.iloc[near]+63<k-127
                        examples.append(dict(ticker=ticker, date=date, analog=p.data.ticker.iloc[near],
                            origin=p.data.date.iloc[near],end=p.calendar[p.data.k.iloc[near]+63],
                            **{f'r{h}':p.future[near,j] for j,h in enumerate(HORIZONS)}))
                    np.save(work/(ticker+'_past.npy'),p.prices[ix])
        assert all(len(set(p.data.date.to_numpy()[row]))==12 for row in by_method['FORMA'])
    tag = '_prefix' if cutoff==CUT else ''
    pd.concat(records,ignore_index=True).to_pickle(work/(market+tag+'_forecast.pkl'))
    if examples:
        pd.DataFrame(examples).to_csv(work/'analoghi_eu.csv',index=False)


def sample_pair(panel,query):
    data = panel.data.iloc[query].reset_index(drop=True)
    best = (-1,None)
    for j in range(len(query)):
        ok = (abs(data.return63-data.return63[j])<=.01) & (
            np.maximum(data.vol63,data.vol63[j])/np.minimum(data.vol63,data.vol63[j])<=1.1)
        others = np.flatnonzero(ok & (data.index>j))
        if not len(others):
            continue
        gap = np.mean((panel.shape[query[others],:,:3]-panel.shape[query[j],:,:3])**2,axis=(1,2))
        if gap.max()>best[0]:
            best=(gap.max(),(j,others[np.argmax(gap)]))
    if best[1] is None:
        raise ValueError('No eligible pair for the predeclared illustration')
    return best[1]


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('market',choices=BM)
    args.add_argument('cache',type=Path)
    args.add_argument('work',type=Path)
    args.add_argument('--prefix',action='store_true')
    opt=args.parse_args()
    opt.work.mkdir(exist_ok=True,parents=True)
    with warnings.catch_warnings(), np.errstate(all='ignore'):
        warnings.simplefilter('ignore',RuntimeWarning)
        run(opt.market,opt.cache,opt.work,CUT if opt.prefix else LAST)
