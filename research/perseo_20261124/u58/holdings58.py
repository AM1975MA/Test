"""Pilot of SEC point-in-time holdings for the first ETF in the USA149 U44 plan."""

import argparse
import csv
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import io
import json
from pathlib import Path
from time import sleep
import re
import sys
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path("u46_causale").resolve()))
from run46 import load_prices

PILOT = "2025-07-01"
LAST = "2026-07-01"
TARGET = .70
MIN_MARGIN = .10
VERSIONS = ("2025q2", "2025q3", "2025q4", "2026q1", "2026q2")


def dictionaries(z, name):
    return csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8"), delimiter="\t")


def filings(index, symbols, directory):
    mapped = {series: (ticker, cik) for cik, series, _, ticker in index["data"] if ticker in symbols}
    assert len(mapped) == len({entry[0] for entry in mapped.values()})
    history, paths = defaultdict(list), []
    for quarter in VERSIONS:
        location = directory / f"{quarter}_nport.zip"
        with location.open("rb") as raw:
            paths.append(dict(file=location.name, sha256=file_digest(raw, "sha256").hexdigest()))
        with ZipFile(location) as z:
            series = {r["ACCESSION_NUMBER"]: r["SERIES_ID"] for r in dictionaries(z, "FUND_REPORTED_INFO.tsv")
                      if r["SERIES_ID"] in mapped}
            for row in dictionaries(z, "SUBMISSION.tsv"):
                accession = row["ACCESSION_NUMBER"]
                if accession not in series or row["SUB_TYPE"] not in {"NPORT-P", "NPORT-P/A"}:
                    continue
                name, cik = mapped[series[accession]]
                report = pd.to_datetime(row["REPORT_DATE"], format="%d-%b-%Y")
                filed = pd.to_datetime(row["FILING_DATE"], format="%d-%b-%Y")
                assert report <= filed
                url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{accession}-index.htm"
                history[name].append(dict(accession=accession, quarter=quarter, series=series[accession],
                                          report=report, filed=filed, edgar=url))
    return history, paths


def current(history, key, signal):
    valid = [r for r in history.get(key, ()) if r["filed"] < signal]
    return max(valid, key=lambda r: (r["report"], r["filed"], r["accession"])) if valid else None


def portfolio(quarters, directory):
    components = {}
    for vintage, wanted in quarters.items():
        with ZipFile(directory / f"{vintage}_nport.zip") as z:
            records = defaultdict(list)
            with z.open("FUND_REPORTED_HOLDING.tsv") as lines:
                columns = lines.readline().decode().rstrip().split("\t")
                pos = {column: columns.index(column) for column in (
                    "ISSUER_CUSIP", "PERCENTAGE", "PAYOFF_PROFILE",
                    "ASSET_CAT", "CURRENCY_CODE", "INVESTMENT_COUNTRY")}
                for line in lines:
                    accession, _, tail = line.partition(b"\t")
                    if accession not in wanted:
                        continue
                    row = [accession.decode(), *tail.decode().rstrip("\r\n").split("\t")]
                    if row[pos["ASSET_CAT"]] != "EC" or row[pos["PAYOFF_PROFILE"]] != "Long":
                        continue
                    share = float(row[pos["PERCENTAGE"]]) / 100
                    if share <= 0:
                        continue
                    cusip = row[pos["ISSUER_CUSIP"]]
                    eligible = row[pos["CURRENCY_CODE"]] == "USD" and row[pos["INVESTMENT_COUNTRY"]] == "US"
                    records[accession.decode()].append((cusip, share, eligible))
            for accession, rows in records.items():
                entries = defaultdict(float)
                for cusip, share, eligible in rows:
                    if eligible and re.fullmatch(r"[A-Z0-9]{8}[0-9]", cusip) and cusip != "000000000":
                        entries[cusip] += share
                components[accession] = (sum(r[1] for r in rows), dict(entries))
        print(vintage, len(wanted), "selected filings", flush=True)
    return components


def identify(cusips, cache):
    source = "https://api.openfigi.com/v3/mapping"
    store = cache / "cusip_openfigi.json"
    entries = json.loads(store.read_bytes()) if store.exists() else {}
    missing = sorted(set(cusips) - entries.keys())
    for k in range(0, len(missing), 10):
        batch = missing[k:k + 10]
        request = [{"idType": "ID_CUSIP", "idValue": key, "exchCode": "US"} for key in batch]
        post = Request(source, data=json.dumps(request).encode(), headers={"Content-Type": "application/json"})
        try:
            with urlopen(post, timeout=10) as response:
                results = json.load(response)
        except (OSError, ValueError) as error:
            print("OpenFIGI batch unavailable", k, str(error), flush=True)
            sleep(2.6)
            continue
        for key, row in zip(batch, results, strict=True):
            matches = {x["ticker"].replace("/", "-").replace(".", "-"): x["shareClassFIGI"]
                       for x in row.get("data", ()) if x["marketSector"] == "Equity"
                       and x["shareClassFIGI"] and re.fullmatch(r"[A-Z][A-Z0-9./-]{0,8}", x["ticker"])}
            entries[key] = matches
        store.write_text(json.dumps(entries, indent=2) + "\n")
        sleep(2.6)
    return {key: next(iter(matches)) for key, matches in entries.items() if len(matches) == 1}


def prices(item):
    symbol, cache, start, end = item
    fname = cache / f"{symbol}.json"
    values = None
    if fname.exists():
        values = json.loads(fname.read_bytes())
    else:
        parms = urlencode(dict(period1=int(start.timestamp()), period2=int(end.timestamp()), interval="1d"))
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol, safe='')}?{parms}"
        try:
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=8) as response:
                values = json.load(response)
            fname.write_text(json.dumps(values, separators=(",", ":")))
        except (OSError, ValueError):
            return {}
    try:
        trail, = values["chart"]["result"]
        if trail["meta"]["currency"] != "USD" or trail["meta"]["instrumentType"] != "EQUITY":
            return {}
        assert trail["meta"]["symbol"] == symbol
        days = pd.to_datetime(trail["timestamp"], utc=True, unit="s").tz_convert("America/New_York").date
        moves = trail["indicators"]["adjclose"][0]["adjclose"]
        return {day: value for day, value in zip(days, moves, strict=True) if value and value > 0}
    except (TypeError, KeyError, AssertionError, ValueError):
        return {}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sec", type=Path, required=True)
    parser.add_argument("--quotes", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    args.quotes.mkdir(parents=True, exist_ok=True)
    u51 = Path("u51_ranking_integrale/results")
    chosen = pd.read_csv(u51 / "SCELTE.csv", parse_dates=["date", "known"]).query(
         'market == "USA" and rule == "NATIVO" and bps == 15 and @PILOT <= date < @LAST')
    roster = pd.read_csv(u51 / "PREVISIONI.csv", parse_dates=["date", "rank_known", "maturity"]).query(
         'market == "USA" and @PILOT <= date < @LAST')
    quotes_days = load_prices("USA")[0].dates
    schedule = []
    for s in chosen.itertuples():
        candidates = roster[roster.date.eq(s.date)].sort_values(["native", "ticker"], ascending=[False, True])
        assert candidates.rank_known.eq(s.known).all() and s.known < s.date
        if s.a not in set(candidates.ticker):
            continue
        raw = candidates.set_index("ticker")
        names = [s.a] + [t for t in raw.head(4).index if t not in {s.a, s.b}]
        compare = quotes_days[quotes_days.get_loc(s.known) - 21]
        for priority, name in enumerate(names):
            schedule.append(dict(decision=s.date, known=s.known, start_mark=compare, priority=priority,
                ticker=name, a=s.a, b=s.b, outcome=raw.loc[name, "observed"], maturity=raw.loc[name, "maturity"]))
    index = json.loads((args.sec / "funds.json").read_bytes())
    history, archives = filings(index, {r["ticker"] for r in schedule}, args.sec)
    quarters = defaultdict(set)
    for r in schedule:
        filing = current(history, r["ticker"], r["known"])
        if filing:
            r.update(filing)
            quarters[r["quarter"]].add(r["accession"].encode())
    books = portfolio(quarters, args.sec)
    priority = set()
    for r in schedule:
        if r["priority"] != 0 or "accession" not in r:
            continue
        _, primary = books.get(r["accession"], (0., {}))
        if sum(primary.values()) < TARGET:
            continue
        for c in schedule:
            if c["decision"] != r["decision"] or "accession" not in c:
                continue
            _, items = books.get(c["accession"], (0., {}))
            if sum(items.values()) >= TARGET:
                priority.update(items)
    print(len(priority), "CUSIP identifiers with sufficient US equity weight", flush=True)
    mapped = identify(priority, args.quotes)
    symbols = defaultdict(set)
    for cusip, ticker in mapped.items():
        symbols[ticker].add(cusip)
    extra = pd.Timedelta(days=7)
    begin, end = min(r["start_mark"] for r in schedule) - extra, max(r["known"] for r in schedule) + extra
    jobs = [(name, args.quotes, begin, end) for name, x in sorted(symbols.items()) if len(x) == 1]
    print(len(jobs), "constituent tickers to check", flush=True)
    with ThreadPoolExecutor(max_workers=7) as pool:
        panel = {job[0]: vals for job, vals in zip(jobs, pool.map(prices, jobs), strict=True)}
    weight_book = []
    for r in schedule:
        r.update(eq_weight=0., us_weight=0., mapped_weight=0., covered_weight=0., breadth=np.nan)
        if "accession" not in r:
            continue
        assert r["report"] <= r["filed"] < r["known"] < r["decision"] < r["maturity"]
        asset_weight, holdings = books.get(r["accession"], (0., {}))
        covered, positive = 0., 0.
        for cusip, share in holdings.items():
            symbol = mapped.get(cusip)
            path = panel.get(symbol, {})
            initial, final = path.get(r["start_mark"].date()), path.get(r["known"].date())
            if initial and final:
                gain = final / initial - 1
                covered += share
                positive += share * (gain > 0)
                weight_book.append(dict(decision=r["decision"], fund=r["ticker"], cusip=cusip,
                                        symbol=symbol, weight=share, up=bool(gain > 0)))
        r.update(eq_weight=asset_weight, us_weight=sum(holdings.values()),
                 mapped_weight=sum(w for key, w in holdings.items() if key in mapped), covered_weight=covered)
        if covered >= TARGET:
            r["breadth"] = positive / covered
    panel_frame = pd.DataFrame(schedule)
    results = []
    for day, group in panel_frame.groupby("decision", sort=True):
        a = group.iloc[0]
        qualified = group[group.priority.ne(0) & group.breadth.notna()]
        if pd.isna(a.breadth) or qualified.empty:
            results.append(dict(decision=day, a=a.ticker, reason="COPERTURA_INSUFFICIENTE"))
        else:
            b = qualified.iloc[0]
            edge = b.breadth - a.breadth
            change = bool(edge >= MIN_MARGIN)
            results.append(dict(decision=day, a=a.ticker, challenger=b.ticker, reason="COPERTO",
                a_breadth=a.breadth, challenger_breadth=b.breadth, edge_breadth=edge, change=change,
                a_ret=a.outcome, challenger_ret=b.outcome, maturity=a.maturity,
                spread=b.outcome - a.outcome, selected_spread=b.outcome - a.outcome if change else 0.))
    panel_frame.to_csv(args.output / "COPERTURA_HOLDINGS_USA.csv", index=False)
    pd.DataFrame(results).to_csv(args.output / "SCELTE_HOLDINGS_USA.csv", index=False)
    pd.DataFrame(weight_book).to_csv(args.output / "SEGNI_COMPONENTI_USA.csv", index=False)
    with (args.sec / "funds.json").open("rb") as raw:
        archives.append(dict(file="funds.json", sha256=file_digest(raw, "sha256").hexdigest()))
    summary = dict(archives=archives, selected_filings=sum(map(len, quarters.values())), price_symbols=len(jobs),
                   cusips_requested=len(priority), uniquely_mapped=len(mapped),
                   price_symbols_usable=sum(bool(x) for x in panel.values()), available_decision_pairs=len(results),
                   covered_decision_pairs=sum(r["reason"] == "COPERTO" for r in results),
                   actionable=sum(r.get("change", False) for r in results))
    (args.output / "QA_HOLDINGS.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
