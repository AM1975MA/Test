"""Ricostruzione facoltativa degli input dalla directory et20 con l’archivio Q originale."""
import sys, numpy as np,pandas as pd
sys.path.insert(0,'../q/prova')
from rettifiche import carica
for m in ['USA','EU','TR']:
 a=carica(m);e=np.load('../et19/dati/'+m+'.npz')
 k=pd.DatetimeIndex(a['dates']).get_indexer(e['dates']); j=pd.Index(a['names']).get_indexer(e['names'])
 assert min(k.min(),j.min())>=0
 for n in ['close','open','volume']:np.testing.assert_equal(e[n],a[n][k][:,j])
 ids=a['dates']<=np.datetime64('2026-11-02')
 np.savez_compressed('dati/'+m+'.npz',**{k:v if k=='names' else v[ids] for k,v in a.items()})
 print(m,len(j),ids.sum(),len(a['names']))
