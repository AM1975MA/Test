"""Confronto diretto fra i conti U69/U70 congelati e il conto storico U44."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

from conti import HERE, drawdown, valuation_path
from riscontro import historical_u44


def compare(inputs,out):
    reference=historical_u44(inputs,out)
    ledger=pd.read_csv(out/'NAV_GIORNALIERO.csv.gz',parse_dates=['date'])
    returns=pd.read_csv(out/'MESI.csv.gz',parse_dates=['entry','exit']).query('bps==15 and lag==0')
    main=pd.read_csv(out/'SINTESI.csv').query("bps==15 and lag==0 and period=='34_MESI'").set_index(['market','model'])
    cut=pd.Timestamp("2026-07-01")
    rows=[]; months=[]; sensitivity=[]
    picks={'USA':'BASE','EU':'GRUPPI_GEN','TR':'ANALOGHI_GEN'}
    for (market,model),frame in ledger.groupby(['market','model']):
        nav44=reference[market]
        candidate=frame.sort_values('date').set_index('date',drop=False)
        plan=returns[(returns.market==market)&(returns.model==model)].sort_values('entry')
        tag=dict(market=market,model=model,candidato_U69=picks[market]==model)
        # Revalue at the first common available date on/after a decision if one
        # calendar omits it. Keep the explicit original and common dates in output.
        endpoints=pd.DatetimeIndex([*plan.entry,plan.exit.iloc[-1]])
        common=candidate.index.intersection(nav44.index)
        aligned=common[common.searchsorted(endpoints)]
        assert aligned.is_unique and len(aligned)==35 and aligned[0]==endpoints[0] and aligned[-1]==endpoints[-1]
        a=candidate.loc[aligned,'pre'].to_numpy()
        b=nav44.loc[aligned].to_numpy()
        r=a[1:]/a[:-1]-1
        ref=b[1:]/b[:-1]-1
        excess=np.log1p(r)-np.log1p(ref)
        for i in range(len(r)):
            months.append(dict(**tag,planned=endpoints[i],start=aligned[i],end=aligned[i+1],month_return=r[i],u44_return=ref[i],delta_return=r[i]-ref[i]))
        years=(aligned[-1]-aligned[0]).days/365.25
        best=np.argsort(-excess,kind='stable')[:3]
        neutral=r.copy()
        neutral[best]=ref[best]
        neutralized=np.expm1(np.log1p(neutral).sum()/years)
        ix=((np.random.default_rng(7044).integers(0,34,size=(10000,6))[:,:,None]+np.arange(6))%34).reshape(-1,36)[:,:34]
        delta_boot=np.exp(np.log1p(r)[ix].sum(axis=1)/years)-np.exp(np.log1p(ref)[ix].sum(axis=1)/years)
        ci=np.quantile(delta_boot,[.025,.975])
        sensitivity.append(dict(**tag,win_months=(excess>0).sum(),n=len(r),aligned_dates_shifted=int((endpoints!=aligned).sum()),
            biggest3='|'.join(aligned[best].strftime('%Y-%m-%d')),
            cagr_matched3=neutralized,delta_matched3=neutralized-np.expm1(np.log1p(ref).sum()/years),
            delta_cagr_lo=ci[0],delta_cagr_hi=ci[1]))
        for period,first,last in [('34_MESI',endpoints[0],endpoints[-1]),('PRIMI_30',endpoints[0],cut),('LUG_OTT',cut,endpoints[-1])]:
            frame=candidate.loc[first:last]
            u=nav44.loc[first:last]
            assert frame.index[0]==u.index[0]==first and frame.index[-1]==u.index[-1]==last
            ret=frame.pre.iloc[-1]/frame.pre.iloc[0]-1
            r44=u.iloc[-1]/u.iloc[0]-1
            t=(last-first).days/365.25
            ann=np.expm1(np.log1p(ret)/t) if t>=1 else np.nan
            ann44=np.expm1(np.log1p(r44)/t) if t>=1 else np.nan
            endday=drawdown(valuation_path(frame)[0])
            native=drawdown(frame.pre.to_numpy())  # U44 is sampled daily before trading.
            dd44=drawdown(u.to_numpy())
            if period=='34_MESI':
                prior=main.loc[(market,model)]
                np.testing.assert_allclose([prior.cagr,prior.maxdd],[ann,endday],rtol=0,atol=2e-10)
            rows.append(dict(**tag,period=period,start=first,end=last,cagr=ann,cagr_u44=ann44,delta_cagr=ann-ann44,
                             cum=ret,cum_u44=r44,delta_cum=ret-r44,dd_close=endday,dd_u44_open=dd44,
                             delta_dd_close_vs_open=endday-dd44,dd_native_pre=native,delta_dd_native_vs_open=native-dd44,
                             native_time='CLOSE' if market=='TR' else 'OPEN'))
    for filename,records in [('CONFRONTO_U44',rows),('CONFRONTO_U44_MESI',months),('CONFRONTO_U44_ROBUSTEZZA',sensitivity)]:
        pd.DataFrame(records).to_csv(out/(filename+'.csv'),index=False,float_format='%.12g')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--inputs',required=True,type=Path)
    p.add_argument('--out',default=HERE/'results',type=Path)
    a=p.parse_args()
    compare(a.inputs,a.out)
