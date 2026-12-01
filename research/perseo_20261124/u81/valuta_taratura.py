"""Score frozen calibrated distributions, then summarize separately the trading consequences."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import stdtr,logsumexp
from scipy.stats import norm,t
from taratura import FIX,MODES
from segnali import HERE,HURDLE,HORIZON,save
from valuta81 import PRIMARY,WORK,CUTS,OUT,read,indices,nav,parent_folder,check_prefix

ROOT=WORK/'calibrati'
METHODS=('FISSO','SOLO_SCALA','NULLO','TARATO')


def predictive_evaluation():
    output=[];traces=[];checks=[];veto_stats=[];summary=[]
    for parent,_,market in PRIMARY:
        folder=ROOT/'full'/parent/market
        for cut in CUTS:
            for filename in ['CONFRONTI.csv.gz','PIANI.csv','PUNTEGGI.csv.gz']:
                full=read(folder/filename);short=read(ROOT/cut/parent/market/filename)
                pd.testing.assert_frame_equal(full[full.day<=cut].reset_index(drop=True),short,check_exact=True)
                checks.append(dict(parent=parent,market=market,cut=cut,test=filename,rows=len(short)))
        duels=read(folder/'CONFRONTI.csv.gz').query("mode=='GENITORE'")
        dated=duels[duels.valid]
        assert (dated.last_train_end<dated.signal).all() and (dated.signal<dated.day).all()
        assert (dated.blocks>=12).all()
        with np.load(Path('work76')/f'{market}_quotes.npz') as data:
            dates=pd.DatetimeIndex(data['dates']);names=data['names']
            close=pd.DataFrame(data['C'],index=dates,columns=names)
            op=pd.DataFrame(data['O'],index=dates,columns=names)
        plan=read(folder/'PIANI.csv')
        days=sorted(plan.day.unique());after=dict(zip(days,days[1:]))
        nets=[]
        for row in duels.itertuples():
            symbols=[row.entrant,row.previous]
            mature=after.get(row.day)
            if mature is None:
                open_net=np.nan
            else:
                r=op.loc[mature,symbols]/op.loc[row.day,symbols]
                open_net=np.log(r.iloc[0]/r.iloc[1])-HURDLE
            nets.append(open_net)
            if not row.valid:
                continue
            j=dates.get_loc(pd.Timestamp(row.signal))+HORIZON
            if j>=len(dates):
                continue
            ratio=close.loc[dates[j],symbols]/close.loc[row.signal,symbols]
            y=np.log(ratio.iloc[0]/ratio.iloc[1])
            if not np.isfinite(y):
                continue
            w=np.array([getattr(row,'w'+str(i)) for i in range(10)])
            mu=np.array([getattr(row,'mu'+str(i)) for i in range(10)])
            sd=np.array([getattr(row,'s'+str(i)) for i in range(10)])
            assert np.isclose(w.sum(),1)
            common=dict(parent=parent,market=market,day=row.day,signal=row.signal,entrant=row.entrant,previous=row.previous,
                        horizon_end=dates[j],actual=y,open_net=open_net,blocks=row.blocks,trend=row.prob_trend,
                        half_if_trend=row.half_if_trend,scale=row.scale_variance,last_train_end=row.last_train_end)
            for name in METHODS:
                if name=='FISSO':
                    mean=row.fixed_mu
                    dist=norm(loc=mean,scale=row.fixed_sd)
                    logscore=dist.logpdf(y);prob=dist.sf(HURDLE);low,high=dist.ppf([.1,.9])
                elif name=='TARATO':
                    mean=w@mu
                    good=w>0
                    logscore=logsumexp(np.log(w[good])+t.logpdf(y,row.df,loc=mu[good],scale=sd[good]))
                    prob=w@stdtr(row.df,(mu-HURDLE)/sd);low,high=row.pred_low,row.pred_high
                else:
                    i=FIX if name=='SOLO_SCALA' else 0
                    mean=mu[i];dist=t(row.df,loc=mean,scale=sd[i])
                    logscore=dist.logpdf(y);prob=dist.sf(HURDLE);low,high=dist.ppf([.1,.9])
                output.append(dict(common,method=name,mean=mean,low=low,high=high,win_probability=prob,
                                   logscore=logscore,brier=(prob-int(y>HURDLE))**2,error=mean-y,
                                   abs_error=abs(mean-y),squared_error=(mean-y)**2,coverage=low<=y<=high,width=high-low))
        duels['open_net']=nets
        for arm in MODES:
            with_outcomes=duels[duels.open_net.notna()]
            blocked=with_outcomes[with_outcomes['would_'+arm]]
            veto_stats.append(dict(parent=parent,market=market,arm=arm,n_original=len(duels),
                              with_outcome=len(with_outcomes),calibrated_with_outcome=with_outcomes.valid.sum(),
                              blocked=len(blocked),avoided_bad=(blocked.open_net<0).sum(),
                              missed_good=(blocked.open_net>0).sum(),mean_veto_benefit=-blocked.open_net.mean()))
        for row in duels.itertuples():
            traces.append(dict(parent=parent,market=market,day=row.day,entrant=row.entrant,previous=row.previous,
                     blocks=row.blocks,ready=row.valid,trend=row.prob_trend,prob_disadvantage=row.prob_disadvantage,
                     open_net=row.open_net,last_train_end=row.last_train_end))
    events=pd.DataFrame(output)
    for (p,m),g in events.groupby(['parent','market']):
        base=g[g.method=='FISSO'].logscore.to_numpy()
        null=g[g.method=='NULLO'].logscore.to_numpy()
        for method,s in g.groupby('method'):
            months=pd.to_datetime(s.day).dt.to_period('M')
            delta=s.logscore.to_numpy()-base
            dnull=s.logscore.to_numpy()-null
            frame=pd.DataFrame(dict(delta=delta,dnull=dnull,month=months.to_numpy()))
            b=frame.groupby('month').agg(n=('delta','size'),x=('delta','sum'),z=('dnull','sum'))
            b=b.reindex(pd.period_range(b.index.min(),b.index.max(),freq='M'),fill_value=0)
            ix=indices(len(b));den=b.n.to_numpy()[ix].sum(1)
            keep=den>0
            boot=b.x.to_numpy()[ix].sum(1)[keep]/den[keep]
            vs_null=b.z.to_numpy()[ix].sum(1)[keep]/den[keep]
            lo,hi=np.quantile(boot,[.025,.975]);lo_n,hi_n=np.quantile(vs_null,[.025,.975])
            summary.append(dict(parent=p,market=m,method=method,n=len(s),months=months.nunique(),first=s.day.min(),last=s.day.max(),
                         mae=s.abs_error.mean(),rmse=np.sqrt(s.squared_error.mean()),bias=s.error.mean(),
                         coverage=s.coverage.mean(),width=s.width.mean(),brier=s.brier.mean(),
                         logscore=s.logscore.mean(),delta_logscore=delta.mean(),low=lo,high=hi,
                         delta_vs_null=dnull.mean(),null_low=lo_n,null_high=hi_n,
                         median_blocks=s.blocks.median(),median_trend=s.trend.median(),
                         median_half_cond=s.half_if_trend.median(),median_variance_scale=s.scale.median()))
    save(events,OUT/'PREVISIONI_TARATE.csv.gz');save(pd.DataFrame(summary),OUT/'QUALITA_TARATURA.csv')
    save(pd.DataFrame(veto_stats),OUT/'CAMBI_TARATI.csv');save(pd.DataFrame(traces),OUT/'TARATURA_PER_DUELLO.csv.gz')
    return checks


def economic():
    stats=[];checks=[];audits=[]
    for parent,scope,m in PRIMARY:
        ref=parent_folder(parent,m)
        for arm in MODES:
            folder=ROOT/'accounts'/parent/scope/arm/m
            audits.append(read(folder/'CONTROLLO.csv'))
            for bps in (15,30):
                s=nav(folder,bps);r=nav(ref,bps)
                assert s.index.equals(r.index)
                if scope=='LOCALE':
                    cols=['date','us_a','us_b']
                    pd.testing.assert_frame_equal(read(folder/f'PIANI_{bps}.csv')[cols],read(ref/f'PIANI_{bps}.csv')[cols],check_exact=True)
                for tag,start in [('INTERO','2020-01-02'),('RECENTE','2026-07-01')]:
                    a,b=s.loc[start:],r.loc[start:]
                    dates=list(a.groupby(a.index.to_period('M')).head(1).index)+[a.index[-1]]
                    x=np.diff(np.log(a.loc[dates]));y=np.diff(np.log(b.loc[dates]))
                    factor=365.25/(dates[-1]-dates[0]).days
                    ann=lambda z:np.expm1(z*factor)
                    if tag=='INTERO':
                        ix=indices(len(x))
                        boot=ann(x[ix].sum(1))-ann(y[ix].sum(1))
                        lo,hi=np.quantile(boot,[.025,.975])
                    else:
                        lo=hi=np.nan
                    stats.append(dict(parent=parent,scope=scope,market=m,arm=arm,bps=bps,period=tag,
                             cagr_parent=ann(y.sum()),cagr=ann(x.sum()),delta=ann(x.sum())-ann(y.sum()),low=lo,high=hi,
                             without_best=ann(x.sum()-(x-y).max())-ann(y.sum()),maxdd=(a/a.cummax()-1).min(),
                             dd_parent=(b/b.cummax()-1).min(),total=a.iloc[-1]/a.iloc[0]-1,total_parent=b.iloc[-1]/b.iloc[0]-1))
            if arm=='TARATO':
                for cut in CUTS:
                    n,o=check_prefix(folder,ROOT/'prefix'/cut/parent/scope/arm/m,cut)
                    checks.extend(dict(parent=parent,market=m,cut=cut,test=key,rows=num) for key,num in [('NAV',n),('ORDINI',o)])
    save(pd.DataFrame(stats),OUT/'CONTI_TARATI.csv');save(pd.concat(audits,ignore_index=True),OUT/'ACQUISTI_VERIFICATI_TARATURA.csv')
    return checks


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--solo-segnali',action='store_true');a=p.parse_args()
    checks=predictive_evaluation()
    if not a.solo_segnali:
        checks+=economic()
    save(pd.DataFrame(checks),OUT/'CONTROLLI_TARATURA.csv')
