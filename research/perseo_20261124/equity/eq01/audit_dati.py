"""Verifica EQ01 indipendente dagli script di selezione e rettifica.
Da lab con il bacino originario privato. --matrici per i soli 1.000 Parquet ripristinati.
"""
from pathlib import Path
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
import json
import re
import duckdb
import numpy as np

ROOT = Path('tmpstock')
OUT = Path('stock/out')
REV = 'b1680c9e2540e90de106283894267a7f75d870fb'


def require(cond, msg):
    if not cond:
        raise ValueError(msg)


def holdings():
    meta = json.loads((ROOT/'meta.json').read_text())
    require(meta['sha'] == REV, 'revisione')
    cat = {e['rfilename'] for e in meta['siblings']}
    names, sectors = {}, defaultdict(list)
    with (ROOT/'iwv.csv').open(encoding='utf-8-sig', newline='') as src:
        head = [next(src) for _ in range(9)]
        require('Dec 18, 2026' in head[1], 'data IWV')
        for r in csv.DictReader(src):
            if (r['Asset Class'], r['Location'], r['Currency']) != ('Equity', 'United States', 'USD'):
                continue
            t = r['Ticker'].replace('.', '-')
            s = r['Sector']
            if not s or s == 'Other' or not re.fullmatch('[A-Z-]{1,6}', t) or f'data/daily/{t}.parquet' not in cat:
                continue
            company = re.sub(r' (?:CLASS|SERIES) [A-Z]$', '', r['Name'])
            if t in names:
                require(names[t] == (s, company), 'ticker ambiguo ' + t)
                continue
            names[t] = s, company
            sectors[s].append(t)
    key = lambda t: sha256(('Perseo-equity-01-' + t).encode()).digest()
    return {t: names[t] for group in sectors.values() for t in sorted(group, key=key)[:165]}


def verify(matrices_only):
    with (OUT/'universo.csv').open() as f:
        manifest = list(csv.DictReader(f))
    tick = [r['ticker'] for r in manifest]
    sector = [r['settore'] for r in manifest]
    count = Counter(sector)
    require(len(tick) == len(set(tick)) == 1000 and tick == sorted(tick) and 'CHRD' not in tick, 'ticker')
    require(len(count) == 11 and len(set(r['sha256_parquet'] for r in manifest)) == 1000, 'gruppi o hash')
    with (OUT/'settori.csv').open() as f:
        require(sorted((r['Sector'], int(r['azioni'])) for r in csv.DictReader(f)) == sorted(count.items()), 'riepilogo')
    for r in manifest:
        p = ROOT/'raw'/(r['ticker']+'.parquet')
        require(sha256(p.read_bytes()).hexdigest() == r['sha256_parquet'], 'hash '+r['ticker'])
    if matrices_only:
        raw = tick
    else:
        pool = holdings()
        raw = sorted(pool)
        require(len(raw) == 1460 and set(raw) == {p.stem for p in (ROOT/'raw').glob('*.parquet')}, 'bacino')
        require(all(pool[t][0] == s for t, s in zip(tick,sector)), 'settori IWV')
        require(len({re.sub('[^A-Z0-9]', '', pool[t][1].upper()) for t in tick}) == 1000, 'denominazioni duplicate')
    with np.load(ROOT/'prezzi.npz') as data:
        require(data['tickers'].tolist() == tick and data['sector'].tolist() == sector, 'assi')
        dates = data['dates']
        m = {key: data[key] for key in ('O','H','L','C','volume')}
    cal=np.loadtxt(OUT/'calendario.csv',dtype='datetime64[D]',skiprows=1)
    require(np.array_equal(dates,cal),'calendario pubblico')
    if Path('tmp/prices_USA.npz').exists():
        with np.load('tmp/prices_USA.npz') as us:
            require(np.array_equal(dates, us['dates']), 'calendario Perseo')
    days = dates.astype('datetime64[D]')
    require(np.array_equal(dates, days) and np.all(days[:-1] < days[1:]), 'ordine o orari')
    require(len(days) == 1718 and str(days[0]) == '2020-01-02' and str(days[-1]) == '2026-11-02', 'finestra')
    require(all(a.shape == (1718,1000) for a in m.values()), 'dimensioni')
    require(len({sha256(col.tobytes()).digest() for col in m['C'].T}) == 1000, 'serie identiche')
    pre = np.searchsorted(days, np.datetime64('2024-01-01'))
    start23 = np.searchsorted(days, np.datetime64('2023-01-01'))
    require(pre == 1006, 'sedute iniziali')
    positions = dict(zip(tick, range(len(tick))))
    gaps, empty, eligible = set(), set(), []
    adjusted, valid = Counter(), Counter()
    db = duckdb.connect(config={'threads':2})
    for k in range(0, len(raw), 80):
        batch = raw[k:k+80]
        paths = [str(ROOT/'raw'/(t+'.parquet')) for t in batch]
        q = db.execute("""
            select regexp_extract(filename,'([^/]+)[.]parquet$',1) as ticker,
            cast(date as date) as d,open, high,low,close,adj_close,volume
            from read_parquet(?, filename=true) where date between '2020-01-02' and '2026-11-02'
            order by ticker,d
        """, [paths]).fetchnumpy()
        cuts = np.searchsorted(q['ticker'], batch, side='left').tolist() + [len(q['ticker'])]
        for t, i, j in zip(batch, cuts, cuts[1:]):
            if i == j:
                empty.add(t)
                continue
            d = q['d'][i:j].astype('datetime64[D]')
            ix = days.searchsorted(d)
            require(np.all(d[1:] > d[:-1]) and np.array_equal(days[ix], d), 'duplicati o date fuori calendario '+t)
            data = np.column_stack([np.ma.filled(q[key][i:j].astype(float), np.nan)
                                    for key in ['open','high','low','close','adj_close','volume']])
            op, hi, lo, cl, adj, vol = data.T
            ok = np.isfinite(data).all(1) & (data > 0).all(1) & (hi >= lo)
            ok &= (np.minimum(op,cl) >= lo-1e-6) & (np.maximum(op,cl) <= hi+1e-6)
            if (ok & (ix < pre)).sum() == pre:
                y23 = (ix >= start23) & (ix < pre)
                eligible.append((-float(np.median(vol[y23]*cl[y23])), t))
            if t not in positions:
                continue
            require(np.array_equal(d,days), 'sedute mancanti '+t)
            gaps.update((t,str(day)) for day in d[~ok])
            require(np.all(vol[~ok] == 0), 'anomalia non attribuibile a volume nullo '+t)
            col = positions[t]
            s = sector[col]
            valid[s] += int(ok.sum())
            adjusted[s] += int((ok & (cl != adj)).sum())
            target = np.column_stack((op,hi,lo,adj,vol))
            target[ok,:3] *= (adj[ok]/cl[ok])[:,None]
            target[~ok] = np.nan
            obs = np.column_stack([a[:,col] for a in m.values()])
            require(np.isfinite(obs[ok]).all() and np.array_equal(target,obs,equal_nan=True), 'rettifica '+t)
    require(gaps == {('HTO','2024-11-08'),('CAPR','2026-07-29')} and sum(valid.values()) == 1717998, 'celle invalide')
    require(set(tick) <= {t for _,t in eligible}, 'titoli con dati iniziali incompleti')
    if not matrices_only:
        require(empty == {'ANT'}, 'nessun dato nella finestra')
        require(db.execute("select min(date) > '2026-11-02' from 'tmpstock/raw/ANT.parquet'").fetchone()[0], 'ANT')
        require('CHRD' in {t for _,t in eligible}, 'CHRD nel bacino')
        seen, queues = set(), defaultdict(list)
        for _, t in sorted(eligible):
            sec, name = pool[t]
            if t != 'CHRD' and name not in seen:
                seen.add(name)
                queues[sec].append(t)
        order = [queues[s][i] for i in range(165) for s in sorted(queues) if i < len(queues[s])]
        require(sorted(order[:1000]) == tick, 'selezione indipendente')
        print('Bacino, completi 2020–23, dopo CHRD e doppioni',len(pool),len(eligible),len(order))
    db.close()
    print('Azioni, barre valide, rettificate, invalide',len(tick),sum(valid.values()),sum(adjusted.values()),len(gaps))
    if not matrices_only:
        with (OUT/'check_dati.csv').open('w',newline='') as f:
            w = csv.writer(f,lineterminator='\n')
            w.writerow(['settore','bacino','idonei_dopo_esclusioni','campione','barre_valide','barre_fattore_diverso_da_uno','barre_mancanti'])
            for s in sorted(count):
                w.writerow([s,sum(info[0] == s for info in pool.values()),len(queues[s]),count[s],valid[s],adjusted[s],count[s]*len(days)-valid[s]])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--matrici', action='store_true')
    verify(parser.parse_args().matrici)
