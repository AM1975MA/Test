"""Use the original parsers, storing only necessary time-indexed reference fields."""
from pathlib import Path
import sys,hashlib,time,concurrent.futures as cf,urllib.request,json
import pandas as pd,numpy as np
from fetch_refs import root,inventory
sys.path.extend(['../c01/alfy/b01','../c01'])
import registry,venues,delta_check,prior_reference
from panel_f import calendar
P=Path('private')
R=Path('results')
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def compare(file,prev):
    h=pd.read_csv('../e01/private/inputs.csv').set_index('name').loc['private/'+prev,'sha256']
    print(file,digest(file),h,flush=True)
    assert h==digest(file)
def monthly():
    files=sorted(root.glob('book_*'))
    assert len(files)==83
    with cf.ProcessPoolExecutor(2) as pool:
        a=[i for rows in pool.map(registry.parse,files) for i in rows]
    d=pd.DataFrame(a,columns=['period_end','key','name','ticker','currency','income','million_eur'])
    d.period_end=pd.to_datetime(d.period_end)
    d['month']=d.period_end.dt.to_period('M').astype(str)
    d.million_eur=pd.to_numeric(d.million_eur,errors='coerce')
    d['conflict']=d.duplicated(['month','key','currency'],keep=False)
    path=P/'db.parquet'
    d.to_parquet(path,index=False)
    compare(path,'db.parquet')
def weekly():
    venues.root=root
    Path('tmp').mkdir(exist_ok=True)
    m=inventory()
    names=sorted(k for k in m if k.startswith('FULINS'))
    assert len(names)==359
    with cf.ProcessPoolExecutor(2) as pool:
        while True:
            pending=[k for k in names if not Path('tmp',k.replace('zip','parquet')).exists()]
            if not pending:break
            ok=[k for k in pending if (root/k).exists() and digest(root/k)==m[k][1]]
            if ok:
                list(pool.map(venues.parse,ok))
                print('weekly',len(names)-len(pending)+len(ok),flush=True)
            elif len(pd.read_csv(R/'input_status.csv'))==500:raise RuntimeError(pending)
            else:time.sleep(5)
    q=pd.concat([pd.read_parquet(Path('tmp',s.replace('zip','parquet'))) for s in names],ignore_index=True)
    q['snapshot']=pd.to_datetime(q.snapshot,format='%Y%m%d')
    for col in ['first','termination','publication_from']:
        q[col]=pd.to_datetime(q[col],errors='coerce')
    q['conflict']=q.duplicated(['snapshot','isin'],keep=False)
    q['observed_active']=~q.conflict & (q['first']<=q.snapshot) & (q.publication_from<=q.snapshot) & (q.termination.isna()|(q.termination>q.snapshot))
    q.to_parquet(P/'xeta.parquet',index=False)
    compare(P/'xeta.parquet','xeta.parquet')
def delta():
    # The complete index changes daily. Compare immutable publication records on the four windows.
    m=inventory()
    idx=root/'index_current'
    if not idx.exists():
        with urllib.request.urlopen(m['dltidx'][0],timeout=45) as f:idx.write_bytes(f.read())
    d=json.loads(idx.read_bytes())['response']
    assert len(d['docs'])==d['numFound']
    spans=[('2020-07-11','2020-07-24'),('2020-12-26','2021-01-05'),('2022-04-30','2022-05-10'),('2025-01-18','2025-01-31')]
    live={i['file_name']:i['publication_date'][:10] for i in d['docs'] if any(a<i['publication_date'][:10]<b for a,b in spans)}
    names=sorted(k for k in m if k.startswith('DLTINS'))
    assert len(names)==57 and set(live)==set(names) and all(live[k].replace('-','')==k[7:15] for k in names)
    print('delta index checked',len(names),flush=True)
    (R/'index.json').write_text(json.dumps(dict(old=m['dltidx'][1],new=digest(idx),files=len(live),same_windows=True),indent=2)+'\n')
    (root/'dltidx').write_bytes(idx.read_bytes())
    prior_reference.W=root
    prior_reference.R=Path('../c01/results')
    hits=[]
    for k in names:
        assert digest(root/k)==m[k][1]
        hits.extend(delta_check.extract(root/k))
    a=pd.DataFrame(hits,columns=['publication','isin','category'])
    a.publication=pd.to_datetime(a.publication,format='%Y%m%d')
    a.to_parquet(P/'updates.parquet',index=False)
    expected=pd.read_csv('../c01/results/delta_dates.csv',parse_dates=['publication']).set_index('publication')
    assert (a.groupby('publication')['isin'].nunique().reindex(expected.index,fill_value=0)==expected.changes).all()
    q=pd.read_parquet(P/'xeta.parquet')
    cal=calendar(False)
    ids=pd.Index(sorted(pd.read_csv('../c01/private/XETRA_keys.csv').key.unique()))
    ref=prior_reference.with_delta(cal,ids,q,a)
    for date in ['2020-07-22','2021-01-05','2022-05-10','2025-01-30','2026-03-26']:
        day=pd.Timestamp(date)
        prefix=prior_reference.with_delta(cal[cal<=day],ids,q[q.snapshot<day],a[a.publication<day])
        np.testing.assert_array_equal(prefix,ref[cal<=day])
    np.savez_compressed(P/'xeta_mask.npz',mask=ref,ids=ids.to_numpy(dtype=str),dates=cal.to_numpy())
    print(ref.shape,ref.sum(),flush=True)
if __name__=='__main__':
    for job in sys.argv[1:]:globals()[job]()
