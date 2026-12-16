from pathlib import Path
import numpy as np,pandas as pd
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'ad03'
OUT=HERE/'out';OUT.mkdir(exist_ok=True)
TABLES=HERE/'tables';TABLES.mkdir(exist_ok=True)
M=['USA','EU','TR']
MONTH=pd.period_range('2020-01','2026-10',freq='M').astype(str)
FEATURES=['lnvol','shock','downshare','underwater','market_shock','history']
def save(x,f):
    pd.DataFrame(x).to_csv(OUT/(f+'.csv'),index=False,float_format='%.17g')
def get(f,root=OUT):
    return pd.read_csv(root/(f+'.csv'),float_precision='round_trip')
def old(f):
    return get(f,OLD/'out')
def labels():
    a=old('labels')[['market','month','date','end','solo_low']].copy()
    a['depth']=-a.pop('solo_low');a['event']=(a.depth>.05).astype(float);a['excess']=(a.depth-.05).clip(lower=0.)
    assert len(a)==246 and a.groupby('month').size().eq(3).all()
    assert a.date.lt(a.end).all()
    return a
