"""Use only the original ML design matrices as as-of inputs for a fair comparison with U76."""
import argparse
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from pannelli import HERE, PROJECT, WORK
sys.path.insert(0,str(PROJECT/'u77'))
import studio
from selection import scores, latest
from quotes import START, END

TECH8=['intraday_mean5_rank','atr_14_rank','atr_ratio_rank','autocorr1_21_rank','dominant_energy64_rank',
       'directional_energy_63_rank','volume_ratio5_20_rank','volume_ratio20_63_rank']


def families(schema):
    ml=schema['HYBRID'];compact=schema['RETURN']
    return dict(ML42=ml,COMPACT125=compact,CLUSTER12=[c for c in ml if 'cluster' in c],TECNICHE8=TECH8)


def prepare(market,panels,cache,until,groups,schema):
    with np.load(cache/f'{market}_quotes.npz') as raw:
        names=raw['names'];dates=pd.DatetimeIndex(raw['dates'])
        take=dates<=until;dates=dates[take]
        op,cl=(pd.DataFrame(raw[k][take],index=dates,columns=names) for k in ('O','C'))
    sc=scores(market).loc[:until]
    traded=dates[dates>=START];days=traded[~traded.to_period('M').duplicated()]
    matrices={}
    for block,cols in [('COMPACT',schema['RETURN']),('HYBRID',schema['HYBRID'])]:
        mat=pd.read_pickle(panels/f'{market}_{block}.pkl')[['ticker','signal_date','source_date',*cols]]
        mat=mat[mat.signal_date<=until].copy()
        assert (mat.source_date.isna()|mat.source_date.le(mat.signal_date)).all()
        mat.loc[mat.source_date.isna(),cols]=np.nan
        matrices[block]=mat.set_index(['signal_date','ticker']).sort_index()
    result={k:[] for k in groups};inputs=[];cover=[]
    for i,day in enumerate(days):
        stamp,ss=latest(sc,day)
        eligible=ss.reindex(names).where(cl.loc[:stamp].iloc[-1].gt(0)).dropna()
        best=eligible.nlargest(10,keep='all');native=best.iloc[:10]
        valid=len(best)==10 and best.is_unique
        maturity=days[i+1] if i+1<len(days) else pd.NaT
        cols_by_block={}
        for block,mat in matrices.items():
            idx=pd.MultiIndex.from_product([[stamp],native.index],names=['signal_date','ticker'])
            f=mat.reindex(idx);f.index=native.index
            cols_by_block[block]=f
        y=op.loc[maturity,native.index]/op.loc[day,native.index]-1 if pd.notna(maturity) else np.full(len(native),np.nan)
        inp=pd.concat([cols_by_block['HYBRID'].rename(columns={'source_date':'source42'}),
                       cols_by_block['COMPACT'].rename(columns={'source_date':'source125'})],axis=1)
        inputs.append(inp.assign(day=day,signal=stamp,native=native,y=y,maturity=maturity).rename_axis('ticker').reset_index())
        for mode,cols in groups.items():
            f=inp[cols].replace([np.inf,-np.inf],np.nan).copy()
            mask=f.notna().sum(axis=1)>=int(np.ceil(.75*len(cols)))
            cov=dict(market=market,mode=mode,day=day,cutoff=stamp,native_candidates=len(f),usable=int(mask.sum()),
                     finite_share=f.notna().to_numpy().mean() if len(f) else np.nan)
            cover.append(cov)
            f.loc[~mask,:]=np.nan
            if mask.any():
                f.loc[mask,cols]=f.loc[mask,cols].fillna(f.loc[mask,cols].median()).fillna(0.)
            f['native']=native;f['y']=y
            result[mode].append((day,stamp,maturity,valid,f))
    return result,pd.concat(inputs,ignore_index=True),pd.DataFrame(cover)


def run(market,panels,cache,out,until):
    s=json.loads((WORK/'schema.json').read_text());groups=families(s)
    assert len(groups['ML42'])==42 and len(groups['COMPACT125'])==125 and len(groups['CLUSTER12'])==12
    studio.FAMILIES=groups
    events,features,cover=prepare(market,panels,cache,until,groups,s)
    output=out/market;output.mkdir(parents=True,exist_ok=True)
    stats=[];scoreset=[];coeff=[]
    for mode in groups:
        d,_,pred,co=studio.run_family(events[mode],market,mode)
        stats+=d;scoreset+=pred;coeff+=co
    for frame,name in [(pd.DataFrame(stats),'MESI.csv'),(features,'FEATURE_ESITI.csv.gz'),
                       (pd.DataFrame(scoreset),'PUNTEGGI.csv.gz'),
                       (pd.DataFrame(coeff,columns=['day','market','mode','feature','weight']),'COEFFICIENTI.csv.gz'),
                       (cover,'COPERTURA.csv')]:
        frame.to_csv(output/name,index=False,float_format='%.17g',compression={'method':'gzip','mtime':0} if name.endswith('.gz') else None)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('market',choices=['USA','EU','TR']);p.add_argument('--until',type=pd.Timestamp,default=END)
    p.add_argument('--panels',type=Path,default=WORK/'panels');p.add_argument('--cache',type=Path,default=Path('work76'));p.add_argument('--out',type=Path,default=WORK/'full')
    a=p.parse_args();run(a.market,a.panels,a.cache,a.out,a.until)
