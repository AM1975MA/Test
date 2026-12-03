"""Omologhi economici di catalogo e verifica della coappartenenza U46 alla data."""
import numpy as np
import pandas as pd

# La tabella esplicita quali cambi di mandato sono concessi; la graduatoria
# e la correlazione storica stabiliscono se la sostituzione è eseguibile.
HOMOLOGUES = {
    'USA': {'PPA':['ITA'],'IBB':['XBI'],'SOXX':['XSD'],'SMH':['XSD'],
            'QQQ':['IWF','VUG']},
    'EU': {'EUNL.DE':['EUNK.DE','IMEU.AS'],'VWCE.DE':['EXSA.DE','EUNK.DE'],
           'IUSQ.DE':['EXSA.DE','EUNK.DE'],'SXR8.DE':['EXSA.DE','EUNK.DE'],
           'SXRV.DE':['EXSA.DE','EUNK.DE'],'IUSN.DE':['XXSC.DE','SXRJ.DE'],
           'QDVE.DE':['EXV3.DE','LTUG.DE'],'XDWT.DE':['EXV3.DE','LTUG.DE']},
    'TR': {'LU1377382103':['IE00BQN1K562'], 'LU2244387887':['LU1598688189']}}


def belongs(ticker, members, day, close):
    # Stessa distanza U46: colonne centrate sulle osservazioni disponibili,
    # valori mancanti a zero dopo il centraggio. La partizione originale è
    # congelata. Per complete linkage la soglia deve valere con ogni membro.
    if ticker not in close or len(members)==0:
        return False
    names=[ticker,*members]
    end=close.index.searchsorted(day)
    prices=close[names].iloc[max(0,end-127):end]
    ret=np.log(prices).diff().tail(126)
    if ret[ticker].count()<100 or not prices[ticker].tail(3).notna().any():
        return False
    centered=(ret-ret.mean()).fillna(0.).to_numpy()
    norms=np.linalg.norm(centered,axis=0)
    if np.any(norms<=1e-8):
        return False
    cosine=(centered[:,0]/norms[0]) @ (centered[:,1:]/norms[1:])
    return bool(np.all(1-cosine<=.20+1e-12))


def candidate_snapshot(market, snapshot, day, close):
    if market!='USA' or 'XSD' in snapshot.index:
        return snapshot
    tags=set()
    for source in ('SOXX','SMH'):
        if source not in snapshot.index:
            continue
        c=snapshot.at[source,'cluster']
        if c<0:
            continue
        members=snapshot.index[snapshot.cluster.eq(c)].tolist()
        if belongs('XSD',members,day,close):
            tags.add(c)
    if len(tags)!=1:
        return snapshot
    # XSD può replicare il segnale settoriale già emesso su un ETF sostituito.
    # Rimane senza punteggio storico proprio nella nuova classifica locale.
    extended=snapshot.copy()
    extended.loc['XSD',['eligible','cluster','family','known']]=[True,tags.pop(),'S&P Semiconductor Select Industry',snapshot.known.max()]
    return extended
