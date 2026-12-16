"""AD01B. Private reconciliation of the six D2 scenarios, with aggregate output only.

Run with an absolute path to the folder containing the two private archives.
No market tape or price-bearing record is extracted or included in the output.
Archived transactions are held fixed. This is not a replay of trading decisions.
"""
import argparse
import hashlib
import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ET55 = HERE.parent / "et55"
EPS = 1e-7
MARKETS = ("USA", "TR", "EU")


def manifest(name):
    lines = (ET55 / (name + ".sha256")).read_text().splitlines()
    return {path: sha for sha, path in (line.split("  ", 1) for line in lines if line)}


def checked_zip(path, digest):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Unverified archive: {path.name}")
    return zipfile.ZipFile(path)


def read_parts(name):
    parts = sorted((ET55 / "tables").glob(f"accounts_{name}_*.csv.gz"))
    return pd.concat([pd.read_csv(x, parse_dates=["date"], float_precision="round_trip")
                      for x in parts], ignore_index=True)


def ledger(archive, hashes):
    # Three native F7 files are hashed only. Their prices do not use this D2 ledger.
    names = [name for name in hashes if name.startswith("work/")]
    assert len(names) == 4
    for name in names:
        if hashlib.sha256(archive.read(Path(name).name)).hexdigest() != hashes[name]:
            raise ValueError("A private order file failed integrity verification")
    fills = pd.read_csv(io.BytesIO(archive.read("orders.csv.gz")), compression="gzip",
                        parse_dates=["date"], float_precision="round_trip")
    assert fills.drop(columns="price").equals(read_parts("orders"))
    assert fills.price.gt(0).all() and np.isfinite(fills.price).all()
    assert fills.kind.isin(["REBALANCE", "STOP"]).all() and fills.notional.ne(0).all()
    return fills


def read_bars(source, market, symbols):
    with np.load(io.BytesIO(source.read(f"et20/dati/{market}.npz")), allow_pickle=False) as data:
        dates = pd.DatetimeIndex(data["dates"])
        names = pd.Index(data["names"])
        assert names.is_unique and dates.is_unique and dates.is_monotonic_increasing
        columns = names.get_indexer(symbols)
        assert (columns >= 0).all()
        return {name: pd.DataFrame(data[name][:, columns], index=dates, columns=symbols)
                for name in ("open", "low", "high", "close")}


def market_bars(source, market, symbols, days, ext):
    # Only new EU symbols are matched to the TR tape via the archived ISIN mapping.
    names = sorted(set(symbols) - set(ext.index))
    bars = read_bars(source, market, names)
    assert days.isin(bars["open"].index).all()
    if not ext.empty:
        extra = read_bars(source, "TR", ext["isin"].tolist())
        for field in bars:
            bars[field] = bars[field].join(extra[field].set_axis(ext.index, axis=1))
    return {field: raw.reindex(index=days, columns=symbols) for field, raw in bars.items()}


def dd(v):
    return float((v / np.maximum.accumulate(v) - 1).min())


def verify(grid, market, orders, reference, ext):
    symbols = sorted(orders.ticker.unique())
    days = reference.index
    bars = market_bars(grid, market, symbols, days, ext)
    op = bars["open"].where(bars["open"] > 0)
    prior_close = bars["close"].where(bars["close"] > 0).ffill().shift(1)
    common_mark = op.fillna(prior_close)
    mark = common_mark.copy()
    # Existing lines carry the last close. For new EU lines setup51 in
    # et46/europe.py carries the last open after aligning to the EU calendar.
    extra = sorted(set(ext.index) & set(symbols))
    mark[extra] = op[extra].ffill()
    key = ["group", "model", "scenario"]
    assert set(reference.dropna(how="all", axis=1)) == {"_".join(k) for k in orders.groupby(key).groups}
    for (group, model, scenario), tickets in orders.groupby(key, sort=True):
        assert tickets.date.is_monotonic_increasing
        published = reference["_".join((group, model, scenario))].to_numpy()
        assert np.isfinite(published).all() and published[0] == 10000.
        i, j = days.get_indexer(tickets.date), op.columns.get_indexer(tickets.ticker)
        assert i.min() >= 0 and j.min() >= 0 and i.max() < len(days) - 1
        opened = op.to_numpy()[i, j]
        low, high = (bars[k].to_numpy()[i, j] for k in ("low", "high"))
        price = tickets.price.to_numpy()
        stop = tickets.kind.eq("STOP").to_numpy()
        assert np.isfinite(opened).all() and (opened > 0).all()
        # The joint convention subtracts 10 bp from stop prices, beyond the
        # ticket and 30 bp impact. Test tape support before this extra friction.
        before_slip = price / (0.999 if scenario == "joint" else 1.)
        assert np.isfinite(low[stop]).all() and np.isfinite(high[stop]).all()
        assert np.all(low[stop] > 0)
        outside = stop & ((price < low - EPS) | (price > high + EPS))
        unsupported = stop & ((before_slip < low - EPS) | (before_slip > high + EPS) |
                              (before_slip > opened + EPS))
        missed = ~stop & (abs(price - opened) > EPS)
        assert not missed.any() and not unsupported.any()
        assert not outside.any() or scenario == "joint"

        notionals = tickets.notional.to_numpy()
        fee = 1.0 + abs(notionals) * (0.003 if scenario in ("joint", "cost") else 0.0015)
        assert np.max(abs(fee - tickets.fee.to_numpy())) < EPS
        units = notionals / price
        whole = scenario == "intere"
        fractional = int((abs(units - np.rint(units)) > EPS).sum()) if whole else 0
        assert fractional == 0
        # Sum signed changes at each open and after intraday stops. The following
        # opening NAV is computed from these balances, without using prior NAV.
        change = np.zeros_like(mark.to_numpy())
        np.add.at(change, (i, j), units)
        holding = change.cumsum(axis=0)
        cash = 10000. - np.bincount(i, weights=notionals + fee, minlength=len(days)).cumsum()
        assert cash.min() >= -EPS and holding.min() >= -EPS
        assert np.max(abs(holding[i[stop], j[stop]])) < EPS
        carried = np.vstack((np.zeros(len(symbols)), holding[:-1]))
        available = np.r_[10000., cash[:-1]]
        stale = (carried > EPS) & op.isna().to_numpy()
        stale_extra = stale[:, op.columns.isin(extra)]

        def value(prices):
            data = prices.to_numpy()
            assert np.isfinite(data[carried > EPS]).all()
            return available + np.nansum(carried * data, axis=1)

        actual = value(mark)
        err = abs(actual - published)
        assert err.max() < EPS, (market, group, model, scenario, int(err.argmax()))
        # Marking sensitivity only. No trades, quantities or stop decisions change.
        alternative = value(common_mark)
        core = days >= pd.Timestamp("2022-01-03")
        row = dict(market=market, group=group, model=model, scenario=scenario,
                   nav_days=len(days), orders=len(tickets), rebalances=int((~stop).sum()),
                   stops=int(stop.sum()), rebalances_not_at_open=int(missed.sum()),
                   stops_outside_raw=int(outside.sum()), unsupported_stops_pre_slip=int(unsupported.sum()),
                   integer_tickets=len(units) if whole else 0, noninteger_in_integer_run=fractional,
                   negative_cash_days=int((cash < -EPS).sum()),
                   negative_inventory_days=int((holding < -EPS).any(axis=1).sum()),
                   open_positions_after_stop=int((abs(holding[i[stop], j[stop]]) > EPS).sum()),
                   max_abs_nav_error=float(err.max()), stale_days=int(stale.any(axis=1).sum()),
                   stale_days_2022=int(stale[core].any(axis=1).sum()),
                   extension_stale_days_2022=int(stale_extra[core].any(axis=1).sum()),
                   max_abs_prior_close_diff_bp_2022=float(1e4 * np.max(abs(alternative[core] / actual[core] - 1))),
                   delta_mdd_prior_close_pp_2022=100. * (dd(alternative[core]) - dd(actual[core])))
        yield row


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so all checks are active.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_directory", type=Path)
    folder = parser.parse_args().archive_directory
    if not folder.is_absolute():
        parser.error("Supply the absolute directory containing the private ZIPs")
    digests = manifest("private")
    f = "Perseo_ET55-58C_Eseguiti.zip"
    p = "Perseo_ET20_Ricerca.zip"
    with checked_zip(folder / f, digests[f]) as fills, checked_zip(
            folder / p, manifest("inputs")["inputs/ETF/" + p]) as tapes:
        orders = ledger(fills, digests)
        extensions = pd.read_csv(ET55 / "out/extensions.csv").set_index("symbol")
        assert extensions.index.is_unique and extensions["isin"].is_unique
        navs = read_parts("nav").set_index(["market", "date"], verify_integrity=True).sort_index()
        rows = []
        for m in MARKETS:
            mapping = extensions if m == "EU" else extensions.iloc[:0]
            rows.extend(verify(tapes, m, orders[orders.market.eq(m)], navs.loc[m], mapping))
    result = pd.DataFrame(rows)
    assert len(result) == 156 and result.orders.sum() == len(orders)
    (HERE / "out").mkdir(exist_ok=True)
    result.to_csv(HERE / "out/check_fills.csv", index=False, float_format="%.12g")
    print(f"Verified {len(result)} paths, {result.nav_days.sum()} NAVs, {len(orders)} simulated orders.")
    print("Maximum absolute NAV discrepancy:", result.max_abs_nav_error.max())


if __name__ == "__main__":
    main()
