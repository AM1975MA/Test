"""X7F. Registrazione locale da un pannello X6 predisposto alla data."""
from panel import features,answers,load,verify
from model import *
import json,sys,tempfile,hashlib,io
from datetime import datetime,timezone
def sha(data):return hashlib.sha256(data).hexdigest()
def aware(s):
    a=pd.Timestamp(s)
    if a.tzinfo is None:raise ValueError('orario privo di fuso')
    return a
def freeze(folder,dest,replay=False):
    meta_bytes=(folder/'meta.json').read_bytes()
    meta=json.loads(meta_bytes)
    m,h=meta['area'],meta['H']
    assert m in ('TR','USA','EU') and h in (5,21)
    if replay!=bool(meta['simulazione']):raise ValueError('modalità incoerente')
    data=(folder/'panel.parquet').read_bytes()
    if sha(data)!=meta['sha256']:raise ValueError('pannello modificato')
    dates=pd.DatetimeIndex(meta['giorni'])
    assert dates.tz is None and dates.is_monotonic_increasing and dates.is_unique
    assert dates[0]==pd.Timestamp({'USA':'2007-03-01','TR':'2023-02-01','EU':'2013-02-01'}[m])
    cutoff=dates[-1]
    close,known,entry,exit_=[aware(meta[k]) for k in ('chiusura','disponibile','apertura','uscita')]
    zone='America/New_York' if m=='USA' else 'Europe/Berlin'
    assert close.tz_convert(zone).date()==cutoff.date() and close<=known<entry<exit_
    assert entry.tz_convert(zone).date()>cutoff.date() and meta['fonte'].strip()
    if not replay:
        if cutoff < pd.Timestamp('2027-01-01') or not known<=pd.Timestamp.now(tz='UTC')<entry:
            raise ValueError('finestra di previsione chiusa o dati non ancora disponibili')
    a=pd.read_parquet(io.BytesIO(data))
    assert set(a.columns)==set('data j adv alto valido anno mom21 y freq mom beta vol'.split())
    assert a.data.isin(dates).all() and a.data.max()==cutoff and a.adv.notna().all()
    if a.loc[a.data>=dates[-(h+1)],'y'].notna().any():raise ValueError('esito non maturato')
    p=features(a.drop(columns='y'),dates)
    y,_=answers(a,dates,p,h)
    w=p['w'];z=stdrank(y,w);z[~(np.isfinite(y)|~w).all(1)]=np.nan
    pred,log=walk(p['x'],p['ok'],z,h,w.sum(1))
    mask=w[-1];xs=p['x'][-1];state=p['states'][-1]
    scored=bool(p['ok'][-1] and np.isfinite(pred[-1,0]).all())
    rows=[]
    for i in np.flatnonzero(mask):
        rec={'j':int(p['ids'][-1,i])}
        if scored:rec.update({k:float(pred[-1,i,j]) for j,k in enumerate(MODELS)})
        if p['varia'][-1] and np.isfinite(state[0]):
            rec.update(freq=xs[i,3],mom=xs[i,0],scelta=xs[i,3] if state[0] else xs[i,0],media=(xs[i,3]+xs[i,0])/2)
        rows.append(rec)
    now=pd.Timestamp.now(tz='UTC')
    if not replay and now>=entry:raise ValueError('tempo di registrazione scaduto')
    out=dict(area=m,H=h,data=str(cutoff.date()),modo='SIMULAZIONE' if replay else 'PREVISIONE_LOCALE',
             registrazione=None if replay else now.isoformat(),meta=sha(meta_bytes),input=sha(data),
             codice={i:sha((ROOT/i).read_bytes()) for i in ['model.py','panel.py','freeze.py']},
             apertura=str(entry),uscita=str(exit_),modelli=scored,stati=[int(i) if np.isfinite(i) else None for i in state],
             ultimo_fit=str(dates[log[-1][0]].date()) if log else None,righe=rows)
    content=json.dumps(out,sort_keys=True,allow_nan=False).encode()
    dest.mkdir(exist_ok=True,parents=True)
    name=dest/f"{out['modo']}_{m}_{h}_{cutoff.date()}.json"
    with name.open('xb') as f:f.write(content)
    return out,sha(content)
def test():
    verify();data=[]
    for m in ['USA','TR','EU']:
        for h in (5,21):
            p=load(m,h)
            dt=p['dates'];f=pd.read_parquet(PR/f'pred_{m}_{h}.parquet')
            t=dt.get_loc(f.loc[f.data<=dt[-h-2],'data'].max())
            s=dt[t]
            a=p['a'].query('data<=@s').copy();a.loc[a.data>=dt[t-h],'y']=np.nan
            def time(i,hh):return (dt[i]+pd.Timedelta(hours=hh)).tz_localize('UTC').isoformat()
            with tempfile.TemporaryDirectory() as d:
                b=Path(d);file=b/'panel.parquet';a.to_parquet(file,index=False)
                meta=dict(area=m,H=h,simulazione=True,fonte='X6B · orari fittizi',
                    giorni=dt[:t+1].strftime('%Y-%m-%d').tolist(),chiusura=time(t,20),disponibile=time(t,21),
                    apertura=time(t+1,14),uscita=time(t+1+h,14),sha256=sha(file.read_bytes()))
                (b/'meta.json').write_text(json.dumps(meta))
                result,dig=freeze(b,b/'out',True)
                g=pd.DataFrame(result['righe']).set_index('j').sort_index()
                original=f[f.data==s].set_index('j').sort_index()[list('ABCD')]
                np.testing.assert_array_equal(g.index,original.index)
                err=np.max(abs(g[list('ABCD')].to_numpy()-original.to_numpy()))
                assert err<1e-10
                try:freeze(b,b/'out',True)
                except FileExistsError:pass
                else:raise AssertionError('sovrascrittura')
                meta['simulazione']=False;(b/'meta.json').write_text(json.dumps(meta))
                try:freeze(b,b/'out')
                except ValueError as ex:assert 'finestra' in str(ex)
                else:raise AssertionError('convalida impropria')
                data.append(dict(area=m,H=h,data=s.date(),nomi=len(g),errore=err,duplicato_bloccato=True,storico_bloccato=True))
                (PR/f'simulazione_{m}_{h}.json').write_text(json.dumps(result,sort_keys=True))
    save(data,'simulazioni')
if __name__=='__main__':
    if sys.argv[1:]==['--test']:test()
    else:
        if len(sys.argv)!=3:raise SystemExit('freeze.py cartella_snapshot cartella_registro')
        result,dig=freeze(Path(sys.argv[1]),Path(sys.argv[2]))
        print(result['modo'],result['area'],result['H'],result['data'],dig)
