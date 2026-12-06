"""Verifica dei fattori e confronto appaiato delle rose su uno stesso universo."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from analisi_sfida import economic,performance,block_intervals
from dati import MARKETS,save
from modelli import METHODS
from componenti import ADDED
from verifica_code import cover


def shortlist(out):
    data=pd.read_csv(out/'previsioni_decili_full.csv.gz',parse_dates=['date'])
    prior=pd.concat([pd.read_csv(out/f'pannello_{m}_full.csv.gz',parse_dates=['date'],usecols=['date','market','ticker','incumbent']) for m in MARKETS])
    data=data.merge(prior,on=['date','market','ticker'],validate='one_to_one')
    rows=[]
    for (m,date),g in data.groupby(['market','date']):
        g=g.sort_values('ticker').set_index('ticker')
        old=g[g['rank']>0].index
        if len(old)!=3 or g.loc[old,'upper'].isna().any():continue
        obs=g.upper.dropna()
        for name,pool in [('ampio',g),('sfidanti',g[~g.incumbent])]:
            chosen=pool.dir_upper.sort_values(ascending=False,kind='stable').index[:3]
            if g.loc[chosen,'upper'].isna().any():continue
            base=cover(obs,old);new=cover(obs,chosen)
            rows.append(dict(market=m,date=date,universe=name,baseline=base,new=new,delta=new-base))
    r=pd.DataFrame(rows)
    save(r,out/'rose_appaiate_per_piano.csv')
    s=r.groupby(['market','universe']).agg(n=('date','size'),base=('baseline','sum'),new=('new','sum')).reset_index()
    ci=block_intervals({k:g[['date','delta']] for k,g in r.groupby(['market','universe'])},['market','universe'])
    save(s.merge(ci,on=['market','universe','n']),out/'rose_appaiate.csv')


def evaluate(out):
    read=lambda f:pd.read_csv(out/f,parse_dates=['date'])
    inputs=pd.concat([read('previsioni_full.csv.gz'),read('componenti_full.csv.gz'),read('previsioni_fattori_full.csv.gz').query("method=='FATTORI'")])
    methods=(*METHODS,*ADDED,'FATTORI')
    performance(out,inputs,methods,'_finale')
    pair=read('previsione_per_piano_finale.csv.gz').pivot(index=['market','date'],columns='method',values='brier')
    groups={(m,rule,ref):(pair.loc[m,rule]-pair.loc[m,ref]).rename('delta').reset_index() for m in MARKETS for rule in methods[1:] for ref in ('RANGO','META')}
    save(block_intervals(groups,['market','method','benchmark']),out/'intervalli_brier_36.csv')
    d=read('previsioni_decili_full.csv.gz')
    f=read('previsioni_decili_fattori_full.csv.gz')
    key=['date','market','ticker']
    d=d.merge(f[key+['conditional','dir_upper']],on=key,suffixes=('','_f'),how='left',validate='one_to_one')
    assert len(d)==len(f) and d.conditional_f.notna().all()
    data=[]
    for (m,date),g in d.dropna(subset=['upper','lower']).groupby(['market','date']):
        upper,lower=g.upper,g.lower
        row=dict(market=m,date=date,META=.25)
        for tag,p in [('DIREZIONE',g.conditional),('FATTORI',g.conditional_f)]:
            row[tag]=(upper*(1-p)**2+lower*p**2).sum()/(upper+lower).sum()
        row['brier_top_fattori']=(upper*(1-g.dir_upper_f)**2+(1-upper)*g.dir_upper_f**2).mean()
        data.append(row)
    q=pd.DataFrame(data);save(q,out/'segno_fattori_per_piano.csv')
    save(q.groupby('market')[['META','DIREZIONE','FATTORI','brier_top_fattori']].mean().reset_index(),out/'segno_fattori.csv')
    groups={}
    for m in MARKETS:
        for ref in ('PANNELLO','RANGO'):
            groups[m,'sfida',ref]=(pair.loc[m,'FATTORI']-pair.loc[m,ref]).rename('delta').reset_index()
        for ref in ('DIREZIONE','META'):
            b=q[q.market==m].copy();b['delta']=b.FATTORI-b[ref]
            groups[m,'segno',ref]=b[['date','delta']]
    save(block_intervals(groups,['market','target','benchmark']),out/'intervalli_fattori_12.csv')


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('part',choices=['rose','previsione','conto']);a.add_argument('out',type=Path);p=a.parse_args()
    if p.part=='rose':shortlist(p.out)
    elif p.part=='previsione':evaluate(p.out)
    else:economic(p.out,'fattori',['FATTORI'])
