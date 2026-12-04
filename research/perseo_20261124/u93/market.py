"""Reconstruct the dated U91 portfolio mandate and its regional risk inputs."""
from dataclasses import dataclass
from hashlib import file_digest
import importlib.util
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
sys.path[:0]=[str(PROJECT/'u24'),str(PROJECT/'u92')]
import core24
import engine23
from bars import INPUT, from_csv, metadata

MARKETS=('USA','EU','TR')
BM={'USA':'SPY','EU':'EXSA.DE','TR':'IE00B5BMR087'}
FIRST=pd.Timestamp('2020-01-02')
LAST=pd.Timestamp('2026-11-02')
CUT=pd.Timestamp('2024-01-01')
OUT=HERE/'results'


def load_reentry(root):
    name='PERSEO_U30_RIENTRO_DOPO_STOP_20261125.zip'
    if root.is_file():
        path=root
    else:
        path,=root.rglob(name)
    with path.open('rb') as src:
        assert file_digest(src,'sha256').hexdigest()=='20663a36e351f3de4c283f30b2b7008ad72c5cca7f07e4363cf85902f547e631'
    with TemporaryDirectory() as temp,ZipFile(path) as arc:
        module=Path(arc.extract('u30_reentry/reentry.py',temp))
        spec=importlib.util.spec_from_file_location('perseo_reentry_u30',module)
        src=importlib.util.module_from_spec(spec)
        sys.modules[spec.name]=src
        spec.loader.exec_module(src)
    return src,src.build_engine(engine23.simulate)


def macro(inputs,cache):
    # HYG is a US credit indicator, outside the orderable geographic list.
    prices={}
    for key in ['base','tail']:
        name,digest=INPUT[key]
        path,=inputs.rglob(name)
        with path.open('rb') as handle:
            assert file_digest(handle,'sha256').hexdigest()==digest
        with ZipFile(path) as arc:
            if key=='base':
                hist=from_csv(arc,'eu_original_retest_20261031/raw/_repeat1/HYG.csv')
                prices[key]=hist.Close.loc[:'2026-07-01']
            else:
                tail=from_csv(arc,'quotes/USA_HYG.csv')
                prices[key]=tail.adj_close*tail.bridge_scale_only
    with np.load(cache/'USA.npz') as data:
        tick=pd.Index(data['names'])
        us=pd.DataFrame(data['close'][:,tick.get_indexer(['SPY','IEF'])],index=pd.DatetimeIndex(data['dates']),columns=['SPY','IEF'])
    us['HYG']=pd.concat(prices.values()).reindex(us.index)
    ret=us.SPY.pct_change(fill_method=None)
    return pd.DataFrame({'market':us.SPY/us.SPY.rolling(200,min_periods=150).mean()-1,
                         'credit':(us.HYG/us.IEF).pct_change(21,fill_method=None),
                         'vol':ret.rolling(20,min_periods=15).std()*np.sqrt(252)})


def fraction(test,valid):
    return (test & valid).sum(axis=1).div(valid.sum(axis=1).replace(0,np.nan))


def native_gross(close,us):
    # Regional participation among observed lines. US factors always end before local order day.
    a=us.reindex(close.index-pd.Timedelta(days=1),method='ffill').set_axis(close.index)
    p21,p63=[close.shift(h) for h in (21,63)]
    m63=close.rolling(63,min_periods=40).mean()
    m126=close.rolling(126,min_periods=80).mean()
    def above(ref):
        return fraction(close>ref,close.notna()&ref.notna()).shift()
    weak=pd.concat([a.market<-.025,above(p63)<.40,above(m126)<.40,a.credit<0,a.vol>.20],axis=1).sum(axis=1)
    severe=(a.market<-.08)&(above(p21)<.32)&(above(m63)<.32)&(a.vol>.24)
    return pd.Series(np.select([severe,weak>=4],[.66,.945],default=1.),index=close.index)


def reserve_confirm(market,cal):
    cat=metadata(market)
    frames=[]
    for f in sorted((PROJECT/'u76/results'/market).glob('CANDIDATI_[0-9][0-9][0-9][0-9].csv.gz')):
        g=pd.read_csv(f,usecols=['date','ticker','eligible','rank','known','score_date'],parse_dates=['date','known','score_date'])
        frames.append(g[g.eligible & g.ticker.isin(cat.index) & g['rank'].notna()])
    r=pd.concat(frames)
    r['family']=r.ticker.map(cat.family)
    output=[]
    for day,row in cal.iterrows():
        pool=r[r.date.dt.to_period('M').eq(day.to_period('M'))]
        assert (pool[['known','score_date']].max(axis=1)<day).all()
        roster=pool.sort_values('rank').drop_duplicates('family').head(10)
        pair=[row.a,row.b] if pd.notna(row.a) else []
        output.append(all(cat.family[t] in set(roster.family) for t in pair))
    return np.array(output)


@dataclass
class Market:
    name:str
    q:dict
    days:pd.DatetimeIndex
    plans:pd.DataFrame
    close:pd.DataFrame
    unmodified:np.ndarray
    reserve:pd.DataFrame


def prepare(market,cache,us,end=LAST,*,plans=None):
    if plans is None:
        plans=pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date','known']).query('market==@market').set_index('date')
    cal=plans.loc[:end].copy()
    assert (cal.known<cal.index).all()
    bm=BM[market]
    with np.load(cache/(market+'.npz')) as bars:
        all_days=pd.DatetimeIndex(bars['dates'])
        n=all_days.searchsorted(end,side='right')
        full=all_days[:n]; ids=pd.Index(bars['names'])
        op,cl,lo=[pd.DataFrame(bars[k][:n],index=full,columns=ids) for k in ('open','close','low')]
    days=full[full>=FIRST]
    gross=native_gross(cl,us)
    # No strategy can buy outside the frozen pair, baseline benchmark or cash.
    names=sorted(set(cal.a.dropna())|set(cal.b.dropna())|{bm})
    prev=cl.ffill().shift()
    gaps=op/prev-1
    gap1=fraction(gaps<-.01,gaps.notna()).fillna(0.)
    gapneg=fraction(gaps<0,gaps.notna()).fillna(0.)
    op,lo,cl,prev,gaps=[x.loc[:,names] for x in (op,lo,cl,prev,gaps)]
    currency='USD' if market=='USA' else 'EUR'
    cash=len(names)
    allnames=pd.Index(names+[currency+'_CASH_A',currency+'_CASH_B'])
    q={'dates':days.to_numpy(),'tickers':allnames.to_numpy(),
       'events':days.isin(cal.index),'ud1':gap1.loc[days].to_numpy(),'uneg':gapneg.loc[days].to_numpy(),
       'g':gross.loc[days].to_numpy()}
    d=len(days)
    def padded(x,fill):
        return np.column_stack([x.loc[days],np.full((d,2),fill)])
    for k,data in [('O',op.fillna(prev)),('L',lo.fillna(prev)),('C',cl.ffill()),('PC',prev)]:
        q[k]=padded(data.fillna(1.),1.)
    q['observed']=padded(op.notna(),True)
    q['low_observed']=padded(lo.notna(),True)
    q['gap']=padded(gaps.fillna(0),0.)
    q['UH']=q['SA']=np.zeros_like(q['O'],dtype=bool)  # unused by prearmed stops, ordinary_alarm is off
    cal['confirmed']=reserve_confirm(market,cal)
    corr=[]; reserves=[]
    log=np.log(cl).diff()
    for day,p in cal.iterrows():
        hist=log.loc[log.index<day,[p.a,p.b]].tail(63).dropna() if pd.notna(p.a) else pd.DataFrame()
        rho=hist.iloc[:,0].corr(hist.iloc[:,1]) if len(hist)>=45 else np.nan
        corr.append(rho)
        halve=rho>=.8 and not p.confirmed and pd.notna(p.trend_riserva)
        reserves.append((.5,.5 if p.trend_riserva>0 else 0.) if halve else (1.,0.))
    cal['corr']=corr
    reserve=pd.DataFrame(reserves,index=cal.index,columns=['target','target_benchmark'])
    reserve['known']=cal.known
    grid=cal.reindex(days,method='ffill')
    for key,leg in [('d1','a'),('d2','b')]:
        q[key]=np.array([[allnames.get_loc(t) if pd.notna(t) else cash for t in grid[leg]]])
    q['weights']=np.full((1,d),.5)
    q['alt']=np.full((1,d),-1)
    q['risk_mode']=np.zeros(d,dtype=int)
    for (a,b),g in grid.dropna(subset=['a','b']).groupby(['a','b']):
        series=log[a].rolling(63,min_periods=45).corr(log[b]).shift()
        q['risk_mode'][days.get_indexer(g.index)]=series.loc[g.index].lt(.70).to_numpy(dtype=int)
    # Invoke the same source functions as the native core, with the local benchmark.
    old=core24.BM[market]
    core24.BM[market]=bm
    try:
        tape,recovery,_,_=core24.signals(q,market)
    finally:
        core24.BM[market]=old
    q['recovery']=recovery
    q['cooldown_rule']=np.where(recovery,2,0)
    return Market(market,q,days,cal,cl,tape['PROFIT_RAMP'],reserve)
