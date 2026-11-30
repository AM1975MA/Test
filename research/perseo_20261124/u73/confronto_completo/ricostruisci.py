"""Riaddestramento U73 sugli universi e sul calendario di acquisto U44."""
import argparse
import importlib.util
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np
import pandas as pd
from scipy.stats import rankdata,spearmanr

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[1]
sys.path.insert(0,str(PROJECT/'u71'))
import studio71
from panieri import Roster,Market,standard_market,clusters,prices
from ranking_tr import signals
sys.path[:0]=[str(PROJECT/name) for name in ('u73','u72','u65')]
import studio72,primi_due,finale100
from addestra_tr import monthly_moments,coefficients
from fonti import Conferme
spec=importlib.util.spec_from_file_location('studio_gruppi73',PROJECT/'u73/studio.py')
gruppi=importlib.util.module_from_spec(spec);spec.loader.exec_module(gruppi)
NATIVO=PROJECT/'u73/results'
TARGETS=('ESTERO2','ESTERO')


def write(frame,path):
    frame.to_csv(path,index=False,float_format='%.13g',compression={'method':'gzip','mtime':0} if path.suffix=='.gz' else None)


def original_tr(inputs,out):
    d,ns,op,close=prices('TR',inputs,Path('cache_tr'))
    registry=pd.read_csv('review_src/u19_raw/data/TR1846_CLASSIFICATION.csv').set_index('isin')
    cat=pd.read_csv(PROJECT/'u64/results/CATALOGO_TR.csv').set_index('isin').reindex(ns)
    assert len(ns)==1846 and registry.loc[ns].tradable.all()
    # Both original ISINs are present in U19, absent from the later U64 catalogue.
    for isin,family,inception in [('LU1377382103','bnp paribas quality europe','2016-06-07'),
                                  ('LU2244387887','bnp paribas growth europe','2021-03-31')]:
        assert pd.isna(cat.loc[isin,'family'])
        cat.loc[isin,['family','inception_date','xetra_vetted']]=[family+' | APERTO',inception,True]
    assert cat.family.notna().all()
    cat['inception']=pd.to_datetime(cat.inception_date).fillna(pd.Timestamp.max)
    cat['ticker']=ns;cat['idx']=np.arange(len(ns))
    order=cat.sort_values(['xetra_vetted','inception','ticker'],ascending=[False,True,True]).idx.values
    families,codes=np.unique(cat.family.astype(str),return_inverse=True)
    calendar=pd.read_csv(PROJECT/'u60/results/COPERTURA.csv').query("market=='TR'").sort_values('date')
    forced=dict(zip(pd.to_datetime(calendar.date).dt.to_period('M'),pd.to_datetime(calendar.date),strict=True))
    forced[pd.Period('2026-11','M')]=pd.Timestamp(calendar.end.iloc[-1])
    starts=d[np.r_[True,d.to_period('M')[1:]!=d.to_period('M')[:-1]]]
    marks=[d.get_loc(forced.get(s.to_period('M'),s)) for s in starts]
    months=[];xlist=[];outcomes=[];audit=[]
    for i,j in zip(marks,marks[1:]):
        if i<130 or j+1>=len(d):
            continue
        x,ok=signals(close,i-1);eligible=order[ok[order]]
        if len(eligible)<10:
            continue
        _,first=np.unique(codes[eligible],return_index=True);rep_ids=eligible[first]
        f=codes[rep_ids];rep=np.full(len(families),-1,int);rep[f]=rep_ids
        xdata=np.full((len(families),5),np.nan,dtype=np.float32)
        xdata[f]=(rankdata(x[rep_ids,:5],axis=0)-.5)/len(rep_ids)-.5
        y=np.full(len(families),np.nan);y[f]=np.log(op[j,rep_ids]/op[i,rep_ids])
        months.append(Roster(i,j,rep,clusters(close,i-1,rep),np.full(len(rep),np.nan),d[i-1]))
        xlist.append(xdata);outcomes.append(y)
    design=np.stack(xlist).astype(float);labels=np.stack(outcomes)
    g,r=monthly_moments(design,labels,np.isfinite(design[:,:,0]).astype(int),'FAMIGLIE')
    ends=d[[v.end for v in months]];freeze=next(v.score_date for v in months if d[v.entry].strftime('%Y-%m')=='2026-07')
    for t,h in enumerate(months):
        cut=min(freeze,h.score_date);past=np.flatnonzero(ends<cut)
        if len(past)>=24:
            h.native=design[t]@coefficients(g,r,past)
        audit.append(dict(date=d[h.entry],end=d[h.end],signal=h.score_date,cutoff=cut,train=len(past),
                          last_exit=ends[past[-1]] if len(past) else pd.NaT,eligible=(h.reps>=0).sum(),
                          native=np.isfinite(h.native).sum()))
    assert len(set(m for m in ns))==1846
    write(pd.DataFrame(audit),out/'CALENDARIO_TR.csv')
    write(cat[['ticker','family','inception_date','xetra_vetted']],out/'UNIVERSO_TR.csv.gz')
    return Market('TR',d,ns,families,close,op,months)


def audit71(m,month,ids,rules,outcomes,meta):
    # The U72 replay consumes only the frozen reference pair and its realised audit.
    # A thin shifted endpoint is recorded without estimating an IC on fewer than 8 families.
    ordered,score=rules['RIF_U69']
    pair,_=studio71.scegli_coppia(ordered,score,month.groups[ids])
    chosen=ids[np.asarray(pair,dtype=int)];tickers=m.names[month.reps[chosen]]
    rows=[]
    for lag,y in enumerate(outcomes):
        valid=np.isfinite(y[ids])
        if lag==0:assert valid.sum()>=8
        rows.append(dict(**meta,model='RIF_U69',lag=lag,active=len(pair)==2,
                         a=tickers[0] if len(pair) else '',b=tickers[1] if len(pair) else '',
                         observed_population=valid.sum(),hit=(y[chosen]>=.75).sum(),
                         ic=spearmanr(score[valid],y[ids][valid]).statistic if valid.sum()>=8 else np.nan))
    return rows,[]


def rebuild(inputs,cache,out):
    cache.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    s71,s72,s73=[cache/v for v in ('u71','u72','u73')]
    for f in (s71,s72,s73):f.mkdir(exist_ok=True)
    tr=original_tr(inputs,out)
    if not (s71/'MESI_TR.csv.gz').exists():
        print('TR: ricostruzione delle sette graduatorie U71',flush=True)
        with patch.object(studio71,'measure',audit71):
            rec,_,_=studio71.run_market(tr,s71)
        write(pd.DataFrame(rec),s71/'MESI_TR.csv.gz')
    if not (s72/'MESI_TR.csv.gz').exists():
        print('TR: riaddestramento graduatorie U72',flush=True)
        studio72.INPUT=s71
        rec,_,audit,_,_=studio72.run_market(tr,s72)
        write(pd.DataFrame(audit),s72/'FIT_TR.csv.gz');write(pd.DataFrame(rec),s72/'MESI_TR.csv.gz')
    if not (s72/'FINALE_TR.csv.gz').exists():
        primi_due.run(tr,s72);finale100.run(tr,s72)
    markets={m:standard_market(m,inputs) for m in ('USA','EU')};markets['TR']=tr
    source=Conferme(markets,inputs,PROJECT);rows=[]
    for label,m in markets.items():
        print(label,'U73 universi U44',flush=True)
        gruppi.U72=s72 if label=='TR' else PROJECT/'u72/results'
        gruppi.run(m,source,s73)
        data=pd.read_csv(s73/f'MESI_{label}.csv.gz')
        sel=data[(data.lag==0)&data.model.isin(TARGETS)].copy()
        cal=pd.read_csv(PROJECT/'u60/results/COPERTURA.csv').query('market==@label').sort_values('date')
        for _,frame in sel.groupby('model'):
            np.testing.assert_array_equal(frame.date.values,cal.date.values)
            np.testing.assert_array_equal(frame.end.values,cal.end.values)
            assert frame.a.isin(m.names).all() and frame.b.isin(m.names).all()
            assert (frame.cluster_a!=frame.cluster_b).all() and len(frame)==82
        rows.append(sel)
    write(pd.concat(rows),out/'SCELTE_COMUNI.csv.gz')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path);cli.add_argument('--cache',required=True,type=Path)
    cli.add_argument('--out',default=HERE,type=Path);a=cli.parse_args()
    rebuild(a.inputs,a.cache,a.out)
