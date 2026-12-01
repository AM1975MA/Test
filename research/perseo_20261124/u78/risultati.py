"""Generate paired ranking, account comparisons and causality checks."""
import argparse
from pathlib import Path
import sys
import json
import shutil
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import numpy as np
import pandas as pd
from pannelli import HERE,PROJECT,WORK
sys.path.insert(0,str(PROJECT/'u77'))
from sintesi import diagnostics,account_summary
from verifica import compare_features
from verify76 import check_prefix

MARKETS=('USA','EU','TR')
CUTS=('2023-06-15','2026-10-15')


def write(df,p):
    df.to_csv(p,index=False,float_format='%.12g',
              compression={'method':'gzip','mtime':0} if p.suffix=='.gz' else None)

def simultaneous_ic(stats):
    observed=stats[stats.ready & stats.maturity.notna()].copy()
    observed['month']=pd.to_datetime(observed.day).dt.to_period('M')
    wide=observed.pivot(index='month',columns=['market','mode'],values='orth_ic')
    wide=wide.reindex(pd.period_range(wide.index.min(),wide.index.max(),freq='M'))
    x=wide.to_numpy();n=len(x);rng=np.random.default_rng(7801)
    starts=rng.integers(0,n,(5000,(n+5)//6))
    indices=((starts[:,:,None]+np.arange(6))%n).reshape(5000,-1)[:,:n]
    means=np.nanmean(x[indices],axis=1);point=np.nanmean(x,axis=0)
    se=np.nanstd(means,axis=0,ddof=1)
    critical=np.quantile(np.nanmax(abs((means-point)/se),axis=1),.95)
    return pd.DataFrame(dict(ic=point,months=np.isfinite(x).sum(axis=0),
                    low=point-critical*se,high=point+critical*se),index=wide.columns).reset_index()


def make_zip(path,files):
    with ZipFile(path,'w') as archive:
        for name,f in sorted(files.items()):
            entry=ZipInfo(name,(2026,12,1,0,0,0));entry.compress_type=ZIP_DEFLATED
            archive.writestr(entry,f.read_bytes())


def check_raw(market,work):
    schema=json.loads((work/'schema.json').read_text())
    for name in ('COMPACT','HYBRID'):
        a=pd.read_pickle(work/'panels'/f'{market}_{name}.pkl')
        b=pd.read_pickle(work/'panel_prefix'/f'{market}_{name}.pkl')
        a=a[a.signal_date<='2026-10-15'].sort_values(['signal_date','ticker']).reset_index(drop=True)
        b=b.sort_values(['signal_date','ticker']).reset_index(drop=True)
        pd.testing.assert_frame_equal(a,b,check_dtype=False,check_exact=False,rtol=1e-12,atol=1e-12)
    return dict(market=market,test='raw_cut',cut='2026-10-15',detail='Regenerated raw extension and historical matrices match',status='PASS')


def main(work,out):
    out.mkdir(exist_ok=True,parents=True)
    stats=pd.concat([pd.read_csv(work/'full'/m/'MESI.csv') for m in MARKETS],ignore_index=True)
    write(diagnostics(stats),out/'RANKING.csv');write(stats,out/'RANKING_MENSILE.csv.gz')
    write(simultaneous_ic(stats),out/'IC_SIMULTANEI.csv')
    summary,effects,orders=account_summary(work/'accounts')
    write(summary,out/'CONTI.csv');write(effects,out/'ATTRIBUZIONE.csv.gz');write(orders,out/'VERIFICA_ACQUISTI.csv')
    expected={(m,v,b) for m in MARKETS for v in ('ML42','COMPACT125','CLUSTER12','TECNICHE8') for b in (15,30)}
    expected.update((m,v,b) for m in ('EU','TR') for v in ('ML42_LOCALE','COMPACT125_LOCALE') for b in (15,30))
    assert len(orders)==len(expected) and set(orders[['market','mode','bps']].itertuples(index=False,name=None))==expected
    checks=[];pairs=[];primary_orders=[]
    for name in ('NAV.csv.gz','ORDINI.csv.gz'):
        base=pd.read_csv(PROJECT/'u76/results/TR'/name).query("method=='U76'").reset_index(drop=True)
        local=pd.read_csv(work/'accounts/COMPACT125_LOCALE/TR'/name).query("method=='U76'").reset_index(drop=True)
        pd.testing.assert_frame_equal(base,local,check_exact=True)
        checks.append(dict(market='TR',test='local_only_vs_U76',cut='2026-11-13',
                           detail=f'{name}: all {len(base)} portfolio rows identical at both costs',status='PASS'))
    for m in MARKETS:
        checks.append(check_raw(m,work))
        checks_data=pd.read_csv(work/'panels'/f'{m}_PARITA.csv')
        assert len(checks_data)==2 and checks_data.failed.isna().all()
        checks.extend(dict(market=m,test='source_parity',cut='2026-06-30',detail=f'{r.panel}: {r.cols} columns on {r.rows} rows',status='PASS') for r in checks_data.itertuples())
        for d in CUTS:
            n=compare_features(work/'full'/m,work/d/m,d)
            nav,order=check_prefix(work/'accounts/ML42'/m,work/'prefix'/d/'ML42'/m,d)
            checks.append(dict(market=m,test='decision_cut',cut=d,detail=f'{n} fits/dates, {nav} nav rows, {order} orders',status='PASS'))
        market=work/'accounts/ML42'/m
        buy=pd.read_csv(market/'GIUSTIFICAZIONI.csv.gz');buy.insert(0,'market',m);primary_orders.append(buy)
        sc=pd.read_csv(work/'full'/m/'PUNTEGGI.csv.gz')
        for (mode,day),g in sc.groupby(['mode','day']):
            original=g.nlargest(2,'native').ticker.tolist();new=g.nlargest(2,'applied').ticker.tolist()
            if original!=new:
                pairs.append(dict(market=m,mode=mode,day=day,signal=g.signal.iloc[0],
                                  old='|'.join(original),new='|'.join(new),membership_changed=set(original)!=set(new)))
        files={f'segnale/{p.name}':p for p in (work/'full'/m).glob('*') if p.name!='FEATURE_ESITI.csv.gz'}
        for name in ['ORDINI.csv.gz','NAV.csv.gz','PIANI_15.csv','PIANI_30.csv','FIT.csv','VETO_15.csv','VETO_30.csv']:
            files['conto/'+name]=market/name
        make_zip(out/f'EVIDENZE_{m}.zip',files)
        shutil.copyfile(work/'full'/m/'FEATURE_ESITI.csv.gz',out/f'INPUT_TOP10_{m}.csv.gz')
    write(pd.DataFrame(checks),out/'CONTROLLI.csv');write(pd.DataFrame(pairs),out/'CAMBI_TOP2.csv')
    write(pd.concat(primary_orders,ignore_index=True),out/'ACQUISTI_ML42.csv.gz')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,default=WORK);p.add_argument('--out',type=Path,default=HERE/'results')
    a=p.parse_args();main(a.work,a.out)
