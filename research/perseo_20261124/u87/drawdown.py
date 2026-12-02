"""Diagnostica retrospettiva U87 sulle stesse traiettorie e date per tutti i metodi."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def inputs():
    own = pd.read_csv(HERE/'NAV.csv.gz', parse_dates=['date'])
    extra = pd.read_csv(HERE/'NAV_CONFERMA.csv.gz', parse_dates=['date'])
    vix = pd.read_csv(ROOT/'u87_allerta/NAV.csv.gz', parse_dates=['date']).rename(columns={'pre':'nav','mode':'method'})
    vol = pd.read_csv(ROOT/'u87_rischio/NAV.csv.gz', parse_dates=['date']).query("bps==15 and lag==0 and method=='SETTIMANALE'")
    ml = pd.read_csv(ROOT/'u87_settimanale_ml/NAV.csv.gz', parse_dates=['date']).query("bps==15 and lag==0 and policy=='ML'").rename(columns={'pre':'nav','policy':'method'})
    return pd.concat([own,extra,vix.query("method=='VIX_settimana'"),vol,ml],ignore_index=True)[['date','market','nav','method']]


def summaries(returns):
    path = np.r_[0., returns.cumsum()]
    return np.array([path[-1], path.max(), path.min(), (path-np.maximum.accumulate(path)).min()])


def block_bootstrap(series, cycles, sampled):
    # Within each month keep every daily return. The four summaries compose without losing daily drawdowns.
    daily = np.log(series).diff()
    months = [daily.loc[(daily.index>r.start)&(daily.index<=r.end)].to_numpy() for r in cycles.itertuples()]
    actual = summaries(np.concatenate(months))
    cache = {length:np.vstack([summaries(np.concatenate([months[(start+j)%len(months)] for j in range(length)]))
                              for start in range(len(months))]) for length in (4,6)}
    wealth=np.zeros(len(sampled)); peak=wealth.copy(); dd=wealth.copy()
    for i, starts in enumerate(sampled.T):
        length = min(6,len(months)-6*i)
        gain, high, low, within = cache[length][starts].T
        dd=np.minimum(np.minimum(dd,within),wealth+low-peak)
        peak=np.maximum(peak,wealth+high)
        wealth+=gain
    # Confirm the block construction by concatenating its original daily observations for one sampled path.
    idx=[(s+j)%len(months) for i,s in enumerate(sampled[0]) for j in range(min(6,len(months)-6*i))]
    reread = summaries(np.concatenate([months[k] for k in idx]))
    np.testing.assert_allclose([wealth[0],dd[0]],[reread[0],reread[3]],atol=2e-13)
    return np.expm1(dd), np.expm1(actual[3])


def episodes(curve):
    peak = trough = curve.index[0]
    records=[]
    for day, value in curve.iloc[1:].items():
        if value >= curve.at[peak]:
            if trough != peak:
                records.append((peak, trough, day))
            peak=trough=day
        elif value < curve.at[trough]:
            trough=day
    if peak!=trough:
        records.append((peak,trough,pd.NaT))
    return sorted(records,key=lambda e:curve.at[e[1]]/curve.at[e[0]])


def run():
    data=inputs();cycles=pd.read_csv(ROOT/'u73/confronto_completo/MESI.csv',parse_dates=['start','end']).query("model == 'U44'")
    sampled=np.random.default_rng(8701).integers(0,82,size=(5000,14));bands=[];rows=[]
    for market,g in data.groupby('market'):
        matrix=g.pivot(index='date',columns='method',values='nav').sort_index()
        assert matrix.notna().all().all() and (matrix>0).all().all()
        cm=cycles[cycles.market==market].sort_values('start');assert len(cm)==82
        assert np.array_equal(cm.start.to_numpy()[1:],cm.end.to_numpy()[:-1]); full=matrix.U75
        draws={m:block_bootstrap(matrix[m],cm,sampled) for m in matrix}
        for method,(dist,obs) in draws.items():
            if method=='U75': continue
            delta=dist-draws['U75'][0];lo,hi=np.quantile(delta,[.025,.975])
            bands.append(dict(market=market,method=method,complete_months=82,dd_delta=obs-draws['U75'][1],lo95=lo,hi95=hi))
        for k,(top,bottom,recovery) in enumerate(episodes(full),1):
            base=full.at[bottom]/full.at[top]-1
            if base>-.10: break
            i=full.index.get_loc(top); first_week=full.iloc[min(i+5,full.index.get_loc(bottom))]/full.at[top]-1
            for method in matrix:
                path=matrix.loc[top:bottom,method]
                rows.append(dict(market=market,method=method,episode_rank=k,peak=top,trough=bottom,recovered=recovery,
                      sessions_to_trough=len(path)-1,base_return=base,base_first_five=first_week,
                      return_same_dates=path.iloc[-1]/path.iloc[0]-1,maxdd_within_interval=(path/path.cummax()-1).min()))
    pd.DataFrame(bands).to_csv(HERE/'INTERVALLI_DRAWDOWN.csv',index=False,float_format='%.12g')
    pd.DataFrame(rows).to_csv(HERE/'EPISODI_DRAWDOWN.csv',index=False,float_format='%.12g')


if __name__=='__main__':
    run()
