"""Genera un registro di ricerca per l'apertura settimanale. Nessun collegamento al broker."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from lista import sequenza

def calcola(prezzi,apertura,inizio='2023-01-01'):
    t=pd.Timestamp(apertura)
    if t!=t.normalize() or t.tz is not None:raise ValueError('Data locale senza ora')
    if not isinstance(prezzi.index,pd.DatetimeIndex) or prezzi.index.tz is not None:raise ValueError('Date locali')
    if not prezzi.index.is_unique or not prezzi.index.is_monotonic_increasing or not prezzi.columns.is_unique:raise ValueError('Date ordinate, date e ticker univoci')
    p=prezzi.loc[prezzi.index<t]
    d=p.index.append(pd.DatetimeIndex([t]))
    ix=np.flatnonzero(~d.to_period('W-SUN').duplicated()&(d>=pd.Timestamp(inizio)))
    if not len(ix) or ix[-1]!=len(p):raise ValueError('Serve la prima apertura di una settimana dal giorno iniziale')
    if ix[0]<64:raise ValueError('Fornire almeno 64 sedute prima della prima lettura')
    s,deb,z,sosp=sequenza(p.to_numpy(dtype=float),ix)
    prev=s[-2,1] if len(ix)>1 else np.zeros(len(p.columns),bool)
    q,a=s[-1];entra=a&~prev;esce=prev&~a
    return pd.DataFrame(dict(ticker=p.columns,apertura=t,chiusura=p.index[-1],sospesa=sosp[-1],
        Q=q,D=a,acquisto_Q=q&~sosp[-1],acquisto_D=a&~sosp[-1],entra_D=entra,esce_D=esce,
        rientra_D=entra&s[:-1,1].any(0),debole=deb[-1],z5=z[-1,0],z21=z[-1,1],z63=z[-1,2]))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('csv');a.add_argument('apertura');a.add_argument('destinazione');a.add_argument('--inizio',default='2023-01-01')
    v=a.parse_args()
    p=pd.read_csv(v.csv,index_col=0,parse_dates=[0])
    x=calcola(p,v.apertura,v.inizio)
    path=Path(v.destinazione);path.mkdir(parents=True,exist_ok=True)
    for k,m in [('registro',np.ones(len(x),bool)),('ammessi',x.acquisto_D),('movimenti',x.entra_D|x.esce_D)]:
        x[m].to_csv(path/(k+'_'+v.apertura+'.csv'),index=False)
    print(v.apertura,'ammessi',x.acquisto_D.sum(),'ingressi',x.entra_D.sum(),'uscite',x.esce_D.sum())
