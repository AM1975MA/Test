"""ET196. Dalla radice del pacchetto eseguire python -B et196/revisione/audit.py --out tmp196
Copertura delle griglie, dei metadati, dei piani e degli eseguiti simulati.
I file di diagnostica vengono generati accanto allo script o in --out.
"""
import argparse
import hashlib
from pathlib import Path
import sys
import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
F = 'inputs/Perseo_F29/frozen/'
CAT = F + 'project/u64/results/CATALOGO_TR.csv'
PAN = F + 'project/u91/risultati/panieri_attivi.csv.gz'
N1 = 'prova/data/d_n1.csv'
P = 'tmp192/piani_TR.npz'
Q = 'tmp/prices_TR.npz'
MASK = 'tmp/mask_TR.npy'
KEY = ['giorno', 'isin']


def check_inputs():
    sha = {s.split()[1]:s.split()[0] for s in Path('et195/INPUT.txt').read_text().splitlines() if s}
    sha[N1] = '1480aeb25a835e21395ee15022fef9ef1577b18e370a57224f78f598eeb6ca61'
    for path in (P,Q,MASK,CAT,PAN,N1,F+'corrette/TR.npz','prova/rettifiche.py',
                 'prova/data/d_ottobre_locale.csv','prova/data/d_variazioni.csv'):
        with open(path,'rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest() != sha[path]:
                raise ValueError(f'Impronta inattesa {path}')


def audit_fills(out,p,q,raw,di,cat,mask,n1,fixes,historic):
    """Eseguiti simulati. Controllo prezzi prima dello slittamento sugli stop.
    Il volume delle quote rettificate è un indicatore grezzo di pressione.
    """
    with np.load('tmp196/base.npz') as z:
        assert np.array_equal(z['dates'],q['dates']) and np.array_equal(z['r'],p['r'])
        assert z['start'].item()==p['mesi'][24]
        models = z['models']
        assert models.tolist()==['UNICA','UO','X','F7','C']
        sizes = z['sizes']
        f = z['fills']
    assert sizes.shape==(91,5,4) and sizes.sum()==len(f)
    assert f.dtype.names==('day','id','qty','price','fee','stop')
    i,b,s = np.repeat(np.indices(sizes.shape).reshape(3,-1),sizes.ravel(),axis=1)
    k,j = f['day'].astype(int),f['id'].astype(int)
    start = int(p['mesi'][24])
    assert k.min()>=start and k.max()<len(q['dates'])-1 and j.max()<len(cat)
    r = p['r'][i]
    assert mask[r[r!=0]-1,j[r!=0]].all() and q['observed'][k,j].all()
    meta = cat.iloc[np.unique(j)]
    assert meta.xetra_vetted.all() and meta.price_source.eq('XETRA_OLC108').all()
    for fld in ['inception_date','listing_first_date','first_price','last_price']:
        dt = pd.to_datetime(cat[fld]).values[j]
        assert ((dt>=q['dates'][k]) if fld=='last_price' else (dt<=q['dates'][k])).all()
    o,hi,lo,cl,v = [raw[field][di[k],j] for field in ('open','high','low','close','volume')]
    for x in (o,hi,lo,cl,v):
        assert np.isfinite(x).all() and (x>0).all()
    assert np.array_equal(o,q['O'][k,j]) and np.array_equal(lo,q['L'][k,j]) and np.array_equal(cl,q['C'][k,j])
    assert ((cl>=lo)&(cl<=hi)).all()
    stop = f['stop'].astype(bool)
    assert (f['qty'][stop]<0).all()
    px = f['price']/np.where(stop,1-np.where(s==3,.002,.001),1.)
    np.testing.assert_allclose(px[~stop],o[~stop],atol=1.e-9,rtol=0.)
    assert (px[stop]<=o[stop]+1.e-9).all() and (px[stop]>=np.minimum(lo[stop],o[stop])-1.e-9).all()
    outside = np.maximum(1-o/lo,o/hi-1)>1.e-6
    pre_out = np.maximum(1-px/lo,px/hi-1)>1.e-6
    assert not (pre_out&~outside).any()
    daily = pd.DataFrame(dict(i=i,b=b,s=s,k=k,j=j,qty_abs=abs(f['qty'])))
    # Mai sommare tra repliche, scenari o modelli. Include più movimenti del giorno sullo stesso titolo.
    pressure = daily.groupby(['i','b','s','k','j'],sort=False).qty_abs.transform('sum').to_numpy()/v
    a = pd.DataFrame(dict(modello=models[b],gruppo=np.where(r==0,'catalogo','90'),
             scenario=np.array(['base','costo','ritardo','congiunto'])[s],r=r,giorno=q['dates'][k],
             isin=raw['names'][j],simbolo=cat.symbol.values[j],volume=v,storico=historic[di[k],j],
             fuori_range=outside,prezzo_fuori=pre_out,acquisto=f['qty']>0,stop=stop,pressione=pressure))
    key = ['modello','gruppo','scenario']
    a['stacco_n1'] = pd.MultiIndex.from_frame(a[KEY]).isin(pd.MultiIndex.from_frame(n1[KEY]))
    a['d2'] = pd.MultiIndex.from_frame(a[KEY]).isin(pd.MultiIndex.from_frame(fixes[KEY]))
    stats=[]
    flags=[]
    for group,sl in a.groupby(key):
        u = sl.drop_duplicates(['r']+KEY)
        stats.append(dict(zip(key,group),eseguiti=len(sl),isin=sl['isin'].nunique(),coppie_isin_data=len(sl.drop_duplicates(KEY)),
            slot_isin_data=len(u),slot_oltre10pct=(u.pressione>.1).sum(),slot_oltre100pct=(u.pressione>1).sum(),
            max_rapporto=u.pressione.max(),minimo_barre_precedenti=u.storico.min(),fuori_range=sl.fuori_range.sum(),
            prezzo_pre_slip_fuori=sl.prezzo_fuori.sum(),acquisti_fuori=(sl.acquisto&sl.prezzo_fuori).sum(),stop_fuori=(sl.stop&sl.prezzo_fuori).sum(),
            stacchi_n1=sl.stacco_n1.sum(),rettifiche_d2=sl.d2.sum()))
        events = sl[sl.fuori_range|sl.stacco_n1|sl.d2|(sl.pressione>1)]
        flags.append(events.groupby(key+KEY+['simbolo','volume','fuori_range','stacco_n1','d2'],as_index=False)
            .agg(repliche=('r','nunique'),eseguiti=('r','size'),acquisti=('acquisto','sum'),stop=('stop','sum'),prezzo_pre_slip_fuori=('prezzo_fuori','sum'),
                 max_rapporto=('pressione','max')))
    pd.DataFrame(stats).to_csv(out/'copertura_eseguiti.csv',index=False,float_format='%.10g')
    pd.concat(flags).to_csv(out/'eccezioni_eseguiti.csv',index=False,float_format='%.10g')
    print(f'{len(a)} eseguiti simulati, {a["isin"].nunique()} ISIN. Aperture, chiusure, minimi e volumi osservati.')


def main(out,plans_only):
    check_inputs()
    from prova import rettifiche as d2
    raw = d2.carica('TR')
    with np.load(Q) as src:
        q = {k:src[k] for k in ('dates','tickers','observed','low_observed','O','L','C','PC')}
    with np.load(P) as src:
        p = {k:src[k] for k in ('mesi','r','ix','ids','w')}
    mask = np.load(MASK)
    days = pd.DatetimeIndex(q['dates'])
    names = pd.Index(raw['names'])
    rawdays = pd.DatetimeIndex(raw['dates'])
    di = rawdays.get_indexer(days)
    assert days.is_unique and days.is_monotonic_increasing and di.min()>=0 and (np.diff(di)==1).all()
    assert names.is_unique and np.array_equal(names,q['tickers'][:-2]) and len(names)==1848
    cat = pd.read_csv(CAT).set_index('isin',verify_integrity=True).loc[names]
    pan = pd.read_csv(PAN).query("market=='TR'").set_index('isin',verify_integrity=True).loc[names]
    assert cat.symbol.is_unique and (cat.symbol==pan.symbol).all()
    assert (pan.ticker==names).all() and pan.ammesso.all() and pan.pagina_tr.notna().all()
    pos = np.flatnonzero(p['r']==0)
    assert pos.tolist()==[90] and len(np.unique(p['r']))==91
    start = int(p['mesi'][24])
    end = len(days)-1   # ultima apertura solo di valorizzazione
    assert days[start]==pd.Timestamp('2024-01-02') and days[end]==pd.Timestamp('2026-11-02')
    for field,key in [('open','observed'),('low','low_observed')]:
        assert np.array_equal(np.isfinite(raw[field][di]),q[key][:,:len(names)])
    empty = ~np.isfinite(raw['open']).any(axis=0)
    assert np.array_equal(empty,~np.isfinite(raw['close']).any(axis=0))
    assert set(cat.symbol[empty])=={'OD7F.DE','OD7L.DE'}
    assert cat.price_source[empty].eq('JUSTETF_EUR').all()
    n1 = pd.read_csv(N1,usecols=['market','date','ticker','open_base','open_same_scale','raw_div','raw_open','raw_low','raw_high','now','prior','quote_ccy'])
    n1 = n1[n1.market=='TR'].rename(columns={'ticker':'isin','date':'giorno'})
    n1['giorno']=pd.to_datetime(n1.giorno)
    assert n1.quote_ccy.eq('EUR').all() and n1.raw_open.between(n1.raw_low,n1.raw_high).all()
    np.testing.assert_allclose(n1.raw_open*n1.prior,n1.open_base,rtol=1.e-6)
    np.testing.assert_allclose(n1.raw_open*n1['now'],n1.open_same_scale,rtol=1.e-6)
    fixes = d2.fonte().query("market=='TR'")[['ticker','day']].rename(columns={'ticker':'isin','day':'giorno'})
    fixes['giorno']=pd.to_datetime(fixes.giorno)
    ok = np.isfinite(raw['close']) & (raw['volume']>0) & np.isfinite(raw['open'])
    historic = np.cumsum(ok,axis=0,dtype=np.int32)-ok
    frames=[]
    for t in (0,4):
        ids = p['ids'][:,t,start:end,:]
        weights = p['w'][:,t,start:end,:]
        assert np.isfinite(weights).all() and weights.min()>=0 and ids.min()>=0 and ids.max()<len(q['tickers'])
        ir,k,h = np.where((weights>0)&(ids<len(names)))
        j = ids[ir,k,h]
        k = k+start
        r = p['r'][ir]
        assert mask[r[r!=0]-1,j[r!=0]].all() and not empty[j].any()
        meta = cat.iloc[j]
        assert meta.price_source.eq('XETRA_OLC108').all() and meta.xetra_vetted.all()
        assert meta.xetra_status.eq('ADMITTED').all()
        for fld in ['inception_date','listing_first_date','first_price','last_price']:
            delta = days[k] - pd.DatetimeIndex(pd.to_datetime(meta[fld]))
            assert (delta<=pd.Timedelta(0)).all() if fld=='last_price' else (delta>=pd.Timedelta(0)).all()
        o,hi,lo,cl,v = [raw[field][di[k],j] for field in d2.COL]
        pc = q['PC'][k,j]
        observed = q['observed'][k,j]
        for field in [o,hi,lo,cl,v]:
            assert np.array_equal(observed, np.isfinite(field)&(field>0))
        assert np.array_equal(q['O'][k,j],np.where(observed,o,pc))
        assert np.array_equal(q['L'][k,j],np.where(observed,lo,pc))
        assert np.array_equal(q['C'][k,j],np.where(observed,cl,pc))
        assert (pc>0).all() and (historic[di[k],j]>0).all()
        assert ((lo[observed]<=cl[observed]) & (cl[observed]<=hi[observed])).all()
        # 1e-6 relativo = 0,01 bp, per scartare scarti di rappresentazione.
        outside = np.maximum(1-o/lo,o/hi-1)>1.e-6
        df = pd.DataFrame(dict(indice=t,r=r,gruppo=np.where(r==0,'catalogo','90'),
             giorno=days[k],isin=names[j],simbolo=meta.symbol.values,valuta_meta=meta.currency.values,
             ix=np.isin(k,p['ix']),senza_barra=~observed,fuori_range=outside,
             apertura=o,alto=hi,basso=lo,chiusura=cl,volume=v,scarto_opc=o/pc-1,
             scarto_cpc=cl/pc-1,storico=historic[di[k],j],cv_ret=cl*v))
        assert not df.duplicated(['r']+KEY).any()
        frames.append(df)
    a = pd.concat(frames,ignore_index=True)
    a = a.merge(n1[KEY+['open_base','open_same_scale','raw_div','raw_open','raw_low','raw_high','now','prior','quote_ccy']],how='left',on=KEY,validate='m:1')
    a = a.merge(fixes[KEY].assign(d2=True),how='left',on=KEY,validate='m:1')
    a['d2'] = a.d2.eq(True)
    a['stacco_n1'] = a.open_base.notna()
    n = a[a.stacco_n1]
    np.testing.assert_allclose(n.apertura,n.open_base,rtol=0.,atol=1.e-9)
    a['scala_n1_bp']=(a.open_same_scale/a.open_base-1)*10000
    ac = a[a.r==0]
    assert set(map(tuple,ac[ac.indice==0][KEY].values))==set(map(tuple,ac[ac.indice==4][KEY].values))
    assert ac.loc[ac.fuori_range,'stacco_n1'].all()
    stats=[]
    events=[]
    for (t,g),df in a.groupby(['indice','gruppo']):
        for label,sl in [('tutte',df),('ix',df[df.ix])]:
            u = sl.drop_duplicates(KEY)
            stats.append(dict(indice=t,gruppo=g,sedute=label,isin=u['isin'].nunique(),date=u.giorno.nunique(),
                    slot=len(sl),slot_senza_barra=sl.senza_barra.sum(),repliche_toccate=sl[sl.senza_barra].r.nunique(),
                    coppie_isin_data=len(u),senza_barra=u.senza_barra.sum(),rettifiche_d2=u.d2.sum(),
                    minimo_barre_precedenti=u.storico.min(),fuori_range=u.fuori_range.sum(),
                    stacchi_n1=u.stacco_n1.sum(),volume_lt100=u.volume.lt(100).sum(),
                    cv_ret_lt10000=u.cv_ret.lt(10000).sum(),max_abs_gap=u.scarto_opc.abs().max(),
                    max_abs_delta_close=u.scarto_cpc.abs().max()))
        anomalies = df.senza_barra|df.fuori_range|df.stacco_n1|df.d2|(df.ix & df.cv_ret.lt(10000))
        anomalies |= df.scarto_opc.abs().gt(.10)|df.scarto_cpc.abs().gt(.15)
        flag = df[anomalies].copy()
        flag['repliche'] = flag.groupby(KEY).r.transform('size')
        events.append(flag.drop_duplicates(KEY).drop(columns=['r','open_base']))
    out.mkdir(exist_ok=True,parents=True)
    pd.DataFrame(stats).to_csv(out/'copertura_piani.csv',index=False,float_format='%.10g')
    pd.concat(events).sort_values(['indice','gruppo']+KEY).to_csv(out/'eccezioni_piani.csv',index=False,float_format='%.10g')
    by_currency = a.drop_duplicates(['gruppo','indice','isin']).groupby(['gruppo','indice','valuta_meta']).size()
    by_currency.rename('n_isin').reset_index().to_csv(out/'valuta_piani.csv',index=False)
    print(f'{len(names)} ISIN della griglia, {empty.sum()} senza dati, {a["isin"].nunique()} nei piani.')
    print(pd.DataFrame(stats).to_string(index=False))
    if not plans_only:
        audit_fills(out,p,q,raw,di,cat,mask,n1,fixes,historic)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--plans-only',action='store_true',help='Omette la verifica degli eseguiti simulati ET196')
    args = parser.parse_args()
    main(args.out,args.plans_only)
