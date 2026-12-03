"""Accesso ai dati già verificati di Perseo e misure dei conti."""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
OUT = HERE / 'risultati'
MARKETS = ('USA', 'EU', 'TR')
BEGIN = pd.Timestamp('2022-01-01')
END = pd.Timestamp('2026-11-13')

def bars(cache, market):
    with np.load(Path(cache) / f'{market}.npz') as raw:
        idx = pd.DatetimeIndex(raw['dates'])
        return tuple(pd.DataFrame(raw[k], index=idx, columns=raw['names']) for k in ('op','cl'))

def ranks(market):
    frames = [pd.read_csv(p, usecols=['date','ticker','eligible','rank','known','score_date'],
                          parse_dates=['date','known','score_date'])
              for p in sorted((PROJECT/'u76/results'/market).glob('CANDIDATI_[0-9][0-9][0-9][0-9].csv.gz'))]
    rows = pd.concat(frames, ignore_index=True)
    assert (rows[['known','score_date']].max(axis=1) < rows.date).all()
    # Some European exchanges open on a US holiday. The local table is then
    # already available one day before the common Perseo rotation.
    cal=pd.read_csv(PROJECT/'u75/SEGNALI.csv',parse_dates=['date']).query('market==@market and bps==15')
    schedule=pd.Series(cal.date.to_numpy(),index=cal.date.dt.to_period('M'))
    rows=rows.rename(columns={'date':'rank_date'})
    rows['date']=rows.rank_date.dt.to_period('M').map(schedule)
    if not (rows.rank_date<=rows.date).all():
        raise ValueError('Graduatoria futura rispetto alla rotazione')
    meta = pd.read_csv(PROJECT/f'u87_selezione/results/CANDIDATI_{market}.csv.gz',
                       usecols=['date','ticker','family','cluster'],parse_dates=['date'])
    return rows[rows.eligible & rows['rank'].notna()].merge(meta,on=['date','ticker'],validate='one_to_one')

def u75(market):
    data = pd.read_csv(PROJECT/'u88/flussi/risultati/NAV.csv.gz',parse_dates=['date'])
    return data.query("market==@market and method=='U75'").set_index('date').nav

def metrics(nav):
    duration = (nav.index[-1]-nav.index[0]).days
    return (nav.iloc[-1]/nav.iloc[0])**(365.2425/duration)-1, (nav/nav.cummax()-1).min()

def save(frame, name):
    frame.to_csv(OUT/name,index=False,float_format='%.12g',
                 compression={'method':'gzip','mtime':0} if name.endswith('.gz') else None)
