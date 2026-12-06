"""Attribuisce il divario TR ai titoli e alle commissioni alle stesse aperture."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from prova import PROJECT,OUT,metadata,save


def account(nav,orders,marks,notional):
    tickers=pd.Index(sorted(orders.ticker.unique()))
    units=orders.assign(delta=orders[notional]/orders.price).pivot_table(index='date',columns='ticker',values='delta',aggfunc='sum')
    amounts=orders.pivot_table(index='date',columns='ticker',values=notional,aggfunc='sum')
    def grid(x):
        return x.reindex(index=nav.index,columns=tickers).fillna(0.)
    post=grid(units).cumsum()
    pre=post.shift(1,fill_value=0.)
    fee=orders.groupby('date').fee.sum().reindex(nav.index).fillna(0)
    px=marks.reindex(index=nav.index,columns=tickers)
    before=pre*px
    after=post*px.shift(-1)
    assert not (px.isna()&(pre>1e-7)).any().any()
    assert not (px.shift(-1).iloc[:-1].isna()&(post.iloc[:-1]>1e-7)).any().any()
    pnl=after.fillna(0.)-before.fillna(0.)-grid(amounts)
    pnl['fee']=-fee
    pnl=pnl.iloc[:-1]
    change=nav.diff().shift(-1).iloc[:-1]
    np.testing.assert_allclose(pnl.sum(axis=1),change,atol=.00005,rtol=0.)
    pct=change/nav.iloc[:-1]
    factor=np.log1p(pct).div(pct.replace(0,np.nan)).fillna(1.)
    return pnl.div(nav,axis=0).mul(factor,axis=0).iloc[:-1],pre,post


def run(cache):
    def load(path):return pd.read_csv(path,parse_dates=['date'])
    old=load(PROJECT/'u90/risultati/NAV_TR.csv.gz').query("method=='MOMENTUM_2020' and bps==15 and lag==0 and date<='2026-11-02'").set_index('date').nav
    new=load(OUT/'nav_TR.csv.gz').query("method=='INTRAMESE' and bps==15 and lag==0").set_index('date').nav
    assert old.index.equals(new.index)
    oj=load(PROJECT/'u90/risultati/ORDINI_TR.csv.gz').query("method=='MOMENTUM_2020' and bps==15 and lag==0 and date<'2026-11-02'")
    nj=load(OUT/'ordini_TR.csv.gz').query("method=='INTRAMESE' and date<'2026-11-02'")
    f=PROJECT/'u87_esecuzione'
    marks=pd.concat([load(f/'NASTRO_STORIA.csv.gz').query("market=='TR' and date<'2026-07-01'"),
                     load(f/'NASTRO_CODA_TR.csv.gz').query("date>='2026-07-01'")]).pivot(index='date',columns='ticker',values='mark')
    with np.load(cache/'TR.npz') as bars:
        ids=pd.Index(bars['names']); dates=pd.DatetimeIndex(bars['dates']);ti=pd.Index(nj.ticker.unique())
        op,cl=(pd.DataFrame(bars[k][:,ids.get_indexer(ti)],columns=ti,index=dates) for k in ('open','close'))
    op=op.fillna(cl.ffill().shift())
    o,opre,opost=account(old,oj,marks,'signed_notional')
    n,npre,_=account(new,nj,op,'notional')
    d=o.drop(columns='fee').subtract(n.drop(columns='fee'),fill_value=0.)
    charges=o.fee-n.fee
    fam=metadata('TR').family
    report=[]
    for day,row in d.iterrows():
        held=opre.columns[opre.loc[day]>1e-7]
        same=pd.Index([])
        if len(held)==1:
            same=row.index[row.index.map(fam).isin([fam[held[0]]])]
        kept=row.reindex(same).sum()
        wold=wnew=np.nan
        if len(held)==1:
            wold=opre.at[day,held[0]]*marks.at[day,held[0]]/old.at[day]
            local=npre.columns.intersection(same)
            wnew=float((npre.loc[day,local]*op.loc[day,local]).sum()/new.at[day])
        report.append(dict(date=day,old_count=len(held),new_count=(npre.loc[day]>1e-7).sum(),
              solitary=held[0] if len(held)==1 else '',same_after=set(held)==set(opost.columns[opost.loc[day]>1e-7]),
              source_weight_before=wold,local_weight_before=wnew,sole_pnl_log_gap=kept,other_pnl_log_gap=row.sum()-kept,fee_log_gap=charges[day],gap=row.sum()+charges[day]))
    g=pd.DataFrame(report)
    np.testing.assert_allclose(g.gap,(np.log(old).diff()-np.log(new).diff()).shift(-1).dropna(),atol=2e-8,rtol=0)
    save(g,OUT/'contributi_tr.csv.gz')
    print(g.groupby('old_count')[['sole_pnl_log_gap','other_pnl_log_gap','fee_log_gap','gap']].sum().round(4))
    print(g[g.old_count.eq(1)].groupby('new_count').gap.agg(['sum','size']).round(4))


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);run(a.parse_args().cache)
