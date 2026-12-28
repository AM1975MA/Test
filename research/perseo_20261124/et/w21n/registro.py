"""Registro privato di gennaio. Valida le chiavi e la cronologia dichiarata,
senza attribuire valore probatorio ai timestamp locali e senza inviare ordini."""
from pathlib import Path
import pandas as pd,numpy as np,hashlib,datetime as dt,sys,os,re
D=Path(__file__).resolve().parent
AREE=['TR','USA','EU']
GR=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
MODELLI=['D','XD101','R010']
COL='area gruppo modello data_attesa taglio saldo_atteso impronta_universo'.split()
EXTRA='apertura_utc disponibili_utc registrati_utc archivio sha256 ricevuta fonte_origini fonte_stop'.split()
def blank():
    cat=pd.read_csv(D.parent/'W17/privato/universo.csv',keep_default_na=False)
    rows=[]
    for area in AREE:
        a=cat[cat.market==area]
        for g in GR:
            allowed=a if g=='FULL' else a[a[g]]
            fp=hashlib.sha256(('\n'.join(allowed.ticker)+'\n').encode()).hexdigest()
            for model in MODELLI:
                rows.append([area,g,model,'2027-01-04','2026-12-01','2027-02-01',fp]+['']*len(EXTRA))
    return pd.DataFrame(rows,columns=COL+EXTRA)
def parse(s):
    t=dt.datetime.fromisoformat(s)
    if t.utcoffset()!=dt.timedelta(0):raise ValueError('Richiesto UTC')
    return t
def validate(t,ref,folder,now):
    if not t[COL].equals(ref[COL]) or len(t)!=279:raise ValueError('Chiavi, ordine, impronte o calendario modificati')
    errors=[]
    for i,x in enumerate(t.to_dict('records'),1):
        try:
            if not all(x[k].strip() for k in EXTRA):raise ValueError('Documentazione assente')
            opening=parse(x['apertura_utc'])
            tz='America/New_York' if x['area']=='USA' else 'Europe/Berlin'
            from zoneinfo import ZoneInfo
            if str(opening.astimezone(ZoneInfo(tz)).date())!=x['data_attesa']:raise ValueError('Data di apertura')
            pub=parse(x['disponibili_utc']);reg=parse(x['registrati_utc'])
            if not pub<=reg<opening or reg>now:raise ValueError('Disponibilità o deposito fuori tempo')
            if x['fonte_origini']!='verificata' or x['fonte_stop'] not in ['isolata','fisso']:raise ValueError('Fonti non isolate o prive di verifica')
            if (x['modello']=='R010')!=(x['fonte_stop']=='fisso'):raise ValueError('Stop non conforme')
            a=(folder/x['archivio']).resolve()
            if not a.is_relative_to(folder.resolve()) or not a.is_file() or a.stat().st_size==0:raise ValueError('Fascicolo mancante')
            if hashlib.sha256(a.read_bytes()).hexdigest()!=x['sha256']:raise ValueError('Impronta errata')
        except (ValueError,OSError) as exc:errors.append((i,str(exc)))
    return errors
def main():
    ref=D/'privato'/'apertura_gennaio.csv'
    if sys.argv[1:]==['--crea']:
        if ref.exists():raise FileExistsError('Registro già presente')
        blank().to_csv(ref,index=False)
        return
    if len(sys.argv)!=2:raise ValueError('Fornire un registro o --crea')
    path=Path(sys.argv[1])
    read=lambda x:pd.read_csv(x,dtype=str,keep_default_na=False)
    err=validate(read(path),read(ref),path.parent,dt.datetime.now(dt.timezone.utc))
    print('Righe non documentate o non valide',len(err),'su 279')
    if err:
        print('Prima anomalia',err[0])
        sys.exit(2)
    print('Cronologia dichiarata coerente. Verificare indipendentemente ricevute, fonti, orari e calcoli prima di ammettere il mese.')
if __name__=='__main__':main()
