"""Verifica degli archivi W21-N e del controllo formale sulle sole copie sintetiche."""
from pathlib import Path
import tempfile, hashlib, sys, importlib.util
import pandas as pd
sys.dont_write_bytecode=True
assert __debug__
P=Path(sys.argv[1])
W=P/'W21N'
out=Path(sys.argv[2])
items=(W/'esiti.sha256').read_text().splitlines()
assert len(items)==12
for row in items:
    digest,name=row.split('  ')
    assert hashlib.sha256((P/name).read_bytes()).hexdigest()==digest
hist=pd.read_csv(W/'privato/repliche.csv')
assert not hist.duplicated(['area','gruppo','modello','scenario']).any()
assert len(hist)==837 and hist.ordini.sum()==187750 and hist.errore_saldo.abs().max()<1e-6
months=pd.read_csv(W/'privato/finestre.csv')
assert not months.duplicated(['area','gruppo','inizio']).any() and len(months)==3162
assert (months.groupby(['area','gruppo']).size()==34).all()
assert months.distacco.min()>=18 and months.embargo.min()>=5
assert max(months.saldo)=='2026-11-02' and all(months.taglio<months.inizio)
assert all(months.target_maturato < months.ridge)
spec=importlib.util.spec_from_file_location('registro_archiviato',W/'registro.py')
ref=importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)
official=pd.read_csv(W/'privato/apertura_gennaio.csv',keep_default_na=False,dtype=str)
assert all(official[ref.EXTRA].eq('').all()) and official.equals(ref.blank())
assert not official.duplicated(['area','gruppo','modello']).any()
assert len(official)==279
results=[]
with tempfile.TemporaryDirectory(dir=out) as name:
    path=Path(name)
    now=ref.parse('2027-01-04T07:40:00Z')
    check=lambda t:len(ref.validate(t,official,path,now))
    assert check(official)==279
    t=official.copy()
    t['apertura_utc']=t.area.map({'USA':'2027-01-04T14:30:00Z','EU':'2027-01-04T08:00:00Z','TR':'2027-01-04T08:00:00Z'})
    t['disponibili_utc']='2027-01-04T06:00:00Z'
    t['registrati_utc']='2027-01-04T07:00:00Z'
    t['archivio']='sintetico'
    body=b'prova sintetica'
    (path/'sintetico').write_bytes(body)
    t['sha256']=hashlib.sha256(body).hexdigest()
    t['ricevuta']='solo_dichiarata'
    t['fonte_origini']='verificata'
    t['fonte_stop']=t.modello.map({'R010':'fisso','D':'isolata','XD101':'isolata'})
    assert check(t)==0
    for field,v,expected in [('sha256','0'*64,1),('apertura_utc','2027-01-05T07:35:00Z',1),
                             ('disponibili_utc','2027-01-04T07:01:00Z',1),('registrati_utc','2027-01-04T07:45:00Z',1),
                             ('ricevuta',' ',1),('fonte_stop','fisso',1),('archivio','assente',1),
                             ('apertura_utc','2027-01-04T22:30:00Z',0)]:
        q=t.copy()
        q.loc[0,field]=v
        assert check(q)==expected
        results.append((field,v,expected))
    try:check(t.iloc[:-1].copy())
    except ValueError:pass
    else:raise AssertionError
print(len(items),'impronte,',len(hist),'percorsi,',hist.ordini.sum(),'movimenti,',len(months),'finestre storiche,',len(official),'righe vuote')
print('Anomalie intercettate sui singoli campi',sum(j[2] for j in results),'su',len(results))
print('L’ora esatta della seduta e l’autenticità della ricevuta richiedono riscontri esterni.')
