"""Rejoin the actual upstream scores to the frozen monthly roster before any outcome is considered."""
import os,sys,hashlib,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path('../hf_mensile').resolve()))
from setup_data import Q,P,S,K,H,B,D,M,select_panel
import conto as c
FILES={
'PERSEO_U40_PREVISIONI_EU_TRADE_20261127.zip':('2de2ad286f30f4d8e0cba67c082944a0304fd1f668e6c95becd1d151ae89d987','LOCAL_SCORES.csv.gz'),
'OLC99_Economic_Top10_Allocazione_20261112_VERIFICATO.zip':('0659c1d91c233851b2380f54f442a376704308e07a5d026cf1f3b38d8c768672','USA_SCORES.csv.gz'),
'OLC100_FORWARD_TOP2_20261112_VERIFICATO.zip':('c7dbf293880ffcb1b7fdd1fd332a3ed3292dbd7a7625f34bc03aae7dd07b1be5','USA_OLC19_CONTEXTUAL_FORWARD_SCORES.csv')}
EXT={'EU':('../u55/results/SCORES_LOCAL_EU.csv','3193007f405f5c6c4efcfa0d121accdad3555e56a1cbe59f33083b69d35f423c'),
     'TR':('../u59/results/SCORES_LOCAL_TR.csv.gz','c0bce0855022cdd55a6f0ee5dcdc18ffc7aa303fd47b4985924cb6f84944d074')}
def scores():
    out=[]
    for fn,(digest,target) in FILES.items():
        path,=Path(os.environ['HF08_ARCHIVES']).rglob(fn)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
        with zipfile.ZipFile(path) as z:
            p,=[k for k in z.namelist() if k.endswith('/'+target)]
            df=pd.read_csv(z.open(p),compression='gzip' if p.endswith('.gz') else None)
        if 'market' not in df:df=df.rename(columns={'TOP2_CONTEXT_REVALUE_FUSION':'score'}).assign(market='USA')
        out.append(df[['market','signal_date','ticker','score']])
    for m,(path,digest) in EXT.items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest
        df=pd.read_csv(path,usecols=['market','signal_date','ticker','score'])
        out.append(df[df.signal_date>out[0].query('market==@m').signal_date.max()])
    df=pd.concat(out,ignore_index=True)
    df.signal_date=pd.to_datetime(df.signal_date)
    assert not df.duplicated(['market','signal_date','ticker']).any()
    return df
def panel():
    df=scores()
    f=pd.read_csv(S/'p01_caratteristiche.csv.gz',parse_dates=['date','rank_known','rank_date','plan_known','prior'])
    f=f.loc[f.date.between(pd.Timestamp('2020-01-01'),D,inclusive='left')&f.position.le(10)].copy()
    pools=[]
    for m in M:
        a=pd.concat([pd.read_csv(x,parse_dates=['date','score_date','known']) for x in sorted((P/'project/u76/results'/m).glob('CANDIDATI_*.csv.gz'))],ignore_index=True)
        a=a.rename(columns={'date':'rank_date','score_date':'signal_date'})
        a=a.merge(df[df.market==m],on=['signal_date','ticker'],how='left',validate='m:1')
        a['family']=a.ticker.map(c.src.market.metadata(m).family)
        a['recalc']=a.score.where(a.eligible).groupby(a.rank_date).rank(method='max',ascending=False)
        assert np.allclose(a.recalc,a['rank'],equal_nan=True)
        a['venue']=False
        if m=='EU':
            src=Path(os.environ['PERSEO_ARC'])/'studio/risultati/p01_recuperi.csv'
            assert hashlib.sha256(src.read_bytes()).hexdigest()=='0a5692a4f7bebfde91beccf6a61e5cd2d1d5d8db41ac61c5470a9cbd171585e9'
            rec=pd.read_csv(src,parse_dates=['date','last_local_session'])
            rec=rec[rec.restored].rename(columns={'date':'rank_date','rank':'revised'})
            a=a.merge(rec[['rank_date','ticker','revised','last_local_session']],how='left',on=['rank_date','ticker'],validate='1:1')
            a['venue']=a.revised.notna()
            assert (a.loc[a.venue,'last_local_session']<a.loc[a.venue,'rank_date']).all()
            a.loc[a.venue,'rank']=a.loc[a.venue,'revised']
        q=f[f.market==m].copy()
        a=a[a.family.notna()&a.score.notna()&a['rank'].notna()]
        matched=a.rename(columns={'rank':'source_rank','ticker':'src'})
        q=q.merge(matched[['rank_date','family','src','score','source_rank','signal_date','venue','known']],on=['rank_date','family','source_rank'],how='left',validate='m:1')
        print(m,len(q),'missing',q.score.isna().sum(),'misorder',q.groupby(K).score.diff().gt(1e-12).sum(),'aliases',q.src.ne(q.ticker).sum())
        if q.score.isna().any():print(q.loc[q.score.isna(),['rank_date','ticker','source_rank']].head())
        assert q.score.notna().all() and q.groupby(K).score.diff().dropna().le(1e-12).all()
        assert q[['known','signal_date','prior','rank_known','plan_known']].lt(q.date,axis=0).all().all()
        assert (q.signal_date<=q.rank_known).all()
        pools.append(q)
    z=pd.concat(pools,ignore_index=True)
    ref=select_panel().query('in10')
    assert len(z)==2460 and len(ref.merge(z,on=H+['position'],validate='1:1'))==len(z)
    return z.sort_values(K+['position']).reset_index(drop=True)
if __name__=='__main__':panel().to_pickle('tmp/top.pkl')
