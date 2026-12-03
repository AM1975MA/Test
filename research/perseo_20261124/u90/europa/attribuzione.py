"""Confronto storico U90 fra panieri e attribuzione esatta dai singoli ordini."""
from io import BytesIO
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = PROJECT / 'u90/risultati'
NATIVE = PROJECT / 'u87_esecuzione'
MARKETS = ('USA', 'EU', 'TR')


def dated(path):
    return pd.read_csv(path, parse_dates=['date'], float_precision='round_trip')


def cagr(series):
    return (series.iloc[-1]/series.iloc[0])**(365.2425/(series.index[-1]-series.index[0]).days)-1


def write(rows, filename):
    pd.DataFrame(rows).to_csv(HERE / filename, index=False, float_format='%.12g')


def instrument_info():
    eu_us = pd.read_csv(PROJECT / 'u69/FAMIGLIE.csv')
    repo = PROJECT.parents[1]
    path = PROJECT.relative_to(repo) / 'u64/results/CATALOGO_TR.csv'
    tr = pd.read_csv(BytesIO(subprocess.check_output(['git', '-C', str(repo), 'show', f'HEAD:{path}'])))
    tr = tr.drop_duplicates('isin').set_index('isin')
    return eu_us, tr


def audit_account(market, nav, base_marks, catalog, tr):
    tail = dated(NATIVE / f'NASTRO_CODA_{market}.csv.gz')
    prices = pd.concat([base_marks.query("market == @market and date < '2026-07-01'"), tail])
    marks = prices.pivot(index='date', columns='ticker', values='mark')
    ledger = dated(OUT / f'ORDINI_{market}.csv.gz').query("method=='MOMENTUM_2020' and bps==15 and lag==0")
    assert ledger.date.isin(nav.index[:-1]).all()
    ledger = ledger.assign(units=ledger.signed_notional/ledger.price)
    def flows(field):
        return ledger.pivot_table(index='date',columns='ticker',values=field,aggfunc='sum').reindex(nav.index).fillna(0.)
    notional = flows('signed_notional')
    fees = ledger.groupby('date').fee.sum().reindex(nav.index,fill_value=0.)
    units_before = flows('units').cumsum().shift(1,fill_value=0.)
    marks = marks.reindex(index=nav.index,columns=units_before.columns)
    assert ((units_before.abs()<1e-7) | np.isfinite(marks)).all().all()
    values = (units_before*marks).fillna(0.)
    cash = 10000.-(notional.sum(axis=1)+fees).cumsum().shift(1,fill_value=0.)
    error = (values.sum(axis=1)+cash-nav).abs().max()
    assert error < 1e-5
    pnl = (values.shift(-1)-values-notional).iloc[:-1].copy()
    pnl['COSTI'] = -fees.iloc[:-1]
    r = nav.shift(-1).iloc[:-1]/nav.iloc[:-1]-1
    np.testing.assert_allclose(pnl.sum(axis=1),nav.diff().shift(-1).iloc[:-1],atol=2e-6,rtol=0.)
    # Link every contribution to the account log-return; columns add exactly over time.
    k = pd.Series(1., index=r.index)
    mask = r.ne(0.)
    k.loc[mask] = np.log1p(r[mask])/r[mask]
    daily_log = pnl.mul(k/nav.iloc[:-1],axis=0)
    linked = daily_log.sum(axis=0)
    by_year = daily_log.groupby(daily_log.index.year).sum().rename_axis(index='anno',columns='ticker')
    annual_contribution = (100*by_year).stack().rename('log_pp').reset_index().assign(market=market)
    np.testing.assert_allclose(linked.sum(),np.log(nav.iloc[-1]/nav.iloc[0]),atol=1e-9,rtol=0.)
    years = (nav.index[-1]-nav.index[0]).days/365.2425
    eu_isins = set(catalog.loc[catalog.market.eq('EU'),'isin'].dropna())
    local = catalog[catalog.market.eq(market)].set_index('ticker')
    labels = []
    for t, val in linked.items():
        isin = t if market=='TR' and t!='COSTI' else (local.at[t,'isin'] if t in local.index else '')
        desc = (tr.at[isin,'product_name'] if isin in tr.index else
                local.at[t,'family'] if t in local.index else '')
        labels.append(dict(market=market,ticker=t,isin=isin,descrizione=desc,
                           stesso_isin_catalogo_eu=bool(isin in eu_isins),log_annuo_pp=100*val/years))
    return labels, annual_contribution, dict(cash_pre_medio=(cash/nav).iloc[1:].mean(),ordini=len(ledger),errore_nav=error)


def main():
    benchmarks = dated(PROJECT/'u75/BENCHMARK.csv.gz')
    baseline = dated(NATIVE/'NAV_STORIA.csv.gz')
    marks = dated(NATIVE/'NASTRO_STORIA.csv.gz')
    catalog, tr = instrument_info()
    protection = dated(PROJECT/'u75/PIANI.csv').query("method=='CONFERMA'")
    output, annual, contributions, annual_pnl, months = [], [], [], [], []
    for market in MARKETS:
        curves = dated(OUT/f'NAV_{market}.csv.gz').query("bps==15 and lag==0").pivot(index='date',columns='method',values='nav')
        nav = curves.MOMENTUM_2020
        old = baseline.query("market==@market").pivot(index='date',columns='method',values='nav')
        assert old.index.equals(curves.index)
        np.testing.assert_allclose(curves.U75,old.U75,rtol=0.,atol=2e-6)
        bench = benchmarks.query('market==@market').set_index('date').open
        assert nav.index.equals(bench.index)
        assert nav.index[0]==pd.Timestamp('2020-01-02') and nav.index[-1]==pd.Timestamp('2026-11-13')
        assert nav.iloc[0]==10000.
        pieces, annual_pieces, audit = audit_account(market,nav,marks,catalog,tr)
        annual_pnl.append(annual_pieces)
        local_protection = protection[protection.market.eq(market)].set_index('date')
        audit['rotazioni_riserva'] = int((local_protection.u44<1).sum())
        contributions.extend(pieces)
        frame = pd.DataFrame(dict(U44=old.U44,U75=curves.U75,U90=nav,benchmark=bench))
        dd = nav/nav.cummax()-1
        floor = dd.idxmin()
        output.append(dict(market=market,inizio=nav.index[0],fine=nav.index[-1],capitale_finale=nav.iloc[-1],
                           rendimento_totale=nav.iloc[-1]/nav.iloc[0]-1,maxdd=dd.min(),
                           picco_pre_dd=nav.loc[:floor].idxmax(),minimo_dd=floor,
                           **{f'cagr_{col}':cagr(frame[col]) for col in frame},**audit))
        boundaries = list(nav.groupby(nav.index.year).head(1).index)+[nav.index[-1]]
        for left,right in zip(boundaries,boundaries[1:]):
            cumulative = frame.loc[right]/frame.loc[left]-1
            annual.append(dict(market=market,anno=left.year,inizio=left,fine=right,**cumulative.to_dict()))
        calendar = dated(OUT/f'SEGNALI_{market}.csv').set_index('date')
        rotation = list(calendar.index)+[nav.index[-1]]
        for left,right in zip(rotation,rotation[1:]):
            r = frame.loc[right]/frame.loc[left]-1
            months.append(dict(market=market,date=left,end=right,**r.to_dict(),
                               coppia=calendar.loc[left,['a','b']].notna().all(),
                               riponderato=calendar.at[left,'days_with_new_weights']>0))
    write(output,'conti.csv')
    write(annual,'anni.csv')
    write(contributions,'contributi_etf.csv')
    write(months,'mesi.csv')
    annual_details = pd.concat(annual_pnl,ignore_index=True)
    write(annual_details[annual_details.log_pp.abs()>1e-10],'contributi_annuali.csv')
    accounts = pd.DataFrame(output).set_index('market')
    breakdown = []
    for other in ('USA','TR'):
        gap = {
            version: accounts.at[other,'cagr_'+version]-accounts.at['EU','cagr_'+version] for version in ('U44','U75','U90')}
        steps = [gap['U44'], gap['U75']-gap['U44'], gap['U90']-gap['U75']]
        np.testing.assert_allclose(sum(steps), gap['U90'])
        breakdown.append(dict(confronto=other+' meno EU',divario_base_U44=steps[0],
                              effetto_riserva_U75=steps[1],effetto_pesi_U90=steps[2],divario_finale=gap['U90']))
    write(breakdown,'divari.csv')


if __name__ == '__main__':
    main()
