"""Confronta mensile e rientro settimanale sulla stessa sequenza di uscite."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT/'u87'))
import conferma_locale
import riserva

CONTROLS = ['U75', 'mensile', 'settimanale', 'conferma_mensile', 'rientro_settimanale', 'uscite_fisse']


def read_inputs():
    prices = pd.read_csv(PROJECT/'u86/results/BASE_RISERVA.csv.gz', parse_dates=['date'])
    plans = pd.read_csv(PROJECT/'u75/SEGNALI.csv', parse_dates=['date','known','local_known'])
    return prices, plans


def fixed_exits(core, broad, monthly, rotations):
    dates = core.index
    weeks = dates.to_period('W-SUN')
    fast = pd.concat([core.rename('core'), broad.rename('broad')], axis=1).pct_change(5, fill_method=None).shift()
    state = actual = 'piena'
    monthly_open = dates.isin(rotations)
    schedule, episodes = {}, []
    early = False
    for i, day in enumerate(dates):
        previous = actual
        if day in monthly:
            last = state
            _, state = monthly[day]
            if last == 'piena' and state != 'piena':
                episodes.append(dict(start=day, early=pd.NaT, end=pd.NaT, destination=state))
                early = False
            if state == 'piena':
                episodes[-1]['end'] = day
                early = False
            actual = 'piena' if early else state
        elif i and not monthly_open[i] and weeks[i] != weeks[i-1] and actual != 'piena':
            reference = fast.broad.iat[i] if state == 'indice' else 0.
            if np.isfinite(reference) and fast.core.iat[i] > max(0., reference):
                early = True
                actual = 'piena'
                episodes[-1]['early'] = day
        if previous != actual:
            schedule[day] = dates[i-1], actual
    # Economic entries into defense are identical including after any early restoration.
    def entries(changes):
        last = 'piena'
        out = []
        for day, (_, dest) in sorted(changes.items()):
            if last == 'piena' and dest != 'piena':
                out.append(day)
            last = dest
        return out
    assert entries(schedule) == entries(monthly)
    return schedule, pd.DataFrame(episodes, columns=['start','early','end','destination'])


def delay_orders(schedule, dates, lag):
    out = {}
    for d, v in schedule.items():
        i = dates.get_loc(d) + lag
        if i < len(dates):
            out[dates[i]] = v
    return out


def schedules(shadow, local):
    args = shadow.core, shadow.benchmark
    monthly, _ = conferma_locale.signals(*args, local, False, 0)
    fixed, episodes = fixed_exits(*args, monthly, local.date)
    rules = {'U75':{}, 'conferma_mensile':monthly, 'uscite_fisse':fixed}
    rules['rientro_settimanale'], _ = conferma_locale.signals(*args, local, True, 0)
    for freq in ['mensile','settimanale']:
        rules[freq], _ = riserva.decisions(*args, freq, 0)
    return rules, episodes


def books_for(df, plans, rules, bps=15, lag=0):
    parent = riserva.conti.planned(plans, df.index, 'CONFERMA', 0)
    scenario = riserva.conti.Scenario('U87',bps,0)
    return {name: riserva.conti.simulate(df.core, df.benchmark, riserva.combine(parent, delay_orders(rule,df.index,lag)),scenario)
            for name,rule in rules.items()}


def save(frame, name):
    frame.to_csv(HERE/name,index=False,float_format='%.14g',compression={'method':'gzip','mtime':0} if name.endswith('.gz') else None)


def run():
    prices, plans = read_inputs()
    cycles = pd.read_csv(PROJECT/'u73/confronto_completo/MESI.csv',parse_dates=['start','end']).query('model=="U44"')
    rng = np.random.default_rng(8701)
    ix = ((rng.integers(0,82,(5000,14))[:,:,None] + np.arange(6))%82).reshape(5000,-1)[:,:82]
    truth = pd.read_csv(PROJECT/'u86/results/BASE_U75.csv.gz',parse_dates=['date'])
    base_nav = pd.read_csv(PROJECT/'u87/NAV_CONFERMA.csv.gz',parse_dates=['date'])
    summary, logs, uncertainty, daily, trades, qa = [],[],[],[],[],[]
    for market in riserva.MARKETS:
        frame = prices[prices.market==market].set_index('date').sort_index()
        p = plans[plans.market==market].sort_values('date')
        shadow = frame[frame.bps==15]
        local = p[p.bps==15]
        rules, events = schedules(shadow,local)
        border = pd.Timestamp('2023-06-15')
        cut, _ = schedules(shadow.loc[:border],local[local.date<=border])
        for method in rules:
            assert cut[method] == {d:v for d,v in rules[method].items() if d<=border}
        c = cycles[cycles.market==market].sort_values('start')
        assert len(c)==82
        qa.append(dict(market=market, prefix_until=border, fixed_signals=len(cut['uscite_fisse']), exits=len(events),early=events.early.notna().sum()))
        for bps in [15,30]:
            df = frame[frame.bps==bps]
            for lag in [0,1]:
                books = books_for(df,p[p.bps==bps],rules,bps,lag)
                ref = books['conferma_mensile'].nav
                expected = truth[(truth.market==market)&(truth.bps==bps)].set_index('date').nav.reindex(ref.index)
                np.testing.assert_allclose(books['U75'].nav,expected,rtol=3e-12)
                for method,book in books.items():
                    s = riserva.stats(book.nav)
                    bench = riserva.stats(ref)
                    summary.append(dict(market=market,bps=bps,lag=lag,method=method,**s,
                                        delta_cagr=s['cagr']-bench['cagr'],delta_dd=s['maxdd']-bench['maxdd']))
                if bps!=15 or lag: continue
                new = books['uscite_fisse']
                for method in ['rientro_settimanale','conferma_mensile']:
                    expected = base_nav[(base_nav.market==market)&(base_nav.method==method)].set_index('date').nav
                    np.testing.assert_allclose(books[method].nav,expected,rtol=6e-12)
                for row in events.itertuples():
                    end = row.end if pd.notna(row.end) else ref.index[-1]
                    begin = row.early if pd.notna(row.early) else row.start
                    # Up to the reopening of the parent (before its trades), for a matched starting capital.
                    ratio = (new.nav.at[end]/new.nav.at[begin])/(ref.at[end]/ref.at[begin])-1
                    logs.append(dict(market=market,start=row.start,early=row.early,end=row.end,destination=row.destination,
                                     relative_net_before_end_orders=ratio))
                daily.append(new[['nav','post','fee','target','target_benchmark','known']].reset_index().assign(market=market))
                trades.append(new.loc[new.fee>0,['turn_u44','turn_benchmark','fee','known']].reset_index().assign(market=market))
                def growths(nav):
                    x = np.log(nav.loc[c.end].to_numpy()/nav.loc[c.start].to_numpy())
                    return np.expm1(x[ix].sum(axis=1)*365.25/(c.end.max()-c.start.min()).days)
                interval = np.quantile(growths(new.nav)-growths(ref),[.025,.975])
                uncertainty.append(dict(market=market,months=82,lo95=interval[0],hi95=interval[1]))
    for frame, file in [(pd.DataFrame(summary),'SINTESI.csv'),(pd.DataFrame(logs),'EPISODI.csv'),(pd.DataFrame(uncertainty),'INTERVALLI.csv'),
                        (pd.concat(daily),'NAV.csv.gz'),(pd.concat(trades),'ORDINI.csv'),(pd.DataFrame(qa),'AUDIT.csv')]:
        save(frame,file)


if __name__ == '__main__':
    run()
