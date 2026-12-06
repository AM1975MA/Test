"""Confronti simultanei estesi e scomposizione esatta dell'errore di previsione."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from dati import MARKETS,save
from modelli import METHODS
from componenti import ADDED
from analisi_sfida import performance,economic,block_intervals


def predictions(out):
    data=pd.concat([pd.read_csv(out/f,parse_dates=['date']) for f in ('previsioni_full.csv.gz','componenti_full.csv.gz')],ignore_index=True)
    performance(out,data,(*METHODS,*ADDED),'_tutte')
    plan=pd.read_csv(out/'previsione_per_piano_tutte.csv.gz',parse_dates=['date'])
    groups={}
    wide=plan.pivot(index=['market','date'],columns='method',values='brier')
    for m in MARKETS:
        for rule in (*METHODS[1:],*ADDED):
            for ref in ('RANGO','META'):
                groups[m,rule,ref]=(wide.loc[m,rule]-wide.loc[m,ref]).rename('delta').reset_index()
    save(block_intervals(groups,['market','method','benchmark']),out/'intervalli_brier_30.csv')
    data=data[data.formed].copy()
    data=data[data.groupby(['market','method','date']).spread.transform('count')==3]
    data['y']=data.spread.gt(0).astype(float)
    plan=data.groupby(['market','method','date'])
    yp=plan.y.transform('mean');pp=plan.p.transform('mean')
    data['common']=(pp-yp)**2;data['ranking']=((data.p-pp)-(data.y-yp))**2
    data['same_sign']=yp.isin([0,1]);data['brier']=(data.p-data.y)**2
    by=data.groupby(['market','method']).agg(n=('date','nunique'),common=('common','mean'),ranking=('ranking','mean'),
            brier=('brier','mean'),all_equal=('same_sign','mean')).reset_index()
    np.testing.assert_allclose(by.common+by.ranking,by.brier,atol=1e-14)
    save(by,out/'scomposizione.csv')
    count=data[data.method=='ROSA'].groupby(['market','date']).y.sum().reset_index()
    save(count.groupby(['market','y']).size().rename('plans').reset_index(),out/'esiti_condivisi.csv')
    perf=pd.read_csv(out/'metriche_previsione_tutte.csv')
    avg=perf.groupby(['method','period'])[['brier','logloss','hit_rate','mean_spread']].mean().reset_index()
    save(avg,out/'media_mercati.csv')


def portfolio(out):
    economic(out,'componenti',ADDED)
    base=pd.read_csv(out/'mensili_sfida.csv.gz',parse_dates=['date'])
    ext=pd.read_csv(out/'mensili_componenti.csv.gz',parse_dates=['date'])
    both=pd.concat([base,ext[ext.method.isin(ADDED)]],ignore_index=True).query('bps==15 and lag==0')
    wide=both.pivot(index=['market','date'],columns='method',values='log_net')
    groups={(m,rule):(wide.loc[m,rule]-wide.loc[m,'U109']).rename('delta').reset_index() for m in MARKETS for rule in (*METHODS,*ADDED)}
    save(block_intervals(groups,['market','method']),out/'intervalli_conto_18.csv')
    base=pd.read_csv(out/'sintesi_conti_sfida.csv')
    ext=pd.read_csv(out/'sintesi_conti_componenti.csv')
    save(pd.concat([base,ext[ext.method.isin(ADDED)]],ignore_index=True),out/'conti_completi.csv')


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('out',type=Path);a.add_argument('part',choices=['previsione','conto','tutto'])
    p=a.parse_args()
    if p.part in ('previsione','tutto'):predictions(p.out)
    if p.part in ('conto','tutto'):portfolio(p.out)
