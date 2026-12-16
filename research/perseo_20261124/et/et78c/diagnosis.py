"""Descriptive cross-checks of frozen ET76–78. No re-estimation."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
H=Path(__file__).resolve().parent
P=H.parent/'et76'
O=H/'out'
M=['USA','EU','TR']
D=['MARGINE','DOPPIO','DUE']
def rd(name,root=P/'out'):
    return pd.read_csv(root/(name+'.csv'),float_precision='round_trip')
def save(rows,name):
    f=pd.DataFrame(rows)
    f.to_csv(O/(name+'.csv'),index=False,float_format='%.17g')
    return f
def diagnose():
    details=rd('detail')
    accounts=rd('accounts')
    month=rd('monthly')
    assert len(details)==174 and len(accounts)==324
    assert len(rd('parity'))==60 and rd('parity').max_order_error.max()<1e-7 and rd('parity').max_nav_error.max()<2e-6
    out=[];stages=[];effect=[]
    for m in M:
        d=details[details.market==m].sort_values('month')
        assert list(d.month)==list(pd.period_range('2022-01','2026-10',freq='M').astype(str))
        assert np.all(d.known<d.date) and np.all(d.last_end<d.date)
        assert np.array_equal(d.MARGINE,d.gain>0) and np.array_equal(d.DOPPIO,d.MARGINE&(d.p>.5))
        assert np.array_equal(d.DUE,d.DOPPIO&(d.joint>=375))
        a=accounts[accounts.market==m].set_index(['rule','year','scenario'])
        q=month[(month.market==m)&(month.scenario=='base')&(month.month>='2022-01')].pivot(index='month',columns='rule',values='logret')
        assert len(q)==58
        assert np.all(abs(d.total)>1e-9)
        pos=d.total>0
        assert np.isclose(d.correct.sum(),(pos==d.MARGINE).sum())
        err=(d.gain-d.total)**2
        out.append(dict(market=m,n=len(d),positive=pos.sum(),correct=d.correct.sum(),always_no=(~pos).sum(),
            rho=spearmanr(d.gain,d.total).statistic,mse=err.mean(),mse_zero=(d.total**2).mean(),
            delta_mse_pct=100*(err.sum()/(d.total**2).sum()-1),brier=((d.p-pos.astype(float))**2).mean(),
            predicted_probability=d.p.mean(),real_fraction=pos.mean()))
        for name,flag in [('MARGINE',d.MARGINE),('DOPPIO',d.DOPPIO),('DUE',d.DUE),
                          ('veto_prob',d.MARGINE&~d.DOPPIO),('veto_stab',d.DOPPIO&~d.DUE),('no_margin',~d.MARGINE)]:
            s=d[flag]
            stages.append(dict(market=m,group=name,n=len(s),positive=(s.total>0).sum(),negative=(s.total<0).sum(),
                mean_pp=s.total.mean(),median_pp=s.total.median(),first_pp=s['first'].mean(),rest_pp=s.rest.mean(),
                best_month=s.loc[s.total.idxmax(),'month'] if len(s) else '',best_pp=s.total.max(),
                worst_month=s.loc[s.total.idxmin(),'month'] if len(s) else '',worst_pp=s.total.min()))
        for r in D:
            u=a.loc[r,2022,'base'];v=a.loc['E14',2022,'base']
            assert abs(np.expm1(q[r].sum()/u.elapsed)-u.cagr)<1.e-10
            diff=q[r]-q.E14
            values={}
            for sc in ['base','cost','lag','joint']:
                values[sc+'_pp']=100*(a.loc[r,2022,sc].cagr-a.loc['E14',2022,sc].cagr)
            effect.append(dict(market=m,rule=r,cagr_pct=100*u.cagr,e14_pct=100*v.cagr,
               mdd_pct=u.mdd*100,e14_mdd_pct=v.mdd*100,extra_orders=u.orders-v.orders,
               **values,from_2024_pp=100*(a.loc[r,2024,'base'].cagr-a.loc['E14',2024,'base'].cagr),
               years_positive=(diff.groupby(diff.index.str[:4]).sum()>1e-10).sum(),
               log_ex_top3_pp=1200*diff.sort_values().iloc[:-3].mean()))
    for v,k in [(out,'forecast'),(stages,'stages'),(effect,'account_effect')]:
        print(save(v,k).round(5).to_string(index=False))
if __name__=='__main__': diagnose()
