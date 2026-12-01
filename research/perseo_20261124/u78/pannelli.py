"""Rebuild forward input columns using frozen U19 source panels, U55 cluster continuation and U59 TR bridge."""
from pathlib import Path
import argparse
import ast
import hashlib
import inspect
import json
import sys
from io import BytesIO
from unittest.mock import patch
from zipfile import ZipFile
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
WORK=Path('work78').resolve()
BEGIN=pd.Timestamp('2026-07-01')
JUNE=BEGIN-pd.Timedelta(days=1)
MONTHS=pd.to_datetime(['2026-06-30','2026-07-31','2026-08-31','2026-09-30','2026-10-30'])
SOURCES={'data':'PERSEO_U19_DATI_COMPLETI.zip','code':'PERSEO_U19_CODICE_RISULTATI.zip',
         'raw':'EU_Original39_RH50_Checkpoint_20261031.zip','tail':'OLC100_20261112_SOURCE_FINAL.zip',
         'tr':'OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip'}


def path(key):
    matches=list(Path('inputs').rglob(SOURCES[key]))+list((WORK/'input').rglob(SOURCES[key]))
    return matches[0]


def setup():
    u19=WORK/'u19';u19.mkdir(parents=True,exist_ok=True)
    inherited=pd.read_csv(PROJECT/'u76/INPUT_SHA256.csv').set_index('name').sha256.to_dict()
    inherited[SOURCES['raw']]='826d2b03865e58317e6edb4aa920cc309d3fcfa164d3779499a648b1620b98b8'
    for key,name in SOURCES.items():
        with path(key).open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest()==inherited[name],name
    with ZipFile(path('code')) as z:
        for n in z.namelist():
            if n.endswith('.py') or n.endswith(('/EU_CLOSE.pkl','/USA_CLOSE.pkl','/EU_CLUSTERS.csv','/USA_CLUSTERS.csv')):
                z.extract(n,u19)
    # This runner needs the source feature functions only. Drop the unused estimator import
    # from the temporary extraction if XGBoost training binaries are absent.
    import importlib.util
    if importlib.util.find_spec('xgboost') is None:
        k,=u19.rglob('source_only/kernel.py')
        s=k.read_text();line='from xgboost import XGBRanker'
        assert s.count(line)==1;k.write_text(s.replace(line,''))
    with ZipFile(path('data')) as z:
        f=json.loads(z.read('data/FEATURES.json'))
    with ZipFile(path('code')) as z:
        for g in ('USA','EU','TR'):
            spec=json.loads(z.read(f'results/fits/{g}_2026/DONE.json'))['prediction_feature_schema']
            assert all(spec[k]==f[k] for k in ('RETURN','HYBRID'))
        for typ,end,var,blob in [('HYBRID','/ma3/producer.py','FEATURES_42','e691376e3a8e0ec1bd38cc5b85a8ebbfa35d0592'),
                                ('RETURN','/source_only/kernel.py','F2D_FEATURES','045e57996b02d481bd23f6e4dfe53738d43008e5')]:
            n,=[n for n in z.namelist() if n.endswith(end)]
            raw=z.read(n);source=ast.parse(raw.decode())
            defs={a.target.id:ast.literal_eval(a.value) for a in source.body if isinstance(a,ast.AnnAssign) and isinstance(a.target,ast.Name) and a.target.id==var}
            for a in source.body:
                if isinstance(a,ast.Assign) and isinstance(a.targets[0],ast.Name) and a.targets[0].id==var:
                    defs[var]=ast.literal_eval(a.value)
            assert list(defs[var])==f[typ]
            actual=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
            assert actual==blob,(typ,actual,blob)
            print(typ,len(f[typ]),'identical upstream source',blob)
    (WORK/'schema.json').write_text(json.dumps({k:f[k] for k in ('RETURN','HYBRID')},indent=2))


def source_function(file,name,scope):
    tree=ast.parse(file.read_text())
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
    sub=ast.Module(body=[node],type_ignores=[]);exec(compile(sub,str(file),'exec'),scope)
    return scope[name]


def original():
    sys.path.insert(0,str(WORK/'u19'))
    import paths19
    import calendar_rebuild as cal
    cal.VENDOR=paths19.VENDOR
    return paths19,cal


def load_bars(market,until):
    root='eu_original_retest_20261031/'
    stem=root+'raw/_repeat1/' if market=='USA' else root+'inputs/eu/source_v4/input/EU165_SPECIALISTS_20261029/'
    bars={}
    with ZipFile(path('raw')) as z,ZipFile(path('tail')) as tail:
        univ=pd.read_csv(z.open(stem+('universe.csv' if market=='USA' else 'input/universe.csv')))
        for t in univ.ticker:
            n=stem+('' if market=='USA' else 'prices/')+t+'.csv'
            old=pd.read_csv(z.open(n),parse_dates=['date'],index_col='date',float_precision='round_trip').sort_index().loc[:BEGIN]
            new=pd.read_csv(tail.open(f'quotes/{market}_{t}.csv'),parse_dates=['date'],index_col='date',float_precision='round_trip')
            new=new.loc[new.index<=until]
            ext=new[['adj_open','adj_high','adj_low','adj_close']].mul(new.bridge_scale_only,axis=0)
            ext.columns=['Open','High','Low','Close'];ext['Volume']=new.Volume
            f=pd.concat([old,ext]); assert f.index.is_unique
            bars[t]=f.loc[f.iloc[:,:4].gt(0).all(axis=1)&np.isfinite(f.iloc[:,:4]).all(axis=1)]
    return bars,univ


def reference(market,kind):
    with ZipFile(path('data')) as z:
        return pd.read_pickle(z.open(f'data/{market}_{kind}.pkl'))


def write_panels(market,c,h,out,schema):
    out.mkdir(exist_ok=True,parents=True);qa=[]
    for kind,new,cols in [('COMPACT',c,schema['RETURN']),('HYBRID',h,schema['HYBRID'])]:
        keys=['signal_date','ticker']
        old=reference(market,kind)
        fields=keys+['source_date']+cols
        left=old.loc[old.signal_date.eq(JUNE),fields].sort_values(keys).reset_index(drop=True)
        right=new.loc[new.signal_date.eq(JUNE),fields].sort_values(keys).reset_index(drop=True)
        pd.testing.assert_frame_equal(left[keys+['source_date']],right[keys+['source_date']],check_dtype=False)
        failures=[]
        for col in cols:
            if not np.allclose(left[col],right[col],atol=1e-8,rtol=1e-8,equal_nan=True):failures.append(col)
        qa.append(dict(market=market,panel=kind,rows=len(left),cols=len(cols),failed=','.join(failures)))
        if failures: raise AssertionError((market,kind,failures))
        both=pd.concat([old.loc[old.signal_date>=pd.Timestamp('2019-12-01'),fields],
                        new.loc[new.signal_date>JUNE,fields]],ignore_index=True)
        assert not both.duplicated(keys).any()
        assert (both.source_date.isna() | both.source_date.le(both.signal_date)).all()
        both.reset_index(drop=True).to_pickle(out/f'{market}_{kind}.pkl')
    pd.DataFrame(qa).to_csv(out/f'{market}_PARITA.csv',index=False)


def build(market,out,until):
    cfg,cal=original()
    from calendar_contract import shifted_monthly_signals
    bars,univ=load_bars(market,until)
    master=pd.DatetimeIndex(sorted(set().union(*(f.index for f in bars.values()))))
    # Keep one observed post-month opening for the original calendar writer; no
    # forward labels from that writer enter any saved prediction feature.
    full_dates=shifted_monthly_signals(master,0,until)
    dates=full_dates[full_dates>=pd.Timestamp('2026-04-01')]
    hist=pd.read_csv(cfg.PANELS/f'{market}_CLUSTERS.csv',parse_dates=['signal_date'])
    adapt=source_function(PROJECT/'u55/score55.py','continuation',dict(inspect=inspect,pd=pd,BEGIN=BEGIN))
    cluster=adapt(cal.build_persistent_membership,hist,full_dates)
    tmp=out/f'native_{market}';tmp.mkdir(exist_ok=True,parents=True)
    with patch.multiple(cal,OUT=tmp,raw_frames=lambda m:(bars,univ),build_persistent_membership=cluster),patch('calendar_contract.shifted_monthly_signals',return_value=dates):
        cal.build(market)
    c=pd.read_pickle(tmp/f'{market}_COMPACT.pkl')
    for t,ix in c.groupby('ticker').groups.items():
        delta=bars[t].Close.diff()
        up=delta.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
        down=(-delta.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
        rsi=(100-100/(1+up/down.replace(0,np.nan))).mask((down==0)&(up>0),100).mask((down==0)&(up==0),50)
        c.loc[ix,'rsi14']=rsi.reindex(c.loc[ix,'source_date']).to_numpy()
    c['rsi14_pct']=c.groupby('signal_date').rsi14.rank(pct=True)
    h=pd.read_pickle(tmp/f'{market}_HYBRID.pkl')
    write_panels(market,c,h,out,json.loads((WORK/'schema.json').read_text()))


def tr_bridge():
    sys.path.insert(0,str(PROJECT/'u59'))
    import rank59
    stage=WORK/'tr';stage.mkdir(exist_ok=True)
    with ZipFile(path('data')) as z, ZipFile(path('tr')) as src:
        trade=pd.read_csv(z.open('data/TR1846_CLASSIFICATION.csv'))
        with np.load(BytesIO(z.read('data/TR1846_OHLCV.npz'))) as f:
            old={k:f[k] for k in f.files}
        days,tail=rank59.bridge(trade,old,z,src,stage)
    hist=pd.DataFrame(old['C'],index=pd.DatetimeIndex(old['dates']),columns=trade['isin'])
    pd.concat([hist,pd.DataFrame(tail,index=days,columns=hist.columns)]).to_pickle(stage/'close.pkl')


def build_tr(out,until):
    cfg,cal=original()
    import prepare19
    sys.path.insert(0,str(PROJECT/'u59'))
    import rank59
    src=WORK/'tr';stage=out/'native_TR';stage.mkdir(parents=True,exist_ok=True)
    # U59 uses the frame only up to the as-of signal. In the independent raw-prefix run
    # physically truncate all source frames and the benchmark before evaluating them.
    if not (stage/'frames').exists():
        if until==pd.Timestamp('2026-11-12'):
            (stage/'frames').symlink_to(src/'frames',target_is_directory=True)
        else:
            (stage/'frames').mkdir()
            for f in (src/'frames').glob('*.pkl'):
                pd.read_pickle(f).loc[:until].to_pickle(stage/'frames'/f.name)
    close=pd.read_pickle(src/'close.pkl').loc[:until]
    eu=out/'native_EU';anchors=stage/'anchors';anchors.mkdir(exist_ok=True)
    old=pd.read_csv(cfg.PANELS/'EU_CLUSTERS.csv',parse_dates=['signal_date'])
    new=pd.read_csv(eu/'EU_CLUSTERS.csv',parse_dates=['signal_date'])
    pd.concat([old,new[new.signal_date>JUNE]]).to_csv(anchors/'EU_CLUSTERS.csv',index=False)
    old=pd.read_pickle(cfg.PANELS/'EU_CLOSE.pkl');new=pd.read_pickle(eu/'EU_CLOSE.pkl')
    pd.concat([old.loc[:JUNE],new.loc[new.index>JUNE]]).loc[:until].to_pickle(anchors/'EU_CLOSE.pkl')
    keys=close.columns.tolist()
    dates=MONTHS[MONTHS<=until]
    c,h,_=rank59.build_panels(prepare19,keys,dates,stage,close,anchors)
    write_panels('TR',c,h,out,json.loads((WORK/'schema.json').read_text()))


if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('action',choices=['setup','USA','EU','TR','bridge'])
    cli.add_argument('--out',type=Path,default=WORK/'panels');cli.add_argument('--until',type=pd.Timestamp,default=pd.Timestamp('2026-11-12'))
    a=cli.parse_args()
    if a.action=='setup': setup()
    elif a.action=='bridge': tr_bridge()
    elif a.action=='TR':build_tr(a.out.resolve(),a.until)
    else:build(a.action,a.out.resolve(),a.until)
