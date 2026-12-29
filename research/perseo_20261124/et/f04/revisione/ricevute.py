"""Controllo supplementare W21-N, da svolgere dopo il controllo formale.

Il chiamante fornisce tre lettori indipendenti. calendario(area, data) restituisce
l'apertura prescritta. prova(id_ricevuta, chiave) interroga la fonte autenticata
del deposito e restituisce la voce per la specifica decisione. fascicolo(nome)
restituisce i byte locali già ammessi dal controllo di percorso. Nessun lettore
di produzione è simulato qui. Non abilita un mese, non trasmette ordini.
"""
from datetime import datetime
import hashlib
import re

def utc(s):
    if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|\+00:00)',s):
        raise ValueError('Richiesto UTC esplicito, con secondi e al massimo sei decimali')
    return datetime.fromisoformat(s)

def verifica(righe, calendario, prova, fascicolo, adesso_utc, massimo_utc=None):
    """Sono attese le righe già confrontate col modello ufficiale e ordinate.

    Il limite massimo facoltativo si applica al deposito, senza modificare
    l'ora di apertura prescritta. Le eccezioni dei lettori bloccano la verifica.
    """
    now=utc(adesso_utc)
    limite=utc(massimo_utc) if massimo_utc is not None else None
    viste=set()
    ricevute={}
    for r in righe:
        key=tuple(r[k] for k in ('area','gruppo','modello','data_attesa'))
        if key in viste:raise ValueError('Decisione ripetuta')
        viste.add(key)
        opening=utc(calendario(key[0],key[3]))
        if utc(r['apertura_utc'])!=opening:raise ValueError('Apertura diversa dal calendario')
        pub,reg=utc(r['disponibili_utc']),utc(r['registrati_utc'])
        if not pub<=reg<opening or reg>now or (limite is not None and reg>limite):
            raise ValueError('Disponibilità o deposito fuori tempo')
        rid=r['ricevuta']
        if not rid.strip():raise ValueError('Ricevuta mancante')
        ev=prova(rid,key)
        if not ev or any(ev.get(k)!=r[k] for k in
            ('ricevuta','area','gruppo','modello','data_attesa','impronta_universo',
             'taglio','saldo_atteso','fonte_origini','fonte_stop')):
            raise ValueError('La prova indipendente non copre la decisione')
        if utc(ev['deposito_utc'])!=reg or utc(ev['disponibili_utc'])!=pub:
            raise ValueError('Orari diversi dalla prova indipendente')
        blob=fascicolo(r['archivio'])
        if not blob:raise ValueError('Fascicolo vuoto')
        h=hashlib.sha256(blob).hexdigest()
        if ev.get('sha256')!=h or r['sha256']!=h:raise ValueError('Contenuto non attestato')
        if ricevute.setdefault(rid,(reg,h))!=(reg,h):raise ValueError('Ricevuta incoerente')
    if not viste:raise ValueError('Registro vuoto')
    return len(viste)

def test():
    # Tutti i riferimenti, orari e contenuti sono fittizi. Nessun file, nessuna rete.
    blob=b'esempio di fascicolo'
    digest=hashlib.sha256(blob).hexdigest()
    o='2027-01-04T08:00:00Z'
    t='2027-01-04T07:25:00Z'
    u='2027-01-04T07:20:00Z'
    now='2027-01-04T07:50:00Z'
    key=dict(area='TR',gruppo='FULL',modello='D',data_attesa='2027-01-04',
             impronta_universo='a'*64,taglio='2026-12-01',saldo_atteso='2027-02-01',
             fonte_origini='verificata',fonte_stop='isolata')
    row=dict(**key,apertura_utc=o,disponibili_utc=u,registrati_utc=t,
             archivio='esempio',ricevuta='prova',sha256=digest)
    evidence=dict(**key,ricevuta='prova',disponibili_utc=u,deposito_utc=t,sha256=digest)
    def run(rows=None,ev=evidence,data=blob,cut=None,clock=now):
        return verifica([row] if rows is None else rows,lambda *a:o,lambda *a:ev,
                        lambda name:data,clock,cut)
    if run()!=1 or run(cut=t)!=1:raise RuntimeError('Prova positiva fallita')
    cases=[dict(rows=[]),dict(rows=[row,row]),dict(ev=None),dict(data=b'cambiato'),
        dict(ev=dict(evidence,deposito_utc='2027-01-04T07:25:01Z')),
        dict(ev=dict(evidence,disponibili_utc='2027-01-04T07:20:01Z')),
        dict(ev=dict(evidence,sha256='f'*64)),dict(ev=dict(evidence,modello='R010')),
        dict(ev=dict(evidence,ricevuta='diversa')),dict(clock=u),dict(cut=u),
        dict(rows=[dict(row,apertura_utc='2027-01-04T08:00:01Z')]),
        dict(rows=[dict(row,apertura_utc='2027-01-04T07:59:59Z')]),
        dict(rows=[dict(row,disponibili_utc=now)]),
        dict(rows=[dict(row,registrati_utc='2027-01-04T07:25Z')]),
        dict(rows=[dict(row,registrati_utc=o)],ev=dict(evidence,deposito_utc=o),clock=o)]
    for i,case in enumerate(cases,1):
        try:run(**case)
        except ValueError:continue
        raise RuntimeError(f'Prova negativa {i} non intercettata')
    print('Prove in memoria superate. Due casi validi e',len(cases),'anomalie intercettate.')
if __name__=='__main__':test()
