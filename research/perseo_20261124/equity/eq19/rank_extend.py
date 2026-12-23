"""Rebuild USA July-September 2026 using only OHLCV and June cluster membership."""
import sys,zipfile,inspect,warnings,json
sys.path.insert(0,'u19')
from paths19 import *
import numpy as np,pandas as pd
from types import SimpleNamespace
from etf_trader.source_only import a4_cluster_destination as cl
from calendar_contract import shifted_monthly_signals
T=Path('tmp19');K=['signal_date','ticker']
OUT=T/'rankext';OUT.mkdir(exist_ok=True)
fields=['Open','High','Low','Close','Volume']
z=zipfile.ZipFile(next(Path('archive').rglob('EU_Original39*.zip')))
z1=zipfile.ZipFile(next(Path('archive').rglob('OLC100_20261112_SOURCE_FINAL.zip')))
prefix='eu_original_retest_20261031/raw/_repeat1/'
u=pd.read_csv(z.open(prefix+'universe.csv'))
def frame(t):
 h=pd.read_csv(z.open(prefix+t+'.csv'),parse_dates=['date'],index_col='date',float_precision='round_trip').sort_index().loc[:'2026-07-01']
 a=pd.read_csv(z1.open('quotes/USA_'+t+'.csv'),parse_dates=['date'],index_col='date',float_precision='round_trip').sort_index().loc[:'2026-10-01']
 for k in fields[:4]:a[k]=a['adj_'+k.lower()]*a.bridge_scale_only
 f=pd.concat([h,a[fields]])
 assert f.index.is_unique and f.index.is_monotonic_increasing
 return f[np.isfinite(f[fields[:4]]).all(axis=1)&(f[fields[:4]]>0).all(axis=1)]
frames={t:frame(t) for t in u.ticker}
C=pd.DataFrame({t:f.Close for t,f in frames.items()}).sort_index()
assert len(C.columns)==149
C.to_pickle(T/'rank_close')
old=pd.read_pickle(DATA/'USA_HYBRID.pkl')[K+['cluster_id']]
src=inspect.getsource(cl.build_persistent_membership)
src=src.replace('    previous_dynamic_members = {}','    previous_dynamic_members = {cid: set(ts) for cid,ts in mbr.items() if cid!=0}').replace('    previous_defensive_members = set()','    previous_defensive_members = set(mbr.get(0,set()))').replace('seed + date_number,','seed + date_number + offset,')
def members(close,panel,dates,cats,seed):
 prior=old.loc[old.signal_date.eq('2026-06-30')]
 mbr={int(cid):set(g.ticker) for cid,g in prior.groupby('cluster_id')}
 dates=dates[dates>'2026-06-30']
 offset=shifted_monthly_signals(close.index,0,'2026-09-30').get_loc(dates[0])
 env=dict(vars(cl),mbr=mbr,offset=offset);exec(src,env)
 b=env['build_persistent_membership'](close,panel[panel.signal_date.isin(dates)],dates,cats,seed=seed)
 return SimpleNamespace(membership=pd.concat([old[old.signal_date.dt.year==2026],b.membership]),source_audit=b.source_audit)
code=(CAL/'calendar_rebuild.py').read_text()
code=code.replace("OUT=ROOT/'results/calendar'","OUT=NEWOUT").replace("dates=shifted_monthly_signals(master,0,'2026-06-30')","dates=shifted_monthly_signals(master,0,'2026-09-30')[-9:]")
code=code.replace("labels=observed_labels(frames,master,dates)","labels=compact[['signal_date','ticker']].copy()\n for h in (21,42,63):labels[f'fwd_ret_{h}']=np.nan")
env=dict(NEWOUT=OUT,__file__=str(CAL/'calendar_rebuild.py'),__name__='extension')
exec(code,env);env.update(raw_frames=lambda m:(frames,u),VENDOR=VENDOR,build_persistent_membership=members)
with warnings.catch_warnings():
 warnings.simplefilter('ignore');env['build']('USA')
for ext,key in [('COMPACT','c'),('HYBRID','h')]:
 f=pd.read_pickle(OUT/f'USA_{ext}.pkl').sort_values(K)
 assert (f.source_date<=f.signal_date).all()
 cols=json.loads((DATA/'FEATURES.json').read_text())['RETURN' if key=='c' else 'HYBRID']
 ref=pd.read_pickle(DATA/f'USA_{ext}.pkl').query('signal_date>="2026-01-01"').sort_values(K)
 new=f[f.signal_date<='2026-06-30'];assert np.array_equal(ref[K].to_numpy(),new[K].to_numpy())
 print(ext,len(new),np.nanmax(abs(ref[cols].values-new[cols].values)),flush=True)
 f[f.signal_date>'2026-06-30'].reset_index(drop=True).to_pickle(T/f'rank_ext{key}')
