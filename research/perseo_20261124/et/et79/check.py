"""Audit saved decisions without retraining. All comparisons are simulations."""
from pathlib import Path
import numpy as np,pandas as pd
O=Path(__file__).resolve().parent/'out'
M=['USA','EU','TR']; D=['market','date']; ID=D+['ticker']
def read(k):return pd.read_csv(O/(k+'.csv'),float_precision='round_trip')
def unpack(k):return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(k+'*.csv.gz'))],ignore_index=True)
def save(v,k):pd.DataFrame(v).to_csv(O/(k+'.csv'),index=False,float_format='%.17g')
def audit():
    p=unpack('pred')
    f=read('fit');a=unpack('actions')
    assert len(p)==58244 and not p.duplicated(ID).any() and len(f)==60
    assert a.groupby(D).size().size==174 and len(a)==2619 and not a.duplicated(D+['action']).any()
    assert (a.latest_sel.isna()|(a.latest_sel<a.cut)).all()
    assert len(read('prefix'))==18 and read('prefix').max_change.max()<1e-12
    assert (p.groupby(D)[['local','lasso','mean','ridge','swap','all']].mean().abs().max()<1e-12).all()
    assert p[['forest','logit']].apply(lambda x:x.between(0,1)).all().all()
    assert not p.lasso.ne(0).any()
    assert read('account_checks').nav_diff.max()<2e-6 and len(read('account_checks'))==24
    acts=read('accounts');assert acts.err.max()<1e-7
    z=read('ranking');rh=read('monthly')
    check=[];summary=[]
    for m in M:
        nav=unpack('nav_'+m)
        dd=unpack('decisions_'+m)
        tr=unpack('orders_'+m)
        info=acts[acts.market==m]
        for r in info.itertuples():
            v=nav.loc[nav.date>='2022-01-01',r.key].to_numpy()
            assert np.all(v>0)
            assert abs((v[-1]/v[0])**(1/r.years)-1-r.cagr)<1.e-10
            assert abs(r.maxdd-np.min(v/np.maximum.accumulate(v)-1))<1.e-10
            o=tr[(tr.key==r.key)&(tr.date>='2022-01-01')]
            assert len(o)==r.orders and abs(o.fee.sum()-r.fees)<1e-7
            impact=.0015 if r.scenario in ['base','lag'] else .003
            assert abs(o.fee-1-o.notional.abs()*impact).max()<1e-7
        idx=lambda rule:z[(z.market==m)&(z.model==rule)].sort_values('month')
        rr=idx('ridge');orig=idx('orig')
        assert len(rr)==len(orig)
        same=sum({r.first,r.second}=={o.first,o.second} for r,o in zip(rr.itertuples(),orig.itertuples()))
        assert same==len(rr)
        u=rh.query('market==@m')
        reg=read('ablation_summary').query('market==@m and model=="no2"').iloc[0]
        d=read('duels').query('market==@m').pivot(index='month',columns='model',values='gain')
        x=read('margins').query('market==@m').pivot(index='month',columns='rule',values='error')
        pair=dd.query('key=="selected_base" and action!=0')
        at=read('attribution').query('market==@m and status=="macro"')
        assert abs(at.gap-at.within-at.between).max()<1e-12
        rev=info[(info.omit.isna())&(info.scenario=='base')].set_index('rule')
        summary.append(dict(market=m,n=len(u),r2_ridge=100*(1-u.mse_ridge.mean()/u.mse_zero.mean()),r2_lasso=100*(1-u.mse_lasso.mean()/u.mse_zero.mean()),
            r2_mean=100*(1-u.mse_mean.mean()/u.mse_zero.mean()),brier=u.brier_forest.mean(),logit=u.brier_logit.mean(),complete=len(rr),
            orig_ic=orig.ic.mean(),ridge_ic=rr.ic.mean(),same=same,reversed=(rr['first'].values!=orig['first'].values).sum(),
            ablated=reg.change,ablated_pp=reg.gain*100,swap_n=len(d),swap_all=(d['swap']-d['all']).mean()*100,swap_plan=d['swap'].mean()*100,
            margin_n=len(x),shrink_raw=100*(1-x.selected.mean()/x.raw.mean()),shrink_zero=100*(1-x.selected.mean()/x.zero.mean()),
            actions=len(pair),cheaper=(pair.proposal_cost<0).sum(),raw=rev.loc['raw','cagr']*100,selected=rev.loc['selected','cagr']*100,
            unica=rev.loc['UNICA','cagr']*100,matched=len(at),within=at.within.mean()*100,within_wins=(at.within>0).sum()))
        check.append(dict(market=m,records=len(info),max_ledger_error=info.err.max(),n_forecasts=len(p[p.market==m]),n_paths=nav.shape[1]-1,
                          order_rows=len(tr),decisions=len(dd),omitted=info.omit.notna().sum()))
    assert read('intervals').query('block==6').shape[0]==12
    assert len(read('common_dates'))==25
    save(summary,'summary');save(check,'verification')
    print(pd.DataFrame(summary).round(5).to_string(index=False))
if __name__=='__main__':audit()
