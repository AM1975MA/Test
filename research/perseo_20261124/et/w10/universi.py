"""Eseguire dalla radice dopo W09. Nessuna quotazione esportata."""
from pathlib import Path
import numpy as np, pandas as pd, sys, re, unicodedata, tempfile
from zipfile import ZipFile
sys.dont_write_bytecode=True
W=Path('W10'); F=Path('orig/Perseo_F29/frozen'); P=F/'project'
sys.path[:0]=[str(P/'u91'),str(P/'u92')]
import bars, cataloghi as geo
M=['TR','USA','EU']
def masks(m):
    q=np.load('rebuild/senza/grid_'+m+'d2.npz')
    z=np.load(F/'corrette'/f'{m}.npz')
    d=pd.DatetimeIndex(z['dates']); t=pd.DatetimeIndex(q['dates'])
    k=d.get_indexer(t); n=len(z['names'])
    assert d.is_monotonic_increasing and d.is_unique and k.min()>63 and (np.diff(k)==1).all()
    assert np.array_equal(q['tickers'][:n],z['names'])
    valid=np.isfinite(z['close']) & (z['close']>0)
    if m=='TR': valid&=z['volume']>0
    cumul=np.vstack([np.zeros(n,np.int32),valid.cumsum(axis=0,dtype=np.int32)])
    prev=valid[k-1]
    robust=prev & ((cumul[k]-cumul[k-63])>=50) & (cumul[np.maximum(k-125,0)]>0)
    # Conferma diretta con troncamento alla vigilia di ogni piano, inclusa la chiusura del conto.
    for i in np.r_[np.flatnonzero(q['events']),len(k)-1]:
        a=valid[:k[i]]
        assert (d[k[i]-1]<t[i]) and np.array_equal(a[-1],prev[i])
        assert np.array_equal(robust[i],a[-1] & (a[-63:].sum(0)>=50) & a[:-125].any(0))
    def pad(x): return np.pad(x,((0,0),(0,len(q['tickers'])-n)),constant_values=False)
    np.savez_compressed(W/f'maschere_{m}.npz',dates=q['dates'],tickers=q['tickers'],prev=pad(prev),robust=pad(robust))
    print(m,'maschere pronte',flush=True)
def take(z,end,**kw):
    name,=[k for k in z.namelist() if k.endswith(end)]
    return pd.read_csv(z.open(name),**kw)

def catalog():
    # U64. Ricalcolo dalle colonne descrittive del registro. Il test non rilegge classificazioni come feature.
    meta=pd.read_csv(P/'u64/results/CATALOGO_TR.csv').set_index('isin',verify_integrity=True)
    s=(P/'u64/catalogo.py').read_text()
    env=dict(np=np,pd=pd,re=re,unicodedata=unicodedata)
    exec(s[s.index('FX='):s.index('def registry')],env)
    with ZipFile(next(Path('private').glob('OLC108*.zip'))) as z:
        x=pd.read_csv(z.open('OLC108/data/XETRA_EUR_CATALOGUE.csv'),usecols=['ISIN','First Trading Date','yahoo_symbol'],parse_dates=['First Trading Date']).set_index('ISIN',verify_integrity=True)
        cov=pd.read_csv(z.open('OLC108/data/UNIVERSE_COVERAGE.csv')).set_index('isin',verify_integrity=True)
    src=meta[['index','broker_name','product_name','strategies','hedged']].copy()
    src['xetra_status']=cov.universe_status.str.split(':').str[0].reindex(src.index).fillna('FUORI_PANNELLO')
    tmp=pd.DataFrame([env['identity'](r) for _,r in src.iterrows()],index=src.index,columns=['family','hedge','status'])
    dif=(tmp!=meta[tmp.columns].fillna('')).sum()
    print('U64',len(tmp),dif.to_dict(),flush=True)
    assert dif.sum()==0
    meta[tmp.columns]=tmp
    with ZipFile(next(Path('private').rglob('EU_Original39*.zip'))) as z:
        usa=take(z,'/_repeat1/universe.csv').rename(columns={'macro_category':'category'}).assign(usable=1)
        eu=take(z,'/EU_TAXONOMY.csv')
    with ZipFile(Path('private/PERSEO_U19_DATI_COMPLETI.zip')) as z:
        tr=take(z,'/TR1846_CLASSIFICATION.csv')
    with ZipFile(next(Path('private/ETF').glob('PERSEO_U40*.zip'))) as z:
        pd.testing.assert_frame_equal(tr,take(z,'/TR1846_CLASSIFICATION.csv'))
    with tempfile.TemporaryDirectory(dir=W) as tmpdir:
        geo.INPUT=Path(tmpdir)
        eu.to_csv(geo.INPUT/'eu165_tassonomia.csv',index=False)
        tr.to_csv(geo.INPUT/'tr1846_origine.csv.gz',index=False)
        # Come da U91/FONTI.md la lista pubblicata coincide con l'insieme U64. Non si ricostruiscono le pagine del PDF.
        meta[[]].assign(pagina_pdf='').to_csv(geo.INPUT/'tr_italia_isin.csv')
        geo.save=lambda *args:None
        geo.from_git=lambda key:usa if key.endswith('UNIVERSE.csv') else meta.reset_index()
        complete=geo.build()
    cols=['market','ticker','symbol','isin','origine']
    active=complete[complete.ammesso][cols].fillna('').sort_values(cols).reset_index(drop=True)
    old=pd.read_csv(P/'u91/risultati/panieri_attivi.csv.gz',keep_default_na=False)[cols].sort_values(cols).reset_index(drop=True)
    print('U91',len(active),len(old),active.merge(old,how='outer',indicator=True).query("_merge!='both'").head(),flush=True)
    pd.testing.assert_frame_equal(active,old)
    trm=active.query('market=="TR"').set_index('isin')
    listings=x.loc[trm.index]
    assert (listings.yahoo_symbol==trm.symbol).all()
    assert (pd.to_datetime(meta.loc[trm.index,'listing_first_date'])==listings['First Trading Date']).all()
    return complete,meta,listings


def audit(root, complete, meta, listings):
    sys.path.insert(0,str(P/'u109'))
    import quotazioni
    quotazioni.restore(root,root/'u109')
    rows=[];months=[];events=[];private=[];diff=[];rejected=[]
    orders=pd.read_csv('W09/storico_movimenti.csv.gz',parse_dates=['data']).query('scenario=="base" and qty>0')
    for m in M:
        cat=bars.metadata(m)
        z=np.load(F/'corrette'/f'{m}.npz')
        raw=np.load(root/f'{m}.npz')
        built=np.load(root/'u109'/f'{m}.npz')
        np.testing.assert_array_equal(cat.index,z['names'])
        for field in ['dates','names']:
            np.testing.assert_array_equal(z[field],built[field])
        for field in bars.FIELDS:
            a,b,c=raw[field],built[field],z[field]
            different=~np.isclose(a,c,rtol=0,atol=1.e-10,equal_nan=True)
            fixed=~np.isclose(b,c,rtol=0,atol=1.e-10,equal_nan=True)
            diff.append([m,field,c.size,np.isfinite(c).sum(),different.sum(),fixed.sum()])
            assert not fixed.any()
        h=np.load(W/f'maschere_{m}.npz'); prev,ok=h['prev'],h['robust']
        d=pd.DatetimeIndex(h['dates']); tick=pd.Index(h['tickers']); n=len(cat)
        assert tick[:n].equals(cat.index)
        first=np.flatnonzero(~d.to_period('M').duplicated()&(d<'2026-11-02'));assert len(first)==82
        age=pd.Series(pd.NaT,index=cat.index)
        early=np.zeros_like(prev)
        if m=='TR':
            age=listings.loc[cat.index,'First Trading Date']
            early[:,:n]=(age.to_numpy()[None,:]>=d.to_numpy()[:,None])
        v=z['close']
        day=pd.DatetimeIndex(z['dates'])
        begin=pd.Series(day[np.isfinite(v).argmax(0)],index=cat.index).where(np.isfinite(v).any(0))
        private.append(pd.DataFrame(dict(area=m,voce=cat.index,famiglia=cat.family,inizio_xetra=age,primo_prezzo=begin,ammesso=prev[first,:n].sum(0),stress=ok[first,:n].sum(0))))
        for i in first:
            months.append([m,d[i],day[day.get_loc(d[i])-1],n,prev[i].sum(),ok[i].sum(),(prev[i]&early[i]).sum(),cat.family[prev[i,:n]].nunique(),cat.family[ok[i,:n]].nunique()])
        p=np.load('rebuild/senza/plans_'+m+'_D.npz')
        j=p['ix']; ids=p['plan'][0,:,:2].astype(int)
        chk=ids<n; nr=0
        for r,i in enumerate(j):
            for ix in ids[r,chk[r]]:
                events.append([m,d[i],tick[ix],prev[i,ix],ok[i,ix],early[i,ix]])
                nr+=1
        fail=chk&~ok[j[:,None],ids]
        purchases=orders[orders.area==m]
        ii=d.get_indexer(purchases.data); jj=tick.get_indexer(purchases.ticker)
        assert ii.min()>=0 and jj.min()>=0
        rejected.append(purchases.loc[~ok[ii,jj],['area','modello','ticker','data']])
        rows.append([m,(complete.market==m).sum(),n,cat.family.nunique(),int(begin.notna().sum()),(begin<age).sum(),(prev&early).sum(),
                     prev[first].sum(),ok[first].sum(),prev[first[0]].sum(),prev[first[-1]].sum(),ok[first[0]].sum(),ok[first[-1]].sum(),
                     len(j),nr,fail.sum(),fail[d[j]>='2024-01-01'].sum(),len(ii),(~prev[ii,jj]).sum(),(~ok[ii,jj]).sum(),early[ii,jj].sum()])
    def save(data,cols,name):
        a=pd.DataFrame(data,columns=cols.split())
        a.to_csv(W/name,index=False)
        return a
    print(save(rows,'area candidati U91 famiglie con_chiusura prima_di_xetra prev_ante_xetra ammessi_mese stress_mese ammessi_inizio ammessi_fine stress_inizio stress_fine piani linee respinte respinte_2024 acquisti_W09 senza_chiusura acquisti_respinti_stress acquisti_ante_xetra','universi.csv').to_string(index=False))
    save(months,'area data vigilia candidati ammessi stress ante_xetra famiglie famiglie_stress','universi_mesi.csv')
    save(diff,'area campo celle presenti scarti_U92 scarti_U109','universi_barre.csv')
    save(events,'area data titolo prev robust ante_xetra','universi_piani.csv.gz')
    pd.concat(rejected).to_csv(W/'universi_acquisti.csv.gz',index=False)
    pd.concat(private).to_csv(W/'universi_dettaglio.csv.gz',index=False)

if __name__=='__main__':
    for m in M: masks(m)
    complete,meta,listings=catalog()
    with tempfile.TemporaryDirectory(dir=W) as temp:
        bars.build(Path('private'),Path(temp))
        audit(Path(temp),complete,meta,listings)
