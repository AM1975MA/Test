"""F04. Incrocia M4, M6, W09 e W13 senza modificare alcun archivio storico.

Uso: python3 versioni.py ZIP_M4 ZIP_F7 ZIP_W09 ZIP_W13 RADICE_RISTIMA_W09 RADICE_W13 USCITA_NUOVA
Si eseguono soltanto confronti. I pickle provengono dalla ristima locale e dai
dati appena costruiti. Non passare cartelle o archivi di provenienza incerta.
"""
from pathlib import Path
import sys, csv, gzip, hashlib, io
from zipfile import ZipFile
import pandas as pd
import numpy as np
if not __debug__:raise RuntimeError('Usare Python senza ottimizzazione')
m4, f7, w09, w13, base, audit, new = map(Path,sys.argv[1:])
def dig(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for p,h in [
    (m4,'d1436d79d12d04fe369da564985a324e50c6209b9103372d0f3183678f21d2b2'),
    (f7,'e84910008a1e84d313059b89d49bf96b474d32edf9ed868fc19cf6f5e12ec3be'),
    (w09,'aaeab3daf9d97c0b265c1786194941c37b073159c4912875456d85bbc79e96f3'),
    (w13,'f7a4abc5e3af1cd2fd8f9b2ba7de5745df5d49a1c3d014679cf06acec7795fe6')]:
    assert sha(p)==h,p
new.mkdir(parents=True,exist_ok=False)
(new/'W09').mkdir()
(new/'tabelle').mkdir()
def save(name,rows):
    with (new/'tabelle'/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
def normalized(frame):
    # I nomi delle colonne sono univoci. Si mantiene l'ordine originale delle righe.
    assert frame.columns.is_unique
    return frame.sort_index(axis=1).to_csv(index=False,lineterminator='\n').encode()
def exact(a,b):
    # Il confronto include tipo, indice, colonne, posizioni dei NaN e valori numerici.
    pd.testing.assert_frame_equal(a,b,check_exact=True,check_dtype=True)
    for k in a.select_dtypes(include='float').columns:
        x,y=a[k].values,b[k].values
        assert np.array_equal(np.isnan(x),np.isnan(y))
        assert np.array_equal(x[~np.isnan(x)].view('u8'),y[~np.isnan(y)].view('u8'))
out=[];inputs=[];counts=[];digests={}
with ZipFile(m4) as m, ZipFile(f7) as f, ZipFile(w09) as w, ZipFile(w13) as t:
    assert 'set(RF+DF)' in f.read('m6/m6.py').decode()
    assert "c[['month','arm','last_maturity','origins']].to_csv" in w.read('W09/parents.py').decode()
    assert t.read('W13/fonti.sha256')==(audit/'W13/fonti.sha256').read_bytes()
    for span,key in [('full','forecasts'),('prefix','prefix')]:
        # M4. Valori da archivio precedente a W09, limitati ai soli campi consumati.
        ridge='W09/ridge_'+span+'.csv.gz'
        ref=pd.read_csv(m.open('results/coefficients_'+span+'.csv'))[['month','arm','last_maturity','origins']]
        raw=ref.to_csv(index=False,lineterminator='\n').encode()
        z0=w.read(ridge);z1=(base/ridge).read_bytes()
        assert z0[:4]+z0[8:]==z1[:4]+z1[8:]
        assert raw==gzip.decompress(z0)==gzip.decompress(z1)
        assert not ref.duplicated(['month','arm']).any()
        assert (pd.to_datetime(ref.last_maturity)<pd.to_datetime(ref.month)).all()
        dest=new/ridge
        with dest.open('wb') as fp:
            with gzip.GzipFile(filename='',fileobj=fp,mode='wb',mtime=0) as writer:writer.write(raw)
        assert gzip.decompress(dest.read_bytes())==raw
        digests[ridge]=(dig(raw),sha(dest),'M4, CSV decompresso')
        out.append(dict(fonte='M4',periodo=span,righe=len(ref),colonne=len(ref.columns),celle=ref.size,
                        celle_diverse=0,colonne_indice_diverso=0,sha256_contenuto=dig(raw)))
        # M6. La lettura round_trip evita di arrotondare i decimali del CSV storicizzato.
        pairs='rebuild/'+span+'/pairs.pkl'
        a=pd.read_csv(f.open('m6/results/pair_'+key+'.csv.gz'),compression='gzip',
                      parse_dates=['date','known','end'],float_precision='round_trip')
        b=pd.read_pickle(base/pairs)
        assert not a.duplicated(['market','date','a','b']).any()
        assert (a.known<a.date).all()
        assert len(a.columns)==len(b.columns)==30 and set(a.columns)==set(b.columns)
        exact(a,b[a.columns])
        ca=normalized(a);cb=normalized(b)
        assert ca==cb
        dest=new/pairs
        dest.parent.mkdir(parents=True)
        a.to_pickle(dest,protocol=5)
        exact(pd.read_pickle(dest),a)
        digests[pairs]=(dig(ca),sha(dest),'M6, CSV per nome di colonna')
        out.append(dict(fonte='M6',periodo=span,righe=len(a),colonne=len(a.columns),celle=a.size,
                        celle_diverse=0,colonne_indice_diverso=int((a.columns!=b.columns).sum()),sha256_contenuto=dig(ca)))
        for area,sub in a.groupby('market'):
            counts.append(dict(periodo=span,area=area,righe=len(sub),note_in_anticipo=int((sub.known<sub.date).sum()),
                               data_min=str(sub.date.min().date()),data_max=str(sub.date.max().date()),
                               stime_rendimento=sub.pr.count(),stime_calo=sub.pd.count(),celle_diverse=0))
    manifest=t.read('W13/fonti.sha256').decode().splitlines()
    assert len(manifest)==31
    for line in manifest:
        prev,n=line.split(None,1)
        h=sha(audit/n)
        if n in digests:
            sem,alt,source=digests[n]
            if n.endswith('csv.gz'):
                assert gzip.decompress((audit/n).read_bytes())==gzip.decompress((new/n).read_bytes())
            else:
                x,y=pd.read_pickle(audit/n),pd.read_pickle(new/n)
                exact(x[y.columns],y)
            state='contenuto verificato su fonte anteriore'
        else:
            assert h==prev,n
            sem,alt,source='','', 'manifesto W13'
            state='identico'
        inputs.append(dict(file=n,originale=prev,disponibile=h,byte_identici=int(h==prev),riscontro=source,
                           contenuto=sem,nuovo_contenitore=alt,esito=state))
    assert len([r for r in inputs if not r['byte_identici']])==2
save('contenuti.csv',out)
save('aree.csv',counts)
save('ingressi.csv',inputs)
# Manifesto aggiuntivo per copie di lavoro con i due contenitori ricostruiti.
(new/'tabelle'/'sostitutivi.sha256').write_text(''.join(f"{r['nuovo_contenitore'] or r['originale']}  {r['file']}\n" for r in inputs))
print('Verificati',len(inputs),'input, di cui',sum(r['byte_identici'] for r in inputs),'con contenitore identico e due da fonti precedenti')
