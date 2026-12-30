"""Compute on one shared price panel per exchange and separate folders per threshold."""
import multiprocessing as mp,sys,time,os,gc
from concurrent.futures import ProcessPoolExecutor
from panel_g import *
import build_f as generator
import evaluate_f as model
from models import names
from noise_g import LEVELS
BASE=1000000
F=Path('../f01/private')
Q=None

def pair(p,level):
    gate=(p['adv']>=level)&(p['check_adv']>=level)
    return dict(p,ready=p['ready']&gate,stress=p['stress']&gate)
def compare_frame(folder,m,suffix):
    import pyarrow.parquet as pq
    target=folder/f'{m}_{suffix}.parquet'
    source=F/target.name
    with target.open('rb') as tf,source.open('rb') as sf:
        if hashlib.file_digest(tf,'sha256').digest()==hashlib.file_digest(sf,'sha256').digest():
            return pq.ParquetFile(target).metadata.num_rows
    a=pd.read_parquet(target)
    b=pd.read_parquet(F/f'{m}_{suffix}.parquet')
    pd.testing.assert_frame_equal(a,b,check_exact=False,atol=1e-10,rtol=1e-10)
    return len(a)
def build(job):
    m,lev=job
    green()
    path=P/str(lev)
    path.mkdir(exist_ok=True)
    generator.P=path
    u=pair(Q,lev)
    stats=generator.make(u,m)
    stored={}
    if lev==BASE and (m!='USA' or P.name=='reference'):
        for field in ['members','features','outcomes']:stored[field]=compare_frame(path,m,field)
    a=pd.read_parquet(path/(m+'_outcomes.parquet'))
    assert (a.exit<=a.maturity).all() and (a.entry<=a.exit).all()
    # Persist outliers and stop for gross unit errors. No filtering by future return.
    largest=a.loc[a.fwd.abs().nlargest(12).index].copy()
    largest.to_csv(path/(m+'_review.csv'),index=False)
    assert a.fwd.abs().max()<1.,('inspect units',m,lev,a.fwd.abs().max())
    (path/(m+'_build.json')).write_text(json.dumps(dict(stats=stats,reference=stored),indent=2))
    print('built',m,lev,'ref',stored,'max absolute return',a.fwd.abs().max(),flush=True)
def evaluate(job):
    m,lev=job
    green()
    path=P/str(lev)
    assert (path/(m+'_build.json')).is_file()
    model.P=path
    log,missing,scores=[],[],[]
    model.runs(m,log,missing,scores)
    a=pd.DataFrame(log)
    assert (a.max_label.dropna()+a.H[a.max_label.notna()]<a.first_test[a.max_label.notna()]).all()
    a.to_csv(path/(m+'_folds.csv'),index=False)
    z=pd.DataFrame(missing,columns=['market','view','H','sid','date','n','observed','status'])
    z.to_csv(path/(m+'_coverage.csv'),index=False)
    g=pd.DataFrame(scores,columns=['market','view','H','sid','date','n','observed','complete']+names)
    g.to_parquet(path/(m+'_ic.parquet'),index=False)
    if lev==BASE and (m!='USA' or P.name=='reference'):
        x=pd.read_parquet(F/'ic.parquet')
        pd.testing.assert_frame_equal(g,x[x.market.eq(m)].reset_index(drop=True),atol=1e-10,rtol=1e-10)
        for v in views:
            for h in [5,21]:compare_frame(path,m,v+'_'+str(h)+'_scores')
    print('scored',m,lev,len(g),flush=True)

def launch(region,action):
    global Q
    green()
    assert (R/'preflight.txt').is_file() and 'passed' in (R/'preflight.txt').read_text()
    us=region=='USA'
    markets=['USA'] if us else ['TR','EU']
    if action=='build':
        files=audit(not us)
        print('checked',files,flush=True)
        Q=add_features(load(us))
        if us and P.name!='reference':
            blocked=Q['ids'].isin(['FRAK','BTF','WBND','FFR'])
            assert blocked.sum()==4 and (P/'reference'/'1000000'/'USA_build.json').exists()
            for v in ['ready','stress']: Q[v][:,blocked]=False
        print('eligible',region,Q['ready'].sum(),flush=True)
    else:
        assert action=='evaluate'
    worker=build if action=='build' else evaluate
    started=time.perf_counter()
    # Original F2 comparator must already have been validated. After quarantine,
    # use a parallel queue with one worker per independent threshold.
    if action=='evaluate' and us and P.name!='reference':
        assert (P/'reference'/'1000000'/'USA_ic.parquet').exists()
        import csv
        with open(P/'USA_gaps.csv') as f:
            assert max(abs(float(a['gap'])) for a in csv.DictReader(f))<.5
        jobs=[('USA',l) for l in [BASE,100000,250000,500000,5000000]]
        n=4
    else:
        for m in markets:worker((m,BASE))
        jobs=[(m,l) for l in LEVELS if l!=BASE for m in markets]
        n=3
    gc.collect()
    with ProcessPoolExecutor(n,mp_context=mp.get_context('fork')) as pool:
        list(pool.map(worker,jobs))
    print(region,action,'finished',time.perf_counter()-started,flush=True)
if __name__=='__main__':launch(*sys.argv[1:])
