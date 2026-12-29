"""Rigenera la parte di U94 effettivamente letta da U109 e oscura i dati dal giorno di decisione."""
from pathlib import Path
import sys,warnings,contextlib
from zipfile import ZipFile
from unittest.mock import patch
import numpy as np,pandas as pd
a,b,inputs,out=[Path(x).resolve() for x in sys.argv[1:5]]
m=sys.argv[5]
out.mkdir(parents=True,exist_ok=True)
F=a/'inputs/Perseo_F29/frozen';P=F/'project'
sys.path.insert(0,str(P/'u109'))
import prova as u, posizioni as po,selezione as s,panel,shortlist
cache=Path('base109')
with np.load(cache/(m+'.npz')) as bars:
    original={k:bars[k] for k in bars.files}
days=pd.DatetimeIndex(original['dates'])
baseline=pd.read_csv(a/f'W09/{m}_piani.csv',parse_dates=['date','known']).set_index('date')[['known','a','b']]
old=pd.read_csv(P/'u94/results/decisioni.csv.gz',parse_dates=['date']).query("market==@m and method=='ROSA_SECONDA'").set_index('date')
meta=u.metadata(m)
ranks=pd.concat([pd.read_csv(x,parse_dates=['date','known','score_date']) for x in sorted((P/'u76/results'/m).glob('CANDIDATI_*.csv.gz'))],ignore_index=True)
assert not ranks.duplicated(['date','ticker']).any()
assert (ranks[['known','score_date']].max(axis=1)<ranks.date).all()
def rankmap(rank):
    v=rank[rank.eligible&rank['rank'].notna()&rank.ticker.isin(meta.index)].copy()
    v['family']=v.ticker.map(meta.family)
    v['month']=v.date.dt.to_period('M')
    v=v.sort_values('rank').drop_duplicates(['month','family'])
    return dict(list(v.groupby('month')))
spare=ranks.copy()
if m=='EU':
    alt=pd.read_csv(F.parent/'results/calendar_eu.csv.gz',parse_dates=['date','last_local_session'])
    key=['date','ticker']
    alt=alt.set_index(key).rename(columns={'last_local_session':'known'})
    spare=spare.set_index(key)
    for k in ('known','eligible','rank'):spare.loc[alt.index,k]=alt[k]
    spare=spare.reset_index()
    with ZipFile(next(inputs.rglob('Perseo_F21_F23*.zip'))) as arc:
        f21=pd.read_csv(arc.open('mask_full.csv.gz'),compression='gzip',parse_dates=['date']).rename(columns={'index':'ticker'})
    joined=alt.reset_index().merge(f21[key+['eligible']],on=key,validate='1:1')
    missing=joined[joined.eligible_x.ne(joined.eligible_y)]
    assert len(missing)==15 and missing['rank'].notna().sum()==12 and missing.eligible_x.all()
    filtered=spare.set_index(key)
    filtered.loc[missing.set_index(key).index,'eligible']=False
    filtered=filtered.reset_index()
src=pd.read_csv
sourcehold=u.book_at_close
latest=pd.Timestamp('2026-11-02')
warnings.filterwarnings('ignore',category=RuntimeWarning)
def run(cut,mode,rank):
    k=days.searchsorted(cut,side='right')
    past={c:(v if c=='names' else v[:k].copy()) for c,v in original.items()}
    if mode=='solo_U91':
        with np.load(Path('base92')/(m+'.npz')) as bars:
            past={key:bars[key] for key in bars.files}
    for key in ['open','high','low','close','volume']:
        if mode=='estremi':past[key][-1]=1e8
        if mode=='oscurato':past[key][-1]=np.nan
    def load(f,*args,**kw):
        assert Path(f).name==m+'.npz'
        return contextlib.nullcontext(past)
    def read(f,*args,**kw):
        key=Path(str(f)).name
        if key.startswith('CANDIDATI_'):
            v=ranks if mode=='solo_rosa_F29' else rank
            tea=v[(v.date<=cut)&(v.date.dt.year==int(key[10:14]))]
            return tea[kw['usecols']].copy()
        if key=='decisioni.csv.gz':return rosa.copy()
        limit=cut
        if key.startswith('ORDINI_') or key.startswith('NASTRO_'):
            f=a/'W09'/(m+('_MOMENTUM_2020.csv' if key.startswith('ORDINI_') else '_marks.csv.gz'))
            if mode in ('oscurato','estremi'):limit=cut-pd.Timedelta('1d')
        value=src(f,*args,**kw)
        if 'date' in value and pd.api.types.is_datetime64_any_dtype(value.date):
            value=value.loc[value.date<=limit].copy()
        return value
    def hold(name,dates,end):
        days2=[d for d in dates if d<cut] if mode in ('oscurato','estremi') else dates
        book=sourcehold(name,days2,end) if len(days2) else {}
        if cut not in days2:book[cut]=[]
        return book
    with patch.object(pd,'read_csv',read),patch.object(np,'load',load),patch.object(u,'book_at_close',hold),patch.object(po,'book_at_close',hold):
        frame=panel.frame(m,cache,cut)[['date','known','ticker','family','cluster','mom252','market_on']]
        assert (frame.known<frame.date).all()
        def subset(*_):return frame[['date','known','ticker','family','cluster']].copy()
        u.frame=s.frame=po.frame=subset
        v=ranks if mode=='solo_veto_F29' else rank
        hist=rankmap(v[v.date<=cut])
        rosa=pd.DataFrame(shortlist.targets(frame,hist,cut)).query("method=='ROSA_SECONDA'").assign(market=m).replace('',np.nan)
        plans,_,_=u.build(m,cache,Path('donatori04'),cut)
    sel=plans['INTRAMESE' if m=='TR' else 'SOSTITUTO'][['known','a','b']].dropna()
    sel=sel[sel.index<latest]
    assert (sel.known<sel.index).all()
    rosa=rosa.set_index('date').loc[:'2026-10-31',['a','b']]
    return frame,rosa,sel
def compare(test,ref):
    ref=ref.loc[:test.index.max()] if len(test) else ref.iloc[:0]
    assert ref.index.equals(test.index)
    return (test.fillna('')!=ref[test.columns].fillna('')).any(axis=1)
res=[]
def report(cut,mode):
    f,r,x=run(cut,mode,filtered if mode=='filtrato_F29' else spare if mode.endswith('F29') else ranks)
    a0=compare(r,old)
    a1=compare(x,baseline)
    rows=dict(area=m,taglio=cut.date(),test=mode,righe_U94=len(f[f.date.between('2020-01-01','2026-10-31')]),rotazioni_U94=len(r),diverse_U94=a0.sum(),prima_U94=a0.index[a0][0].date() if a0.any() else '',piani_U109=len(x),diversi_U109=a1.sum(),prima_U109=a1.index[a1][0].date() if a1.any() else '')
    if mode=='intero':
        original=pd.read_csv(a/f'rebuild/{m}2026-11-02_gruppi.csv.gz',parse_dates=['date','known'])
        pd.testing.assert_frame_equal(original,f[original.columns],check_dtype=False)
        assert len(x)==len(baseline)
    print(rows,flush=True)
    res.append(rows)
    pd.DataFrame(res).to_csv(out/f'prefissi_{m}.csv',index=False)
    if mode.endswith('F29') or mode=='solo_U91':
        t=x.join(baseline,rsuffix='_old')
        t.loc[a1].to_csv(f'privato_{mode}_{m}.csv')
        if mode=='filtrato_F29':
            x0=src('privato_calendario_F29_EU.csv',parse_dates=['date','known','known_old']).set_index('date')
            pd.testing.assert_frame_equal(x0,t.loc[a1],check_freq=False)
        pd.DataFrame(dict(area=m,test=mode,data=a1.index,diversa_U94=a0.reindex(a1.index,fill_value=False),diversa_U109=a1)).to_csv(out/f'cause_{mode}_{m}.csv',index=False)
    else:assert not (a0.any() or a1.any())
report(latest,'intero')
if m=='EU':
    for meth in ['calendario_F29','solo_rosa_F29','solo_veto_F29','filtrato_F29']:report(latest,meth)
if m=='USA':report(latest,'solo_U91')
cuts=[g.index.min() for _,g in baseline.groupby(baseline.index.year)]
cuts+=list(pd.to_datetime(['2024-06-14','2025-06-30']))+[baseline.index.max()]
for cut in sorted(set(cuts)):report(cut,'oscurato')
for cut in [baseline.index[0],baseline.index[-1]]:report(cut,'estremi')
