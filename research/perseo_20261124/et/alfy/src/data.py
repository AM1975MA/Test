"""Point-in-time data contract. Never sort a trading history across listings."""
from pathlib import Path
import numpy as np
import polars as pl
import yaml

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT/'config.yaml').read_text())
KEY = ['universe','listing_id','date']
SCHEMA = {'date':pl.Date, **dict.fromkeys(
    'universe listing_id ticker isin mic currency'.split(),pl.String),
    **dict.fromkeys('open high low close adj_close'.split(),pl.Float64),
    'volume':pl.Int64,'cash_dividend':pl.Float64,'split_ratio':pl.Float64,
    'asset_class':pl.String,'is_leveraged_or_inverse':pl.Boolean,
    'is_member':pl.Boolean,'status':pl.String,'known_at':pl.Datetime('us','UTC')}
REQUIRED = set(SCHEMA)-set('open high low close adj_close volume isin asset_class is_leveraged_or_inverse is_member'.split())
CLASSES = 'EQUITY BOND COMMODITY REAL_ESTATE MULTI_ASSET CASH MONEY_MARKET OTHER'.split()

def freeze(raw, sessions, market):
    """Use only the last version available at that session's decision cutoff.
    Revisions arriving later do not enter even subsequent features (conservative).
    sessions is a complete exogenous exchange calendar, including missing bars.
    """
    if set(raw.columns)!=set(SCHEMA) or any(raw.schema[k]!=v for k,v in SCHEMA.items()):
        raise ValueError('schema')
    if not raw.height or any(raw[k].null_count() for k in REQUIRED):
        raise ValueError('required')
    if raw.select(KEY+['known_at']).is_duplicated().any():
        raise ValueError('duplicate revision')
    if (sessions['date'].n_unique()!=sessions.height or not sessions['date'].is_sorted()
        or not sessions['cutoff'].is_sorted() or sessions['cutoff'].null_count()
        or sessions['date'].null_count() or sessions['cutoff'].dtype!=SCHEMA['known_at']
        or (sessions['cutoff'].dt.date()!=sessions['date']).any()):
        raise ValueError('calendar')
    bars=raw.join(sessions,on='date',how='left',validate='m:1')
    if (bars['cutoff'].null_count() or (bars['universe']!=market).any() or
        (bars['currency']!=C['currency'][market]).any()):
        raise ValueError('market/calendar')
    bars=(bars.filter(pl.col('known_at')<=pl.col('cutoff')).sort(KEY+['known_at'])
          .unique(KEY,keep='last',maintain_order=True))
    if (not bars.height or (bars['known_at'].dt.date()!=bars['date']).any()
        or not bars['status'].is_in(['ACTIVE','MISSING','SUSPENDED','DELISTED']).all()
        or not bars['asset_class'].drop_nulls().is_in(CLASSES).all()):
        raise ValueError('availability or classification')
    if (bars['split_ratio']<=0).any() or (bars['cash_dividend']<0).any() or not all(
        bars[k].is_finite().all() for k in ['split_ratio','cash_dividend']):
        raise ValueError('actions')
    return bars.drop('cutoff')

def prev(a,k=1):
    out=np.full(a.shape,np.nan)
    out[k:]=a[:-k]
    return out

def prepare(p):
    o,h,l,c,v=[p[k] for k in ('open','high','low','close','volume')]
    ok=(p['status']=='ACTIVE') & (l>0)&(h>=np.maximum(o,c))&(l<=np.minimum(o,c))&(v>=0)
    for a in (o,h,l,c,v):
        ok &= np.isfinite(a)
    out={k:np.where(ok,p[k],np.nan) for k in ('open','high','low','close','volume')}
    s,d=p['split_ratio'],p['cash_dividend']
    if (not np.isfinite(s).all() or not np.isfinite(d).all() or (s<=0).any() or (d<0).any()):
        raise ValueError('unknown corporate action')
    out.update(status=p['status'],ok=ok,member=p['is_member']==1,
               ordinary=p['is_leveraged_or_inverse']==0,
               groups=p['asset_class'],split=s,div=d,ids=p['ids'])
    out['ret']=(out['close']+d)*s/prev(out['close'])-1
    return out
