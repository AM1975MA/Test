"""Controlli puramente sintetici del filtro sul registro. Nessun dato di mercato."""
from registro import *
import tempfile
with tempfile.TemporaryDirectory() as name:
    path=Path(name)
    ref=pd.read_csv(D/'privato/apertura_gennaio.csv',dtype=str,keep_default_na=False)
    now=parse('2027-01-04T07:40:00Z')
    assert len(validate(ref,ref,path,now))==279
    t=ref.copy()
    t['apertura_utc']=np.where(t.area=='USA','2027-01-04T14:30:00Z','2027-01-04T08:00:00Z')
    t['disponibili_utc']='2027-01-04T07:00:00Z'
    t['registrati_utc']='2027-01-04T07:05:00Z'
    t['archivio']='esempio'
    (path/'esempio').write_bytes(b'test')
    t['sha256']=hashlib.sha256(b'test').hexdigest()
    t['ricevuta']='esempio'
    t['fonte_origini']='verificata'
    t['fonte_stop']=np.where(t.modello=='R010','fisso','isolata')
    assert not validate(t,ref,path,now)
    for i,(k,v) in enumerate([('registrati_utc','2027-01-04T08:00:00Z'),('disponibili_utc','2027-01-04T07:10:00Z'),('sha256','errata'),('ricevuta',''),('fonte_stop','condivisa'),('fonte_origini','incerta'),('registrati_utc','2027-01-04T07:50:00Z'),('archivio','../esterno')]):
        a=t.copy()
        a.loc[0,k]=v
        assert len(validate(a,ref,path,now))==1,k
    try:validate(t.iloc[1:],ref,path,now)
    except ValueError:pass
    else:raise AssertionError
print('Registro vuoto rifiutato, prova sintetica coerente, otto anomalie e riga assente intercettate.')
