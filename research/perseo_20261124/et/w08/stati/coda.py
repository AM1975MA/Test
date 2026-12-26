from pathlib import Path
src=Path('ricostruisci.py').read_text()
exec(src[:src.index('for name in sys.argv')])
from types import SimpleNamespace
import inspect
from unittest.mock import patch
from zipfile import ZipFile
import forward,veto,review_selection
proj=Path('../../orig/Perseo_F29/frozen/project')
sys.path.insert(0,str(proj/'u56')); import replay56
root=Path('../u75/lib')
paths=dict(zip(['bars','overlap','pairs'],[next(root.rglob('OLC100_'+s+'*.zip')) for s in ('2026','CAPTURE','FORWARD')]))
study=SimpleNamespace(**locals().copy())
BEGIN=pd.Timestamp('2026-07-01')
def archive(p,n):return next(p.rglob(n))
def extend(name):
    if name=='TR':
        global END
        END=pd.Timestamp('2026-11-13')
        a=(proj/'u59/run59.py').read_text()
        exec(a[a.index("def append_bars"):a.index("def raw_prices")],globals())
        z=pd.read_csv('../../W06/ingressi/TR.csv.gz',parse_dates=['signal_date'],float_precision='round_trip')
        return read_sources(study,previous.state('TR'),dict(np.load('priv/TAIL_TR.npz')),z,paths,Path('priv'))[0]
    if name=='EU':
        END=pd.Timestamp('2026-11-12')
        a=(proj/'u55/run55.py').read_text()
        exec(a[a.index("def market_tail"):a.index("class MatchDiagnostics")],globals())
        z=pd.read_csv('../../W06/ingressi/EU.csv',parse_dates=['signal_date'],float_precision='round_trip')
        hist=pd.concat([local,z.loc[z.signal_date>=BEGIN,local.columns]])
        return market_tail(study,root,z,hist)[0]
    base=previous.state('USA')
    ddfirst,v6,*_=forward.imports(source)
    with ZipFile(paths['bars']) as bars,ZipFile(paths['overlap']) as anchors,ZipFile(paths['pairs']) as ranks:
        q,_=forward.price_bridge(base,'USA',bars,anchors)
        forward.bridge_targets(base,q,forward.score_pairs(ranks,'USA'))
        forward.bridge_risk(base,q,'USA',ddfirst,v6,None)
        for f in ranks.namelist():
            if f.endswith('/USA_OLC19_CONTEXTUAL_FORWARD_SCORES.csv'):ranks.extract(f,ROOT)
    from new_prices import extend as us
    q=us(q,previous,ROOT/"PERSEO_U35"/"new_quotes")[0]
    days=pd.DatetimeIndex(q['dates'])
    ctx=review_selection.context(previous,q,days)
    marks=np.flatnonzero(q['events'])
    scores=veto.official_scores(q,days,marks)
    return prepare_market('USA',ctx,scores,[],marks,previous,replay,engine)
for name in sys.argv[1:] or GEO:
    m=extend(name)
    ctx=m.ctx
    cover=m.coverage
    q,dates,signal,corr,benchmark=ctx
    code=src[src.index('    fit=Predictor'):].replace('priv/','tail/')
    exec('if True:\n'+code)
