"""Audit retrospettivo W26. Dalla radice Perseo. Non usa le colonne con esiti dei segnali."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import pandas as pd, numpy as np, json, sys, warnings
assert __debug__
P=Path(__file__).resolve().parent
GIT=P/'git'
INP=P/'input'
PR=P/'privato'
SUM=P/'riepiloghi'
PR.mkdir(exist_ok=True); SUM.mkdir(exist_ok=True)
F=Path.cwd()/'D2/inputs/Perseo_F29'
R=F/'frozen'
SRC=R/'project'
META=pd.read_csv('W17/privato/universo.csv',keep_default_na=False)
tar=['market','signal_date','ticker','RETURN','HYBRID','FULL']
def emit(x,name,private=False):
    x.to_csv((PR if private else SUM)/(name+'.csv'),index=False,float_format='%.12g')
def prepare():
    # Soli punteggi per la finestra utile, esclusi tutti gli esiti.
    z=next(INP.rglob('Perseo_F8_Forensic_Sorgente_20261211.zip'))
    assert sha256(z.read_bytes()).hexdigest()=='71e151c5347acb88bfd1bc764775403532e7307a884e382f62f59a66a961d66a'
    with ZipFile(z) as f:
        q=pd.read_csv(f.open('results/source_scores.csv.gz'),compression='gzip',usecols=tar+['source','CURRENT_FUSION','FIXED_FUSION'],float_precision='round_trip')
        q=q[(q.signal_date>='2021-12-01') & ((q.market=='USA')==(q.source=='OLC16'))]
        t=pd.read_csv(f.open('results/u19_training_keys_audit.csv'))
        assert (t.last_grace<t.cutoff).all() and (t.last_exit<t.cutoff).all() and (t.status=='PASS').all()
        f19=json.loads(f.read('U19_CONTEXT_FITS.json'))
        assert all(not a['max_exit'] or a['max_exit']<a['cutoff'] for a in f19 if a['candidate']=='LOCAL')
        emit(t,'tagli_F8',True)
    y=next(INP.rglob('OLC100_FORWARD_TOP2_20261112_VERIFICATO.zip'))
    assert sha256(y.read_bytes()).hexdigest()=='c7dbf293880ffcb1b7fdd1fd332a3ed3292dbd7a7625f34bc03aae7dd07b1be5'
    with ZipFile(y) as f:
        v=pd.read_csv(f.open('OLC100_FORWARD_TOP2_20261112/USA_OLC19_CONTEXTUAL_FORWARD_SCORES.csv'),float_precision='round_trip')
        v=v.rename(columns={'TOP2_CONTEXT_REVALUE_FUSION':'FULL','TOP2_CONTEXT_REVALUE_SMOOTH':'HYBRID'}).assign(market='USA',source='OLC100')
    x=pd.concat([q,v[tar+['source']]],ignore_index=True)
    x.to_csv(PR/'archivio.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.17g')
def scores():
    x=pd.read_csv(PR/'archivio.csv.gz',float_precision='round_trip')
    k=['signal_date','ticker']
    for m,source,name in [('TR','u59','SCORES_LOCAL_TR.csv.gz'),('EU','u55','SCORES_LOCAL_EU.csv')]:
        p=GIT/source/'results'
        a=pd.read_csv(p/name,float_precision='round_trip').rename(columns={'return_rank':'RETURN','hybrid_smooth':'HYBRID','score':'FULL'})
        j=json.loads((p/'QA_RANKING.json').read_text())
        assert (j.get('latest_training_exit') or j.get('fit_max_exit'))<j['fit_cutoff']<'2026-06-30'
        b=x[(x.market==m)&(x.signal_date=='2026-06-30')].sort_values(k)
        c=a[a.signal_date=='2026-06-30'].sort_values(k)
        assert len(b)==len(c)==j['june_rows']
        np.testing.assert_array_equal(b[k].values,c[k].values)
        np.testing.assert_allclose(b.FULL,c.FULL,atol=1.e-12,rtol=0.)
        x=pd.concat([x,a.loc[a.signal_date>'2026-06-30',tar].assign(source=source)],ignore_index=True)
    assert not x.duplicated(['market']+k).any()
    x['ricalcolo']=.475*x.RETURN+.525*x.HYBRID
    x['scarto']=abs(x.ricalcolo-x.FULL)
    print(x.groupby(['market','source']).scarto.agg(['max','size']))
    np.testing.assert_allclose(x.ricalcolo,x.FULL,atol=1e-12,rtol=0.)
    return x
def scenarios(x):
    results=[];cases=[];books=[]
    for m in ['TR','EU','USA']:
        c=META[META.market.eq(m)].set_index('ticker')
        folder=SRC/'u76/results'/m
        r=pd.concat([pd.read_csv(p) for p in sorted(folder.glob('CANDIDATI_202[2-6].csv.gz'))],ignore_index=True)
        if m=='EU':
            alt=pd.read_csv(F/'results/calendar_eu.csv.gz').merge(pd.read_csv(F/'results/calendar_summary.csv',usecols=['date','score_date']),on='date',validate='m:1')
            alt['known']=alt.last_local_session
            r=pd.concat([alt[r.columns],r[~r.date.isin(alt.date)]],ignore_index=True)
        r=r[(r.date>='2022-01-01')&(r.date<'2026-11-01')]
        assert (r.known<r.date).all() and (r.score_date<r.date).all()
        s=x[x.market.eq(m)].rename(columns={'signal_date':'score_date'})
        a=r.merge(s,how='left',on=['ticker','score_date'],validate='m:1')
        for field in ['RETURN','HYBRID','FULL','ricalcolo','CURRENT_FUSION','FIXED_FUSION']:
            a['r_'+field]=a[field].where(a.eligible).groupby(a.date).rank(method='max',ascending=False)
        valid=a[a['rank'].notna() & a.eligible & a.ticker.isin(c.index)].copy()
        valid['area']=m
        valid['mese']=valid.date.str[:7]
        books.append(valid['area mese ticker date known score_date RETURN HYBRID FULL rank CURRENT_FUSION'.split()])
        valid['periodo']=np.where(valid.date<'2024-01-01','2022-23','2024-26')
        valid['diff']=~np.isclose(valid['rank'],valid.r_ricalcolo)
        print(m,len(valid),valid['diff'].sum(),valid.r_ricalcolo.isna().sum())
        if valid['diff'].sum():
            print(valid[valid['diff']].head())
        for (src,per),u in valid.groupby(['source','periodo'],dropna=False):
            results.append([m,per,src,u.date.nunique(),len(u),u.scarto.max(),u.r_ricalcolo.isna().sum(),u['diff'].sum()])
        if m=='TR':
            valid['symbol']=valid.ticker.map(c.symbol)
            ind=valid.ticker.map(c.indice)
            trk=ind.str.contains('^(?:msci|ftse) korea ');tro=ind.str.contains('gold miners|commodity producers gold')
            valid['tema']=np.select([trk,tro],['Corea','Auriferi'],'altro')
            cases=valid[(trk|tro)&(valid.date>='2024-01-01')].copy()
            cases=cases.sort_values(['date','rank'])
            emit(cases,'dettagli_TR',True)
            key=cases.loc[((cases.date=='2026-05-04')&cases.tema.eq('Corea'))|((cases.date=='2026-08-03') & cases.tema.eq('Auriferi'))]
            print(key[['score_date','symbol','tema','rank','RETURN','HYBRID','FULL','r_RETURN','r_HYBRID','r_CURRENT_FUSION','r_FIXED_FUSION']].to_string(index=False))
            emit(key[['score_date','date','source','symbol','tema','rank','r_RETURN','r_HYBRID','r_CURRENT_FUSION','r_FIXED_FUSION']],'componenti',True)
    z=pd.DataFrame(results,columns='area periodo fonte mesi righe errore_max non_coperte differenze'.split())
    emit(z,'ranghi')
    print(z.to_string(index=False))
    assert z.righe.sum()==92434 and z.differenze.sum()==0 and z.non_coperte.sum()==0
    book=pd.concat(books,ignore_index=True).sort_values(['area','mese','rank','ticker'])
    assert not book.duplicated(['area','mese','ticker']).any()
    assert book.drop(columns='CURRENT_FUSION').notna().all().all()
    book.to_csv(PR/'segnali.csv.gz',index=False,float_format='%.17g',compression={'method':'gzip','mtime':0})
if __name__=='__main__':
    if '--prepara' in sys.argv:prepare()
    x=scores();scenarios(x)
