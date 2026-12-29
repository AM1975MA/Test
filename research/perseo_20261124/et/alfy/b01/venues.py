"""Point-in-time evidence on Xetra. Keep snapshots separate from transaction prices."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import re,zipfile,hashlib
import pandas as pd
from sources import root,download
from esma import groups

def inventory():
    a,b=groups()
    return {**a,**b,'FULINS_C_20261031_01of01.zip':'https://firds.esma.europa.eu/firds/FULINS_C_20261031_01of01.zip'}

def tag(b,key):
    s=b.partition(b'<'+key+b'>')[2]
    return s.partition(b'<')[0].decode('utf-8')

def parse(fname):
    out=root.parent/'tmp'/fname.replace('zip','parquet')
    f=root/fname
    if not f.exists():return None
    if out.exists() and out.stat().st_mtime>f.stat().st_mtime:return fname
    with zipfile.ZipFile(f) as z:
        assert len(z.namelist())==1
        data=z.read(z.namelist()[0])
    assert data.count(b'<RefData>')==data.count(b'</RefData>')>0
    dt=fname[9:17]
    assert tag(data[:2000],b'Dt').replace('-','')==dt
    vals=[]
    token=b'<TradgVnRltdAttrbts><Id>XETA</Id>'
    count=data.count(token)
    for it in re.finditer(token,data):
        i=it.start()
        x=data[data.rfind(b'<RefData>',0,i):data.find(b'</RefData>',i)]
        if not tag(x,b'ClssfctnTp').startswith('CE'):continue
        vals.append((dt,tag(x,b'Id'),tag(x,b'ClssfctnTp'),tag(x,b'NtnlCcy'),
                    tag(x,b'FrstTradDt')[:10],tag(x,b'TermntnDt')[:10],tag(x,b'FrDt')[:10]))
    assert len(vals)>800 and len(vals)<=count,(fname,len(vals))
    df=pd.DataFrame(vals,columns=['snapshot','isin','cfi','nominal_currency','first','termination','publication_from'])
    assert df['isin'].str.len().eq(12).all()
    df.to_parquet(out,index=False)
    return fname

def build(partial=False):
    (root.parent/'tmp').mkdir(exist_ok=True)
    links=inventory()
    if not partial:
        need={k:v for k,v in links.items() if not (root/k).exists()}
        if need:download(need,'retry_firds')
    with ProcessPoolExecutor(max_workers=3) as pool:
        a=[s for s in pool.map(parse,sorted(links)) if s]
    print('Parsed',len(a),len(links),flush=True)
    if partial:return
    q=pd.concat([pd.read_parquet(root.parent/'tmp'/s.replace('zip','parquet')) for s in a],ignore_index=True)
    # First trading and termination are attributes of the particular publication only.
    q['snapshot']=pd.to_datetime(q.snapshot,format='%Y%m%d')
    for col in ['first','termination','publication_from']:
        q[col]=pd.to_datetime(q[col],errors='coerce')
    q['conflict']=q.duplicated(['snapshot','isin'],keep=False)
    q['observed_active']=~q.conflict & (q['first']<=q.snapshot) & (q.publication_from<=q.snapshot) & (q.termination.isna()|(q.termination>q.snapshot))
    q.to_parquet('private/xeta.parquet',index=False)
    snap=q.groupby('snapshot').agg(ids=('isin','nunique'),duplicates=('conflict','sum'),active=('observed_active','sum'),terminated=('termination','count'))
    snap.to_csv('results/firds_dates.csv')
    ib=q[q.observed_active].groupby('isin').snapshot.agg(['min','max','count'])
    ib.to_parquet('private/xeta_intervalli_osservati.parquet')
    last=snap.index[-1]
    ceased=q[(q.termination<=last)&(q.termination>='2020-01-01')]
    tab=dict(snapshots=len(a),indexed=len(links),first=str(snap.index.min().date()),last=str(last.date()),
        max_gap=int(snap.index.to_series().diff().dt.days.max()),unique=int(len(ib)),
        final=int(snap.active.iloc[-1]),former=int((ib['max']<last).sum()),
        ids_with_termination_field=int(ceased['isin'].nunique()),dated_terminations_active_before=int(ceased.loc[ceased['isin'].isin(ib.index),'isin'].nunique()))
    import json
    Path('results/firds.json').write_text(json.dumps(tab,indent=2)+'\n')
    print(tab)
if __name__=='__main__':
    import sys
    build('partial' in sys.argv)
