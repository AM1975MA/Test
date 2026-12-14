"""Archivio privato di tutte le previsioni, anche senza esito. Compressione senza perdita."""
from comune import *
import zipfile,io
DOC="""ET24 · Previsioni individuali di ricerca dal 2022
Dati derivati di uso privato. Pannelli D2 originali in Perseo_ET20_Ricerca.zip.
Le matrici sono separate per mercato e orizzonte. L'indice di riga è comune all'interno del mercato.
i e j individuano rispettivamente l'apertura locale in dates e il ticker in names, indici da zero.
prev e state sono gli ottanti a tre barre di distanza. clean segnala 105 barre senza buchi.
r1, r5, r10, r21, rM sono gli esiti lordi in frazione. NaN se assenti. M è il mese di calendario.
Le previsioni hanno dimensioni origine × modello (H B O T P C) × bersaglio (probabilità di rialzo, rendimento, modulo).
endtr è l'indice dell'ultima apertura di esito inclusa nel fit individuale, −1 se assente.
train è la numerosità individuale. train_pool conta le righe per il fit di mercato da 2022Q1.
Leggere dopo estrazione con python e numpy. Esempio per USA a 21 sedute

import numpy as np
x=np.load('USA.npz')
p=np.load('USA_21.npz')
print(x['names'][x['j'][:3]],x['dates'][x['i'][:3]],p['singolo'][:3,5,0])

Le previsioni sono salvate in float32 come usate per i risultati. Il codice e il protocollo sono nel ramo research/perseo-et-20261214 di AM1975MA/Test, research/perseo_20261124/et/et24.
"""
def pack():
    for hs in [[10,21],[1,5]]:
        path=OUT.parent/('Perseo_ET24_Previsione_%s_%s.zip'%tuple(hs))
        with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
            def add(name,data):
                info=zipfile.ZipInfo(name,(2026,12,14,0,0,0))
                z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=3)
            add('LEGGIMI.txt',DOC)
            for m in MK:
                d,names,cl,op=dati(m)
                ix=np.load(OUT/f'{m}_indici.npy')
                with np.load(OUT/f'{m}_pannello.npz') as a:
                    buf=io.BytesIO()
                    np.savez(buf,dates=d.values,names=names.to_numpy().astype(str),**{k:a[k][ix] for k in ['i','j','prev','state','clean','past','rM']+['r'+str(h) for h in hs]})
                    add(m+'.npz',buf.getvalue())
                for h in hs:
                    fname=f'{m}_{h}.npz'
                    add(fname,(OUT/fname).read_bytes())
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None
            for m in MK:
                for h in hs:
                    fname=f'{m}_{h}.npz'
                    assert z.read(fname)==(OUT/fname).read_bytes()
        print(path,path.stat().st_size)
if __name__=='__main__':pack()
