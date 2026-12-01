"""Evaluate Kalman switch decisions only after all corresponding predictions are frozen."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from segnali import HERE, ARMS, HURDLE, HORIZON, save
from verify76 import check_prefix

WORK=Path('work81')
OUT=HERE/'results'
CUTS=('2023-06-15','2026-10-15')
INPUTS=[('U76','USA'),('U76','EU'),('U76','TR'),('U78','TR'),('U78','USA')]
PRIMARY=[('U76','GLOBALE','USA'),('U76','GLOBALE','EU'),('U76','GLOBALE','TR'),('U78','LOCALE','TR')]
ATTR=[('U76','LOCALE','EU'),('U76','LOCALE','TR'),('U78','GLOBALE','TR'),('U76','SOLO_USA','EU'),('U76','SOLO_USA','TR'),('U78','SOLO_USA','TR')]


def read(path):
    return pd.read_csv(path,float_precision='round_trip')


def parent_folder(parent,market):
    if parent=='U76':
        return HERE.parent/'u76/results'/market
    return Path('work78/accounts/COMPACT125')/market


def evaluate_predictions(parent,market):
    folder=WORK/'full'/parent/market
    picks=read(folder/'PUNTEGGI.csv.gz')
    duels=read(folder/'CONFRONTI.csv.gz')
    days=sorted(picks.day.unique())
    next_day=dict(zip(days,days[1:]))
    with np.load(Path('work76')/f'{market}_quotes.npz') as data:
        dates=pd.DatetimeIndex(data['dates']);names=data['names']
        op=pd.DataFrame(data['O'],index=dates,columns=names)
        cl=pd.DataFrame(data['C'],index=dates,columns=names)
    outcomes=[]; realized21=[]
    for row in duels.itertuples():
        symbols=[row.entrant,row.previous]
        close_day=dates.get_loc(pd.Timestamp(row.signal))+HORIZON
        if close_day<len(dates):
            ratios=cl.loc[dates[close_day],symbols]/cl.loc[row.signal,symbols]
            realized21.append(np.log(ratios.iloc[0]/ratios.iloc[1]))
        else:
            realized21.append(np.nan)
        end=next_day.get(row.day)
        if end is None:
            outcomes.append(np.nan)
        else:
            ratios=op.loc[end,symbols]/op.loc[row.day,symbols]
            outcomes.append(np.log(ratios.iloc[0]/ratios.iloc[1])-HURDLE)
    duels['switch_net_log']=outcomes
    duels['actual_close21_log']=realized21
    duels['maturity']=duels.day.map(next_day)
    rows=[]
    for (arm,day),g in picks.groupby(['mode','day']):
        if arm=='GENITORE' or day not in next_day or len(g)!=10:
            continue
        r=(op.loc[next_day[day],g.ticker.to_list()]/op.loc[day,g.ticker.to_list()]-1).dropna()
        if len(r)!=10:
            continue
        best=set(r.nlargest(2).index)
        a=g.nlargest(2,'native').ticker;b=g.nlargest(2,'applied').ticker
        rows.append(dict(parent=parent,market=market,arm=arm,day=day,
                         hit_parent=len(best&set(a))/2,hit_new=len(best&set(b))/2,
                         pair_parent=r[a].mean(),pair_new=r[b].mean()))
    return duels,pd.DataFrame(rows)


def forecasts():
    tests=[];all_duels=[];all_ranks=[]
    for parent,m in INPUTS:
        d,r=evaluate_predictions(parent,m);all_duels.append(d);all_ranks.append(r)
        for cut in CUTS:
            for name in ('PUNTEGGI.csv.gz','PIANI.csv','CONFRONTI.csv.gz'):
                a=read(WORK/'full'/parent/m/name);b=read(WORK/cut/parent/m/name)
                pd.testing.assert_frame_equal(a[a.day<=cut].reset_index(drop=True),b,check_exact=True)
                tests.append(dict(parent=parent,market=m,cut=cut,test=name,rows=len(b)))
    duels=pd.concat(all_duels,ignore_index=True)
    stats=[];calibration=[]
    for (parent,m),g in duels.groupby(['parent','market']):
        common=g[g['mode']=='GENITORE']
        scored=common[common.valid & common.actual_close21_log.notna()]
        coverage=scored.actual_close21_log.between(scored.pred_low,scored.pred_high)
        calibration.append(dict(parent=parent,market=m,n=len(scored),coverage=coverage.mean(),
                                predicted_sd=scored.sd_return.mean(),median_se=scored.se_mean.median()))
        for arm in ARMS:
            for source,events,flag in [('COMUNE',common,'would_'+arm),('PERCORSO',g[g['mode']==arm],'blocked')]:
                complete=events[events.switch_net_log.notna()]
                valid=complete[complete.valid]
                blocked=complete[complete[flag]]
                accepted=valid[~valid[flag]]
                stats.append(dict(parent=parent,market=m,arm=arm,source=source,total_pairs=len(events),
                  with_outcome=len(complete),valid_scored=len(valid),blocked=len(blocked),
                  avoided_bad=(blocked.switch_net_log<0).sum(),missed_good=(blocked.switch_net_log>0).sum(),
                  equal=(blocked.switch_net_log==0).sum(),accepted_bad=(accepted.switch_net_log<0).sum(),
                  accepted_good=(accepted.switch_net_log>0).sum(),accepted_without_estimate=(~complete.valid).sum(),
                  ret_hold_minus_switch_log_mean=-blocked.switch_net_log.mean(),
                  ret_hold_minus_switch_log_sum=-blocked.switch_net_log.sum()))
    rank=pd.concat(all_ranks,ignore_index=True)
    save(duels,OUT/'CAMBI_INDIVIDUALI.csv.gz');save(pd.DataFrame(stats),OUT/'CAMBI.csv')
    save(pd.DataFrame(calibration),OUT/'COPERTURA.csv');save(rank,OUT/'TOP2_MENSILE.csv.gz')
    save(rank.groupby(['parent','market','arm']).agg(months=('day','size'),hit_parent=('hit_parent','mean'),
         hit_new=('hit_new','mean'),pair_parent=('pair_parent','mean'),pair_new=('pair_new','mean')).reset_index(),OUT/'TOP2.csv')
    return tests


def nav(folder,bps):
    d=read(folder/'NAV.csv.gz').query("method=='U76' and bps==@bps")
    return d.set_index(pd.to_datetime(d.date)).nav


def indices(n):
    rng=np.random.default_rng(8101)
    starts=rng.integers(0,n,(10000,(n+5)//6))
    return ((starts[:,:,None]+np.arange(6))%n).reshape(10000,-1)[:,:n]


def account_results():
    rows=[];monthly=[];checks=[];buys=[];boot_by_fee={15:[],30:[]};joint=[]
    for par,scope,m in PRIMARY+ATTR:
        base=parent_folder(par,m)
        primary=(par,scope,m) in PRIMARY
        arms=(*ARMS,'GENITORE') if primary else ('AVVERSO',)
        for v in arms:
            path=WORK/'accounts'/par/scope/v/m
            buys.append(read(path/'CONTROLLO.csv'))
            if v=='GENITORE':
                for name in ('NAV.csv.gz','ORDINI.csv.gz','PIANI_15.csv','PIANI_30.csv'):
                    a=read(path/name);b=read(base/name);pd.testing.assert_frame_equal(a,b,check_exact=True)
                    checks.append(dict(parent=par,scope=scope,market=m,cut='intero',test='genitore_'+name,rows=len(a)))
                continue
            for bps in (15,30):
                if scope=='LOCALE':
                    x=read(path/f'PIANI_{bps}.csv');y=read(base/f'PIANI_{bps}.csv')
                    cols=['date','us_a','us_b']
                    pd.testing.assert_frame_equal(x[cols],y[cols],check_exact=True)
                s,r=nav(path,bps),nav(base,bps)
                assert s.index.equals(r.index)
                for tag,start in [('INTERO','2020-01-02'),('RECENTE','2026-07-01')]:
                    a,b=s.loc[start:],r.loc[start:]
                    dates=list(a.groupby(a.index.to_period('M')).head(1).index)+[a.index[-1]]
                    x=np.diff(np.log(a.loc[dates]));y=np.diff(np.log(b.loc[dates]));d=x-y
                    power=365.25/(dates[-1]-dates[0]).days
                    ann=lambda t:np.expm1(t*power)
                    delta=ann(x.sum())-ann(y.sum())
                    if tag=='INTERO':
                        ix=indices(len(x))
                        boot=ann(x[ix].sum(axis=1))-ann(y[ix].sum(axis=1))
                        lo,hi=np.quantile(boot,[.025,.975])
                        if primary and v=='AVVERSO':
                            boot_by_fee[bps].append((par,scope,m,delta,boot))
                        monthly.extend(dict(parent=par,scope=scope,market=m,arm=v,bps=bps,
                                       start=left,end=right,delta_log=k) for left,right,k in zip(dates,dates[1:],d))
                    else:
                        lo=hi=np.nan
                    rows.append(dict(parent=par,scope=scope,market=m,arm=v,bps=bps,period=tag,
                                     cagr_parent=ann(y.sum()),cagr=ann(x.sum()),delta=delta,lo=lo,hi=hi,
                                     total_parent=b.iloc[-1]/b.iloc[0]-1,total=a.iloc[-1]/a.iloc[0]-1,
                                     dd_parent=(b/b.cummax()-1).min(),dd=(a/a.cummax()-1).min(),
                                     without_best=ann(x.sum()-d.max())-ann(y.sum()),best=dates[d.argmax()],
                                     positive_months=(d>.001).sum(),negative_months=(d<-.001).sum()))
            if v=='AVVERSO' and primary:
                for cut in CUTS:
                    n,o=check_prefix(path,WORK/'prefix'/cut/par/scope/v/m,cut)
                    checks.extend(dict(parent=par,scope=scope,market=m,cut=cut,test=kind,rows=num)
                                  for kind,num in [('nav',n),('ordini',o)])
    for fee,items in boot_by_fee.items():
        values=np.column_stack([t[-1] for t in items]);point=np.array([t[-2] for t in items])
        se=np.std(values,axis=0,ddof=1);nonzero=se>1e-12
        z=np.quantile(np.max(np.abs((values[:,nonzero]-point[nonzero])/se[nonzero]),axis=1),.95) if nonzero.any() else 0
        for i,(par,scope,m,d,_) in enumerate(items):
            joint.append(dict(parent=par,scope=scope,market=m,bps=fee,delta=d,low=d-z*se[i],high=d+z*se[i]))
    save(pd.DataFrame(rows),OUT/'CONTI.csv');save(pd.DataFrame(monthly),OUT/'CONTRIBUTI_MENSILI.csv.gz')
    save(pd.DataFrame(joint),OUT/'INTERVALLI_SIMULTANEI.csv')
    save(pd.concat(buys,ignore_index=True),OUT/'VERIFICA_ACQUISTI.csv')
    return checks


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--solo-segnali',action='store_true');args=p.parse_args()
    OUT.mkdir(exist_ok=True,parents=True)
    checks=forecasts()
    if not args.solo_segnali:
        checks+=account_results()
    save(pd.DataFrame(checks),OUT/'CONTROLLI.csv')
