"""Traccia delle date d'ingresso, confronto delle chiavi P01, UTC indicativo e cronologia fra aree."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from zipfile import ZipFile
from hashlib import file_digest
a,b,inputs,out,qfile=[Path(x).resolve() for x in sys.argv[1:]]
F=a/'inputs/Perseo_F29/frozen'
with qfile.open('rb') as f:assert file_digest(f,'sha256').hexdigest()=='471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424'
with ZipFile(qfile) as arc:
    x=pd.read_csv(arc.open('studio/risultati/p01_caratteristiche.csv.gz'),compression='gzip')
p=pd.read_csv(a/'et12/dati/piani.csv')
p=p[p.date<'2026-11-02'].sort_values(['market','date']).copy()
x=x[x.date<'2026-11-02'].copy()
x['mese']=x.date.str[:7]
p['mese']=p.date.str[:7]
for key in ['prior','rank_known','plan_known','last_scheduled_session']:assert x[key].lt(x.date).all()
for key in ['ticker','position','family']:assert not x.duplicated(['market','date',key]).any()
for col in ['input_utc_proxy','prior_close_utc_proxy','decision_utc_proxy']:
    x[col]=pd.to_datetime(x[col],utc=True)
assert (x.input_utc_proxy<x.decision_utc_proxy).all() and (x.prior_close_utc_proxy<x.decision_utc_proxy).all()
x['una_seduta_diversa']=x.prior.ne(x.last_scheduled_session)
x['secondi_teorici']=(x.decision_utc_proxy-x.input_utc_proxy).dt.total_seconds()
x['successiva']=x.last_scheduled_session.gt(x.prior)
z=x.groupby(['market','date','venue_proxy']).agg(linee=('position','size'),fonte_alternativa=('archive_fallback','sum'),precedente=('prior','max'),ultima_seduta=('last_scheduled_session','max'),precedente_diversa=('una_seduta_diversa','sum'),locale_piu_recente=('successiva','sum'),chiusura_indicativa_UTC=('prior_close_utc_proxy','max'),dati_indicativi_UTC=('input_utc_proxy','max'),decisione_indicativa_UTC=('decision_utc_proxy','min'),margine_indicativo_secondi=('secondi_teorici','min')).reset_index()
z.to_csv(out/'proxy_UTC.csv',index=False)
print(z.groupby('market').sum(numeric_only=True).to_string(),flush=True)
fc=pd.concat([pd.read_csv(x) for x in sorted((b/'D2/et119/out').glob('forecast*.gz'))])
key=['market','date','ticker']
r=x[x.date>='2022-01-03'].set_index(key).position.sort_index()
u=fc[fc.position.gt(0)].set_index(key).position.sort_index()
pd.testing.assert_series_equal(r,u)
sys.path.insert(0,str(b/'D2/prova'))
import rettifiche
filters=[]
for m in ['EU','TR','USA']:
    raw=rettifiche.carica(m)
    days=pd.DatetimeIndex(raw['dates'])
    names=pd.Index(raw['names'])
    for d,g in fc[fc.market==m].groupby('date'):
        h=days.get_loc(d)
        g=g.set_index('ticker').loc[names]
        ok=np.isfinite(np.diff(np.log(raw['close'][h-64:h]),axis=0))
        whole=ok[:,g.position.values>0].sum(1)>=10
        use=ok&whole[:,None]
        valid=(use.sum(0)>=42)&(use[-21:].sum(0)>=14)
        filters.append(dict(area=m,data=d,rappresentanti=(g.position>0).sum(),linee=len(g),ammessi=valid.sum(),scarti_tra_P01_ed_ET119=0,scarti_con_integrazioni=(valid!=g.ok.to_numpy(bool)).sum()))
df=pd.DataFrame(filters);df.to_csv(out/'raccordo.csv',index=False)
print(df.groupby('area').sum(numeric_only=True).to_string(),flush=True)
qa=pd.read_csv(a/('nuovi/u76.csv' if (a/'nuovi/u76.csv').exists() else 'consegna/u76.csv'))
qa['mese']=qa.data_U76.str[:7]
d=pd.read_csv(out/'date_s11.csv')
d['trimestre']=pd.to_datetime(d.date).dt.to_period('Q').dt.start_time.dt.strftime('%Y-%m-%d')
t=pd.read_csv(out/'trimestri_s11.csv').query("gruppo=='FULL'").set_index(['area','trimestre'])
traces=d[d.stima].set_index(['market','date'])
f7=pd.read_csv(out/'calibrazione.csv').set_index(['area','data'])
pair=pd.read_pickle(a/'rebuild/full/pairs.pkl')
pair['date']=pair.date.dt.strftime('%Y-%m-%d')
end=pair.groupby(['market','date']).end.first().to_dict()
ranks={}
for model,path,time,stamp in [('M4',a/'W09/ridge_full.csv.gz','month','last_maturity'),('M5',a/'W09/list_full.csv','mese','ultima'),('M6',a/'rebuild/full/coef.csv','month','max_maturity')]:
    table=pd.read_csv(path)
    assert (table[stamp]<table[time]+'-01').all()
    ranks[model]=table.groupby(time)[stamp].max().to_dict()
rows=[]
for m in ['EU','TR','USA']:
    cal=pd.read_csv(F/'project/u91/risultati/selezione_regionale.csv').query('market==@m')
    cal=cal.set_index(cal.date.str[:7])
    h=qa[qa.area==m].set_index('mese')
    pri=x[x.market==m].groupby('mese').first()
    with np.load(Path('base109')/(m+'.npz')) as bars:days=pd.DatetimeIndex(bars['dates'])
    for ix,r in p[p.market==m].iterrows():
        dt=r.date;mo=dt[:7];before=days[days.get_loc(dt)-1].strftime('%Y-%m-%d')
        cand=h.loc[mo]
        reg=cal.loc[mo]
        assert reg.known<reg.date and reg.date<=dt and cand.data_U76<=dt
        active=pd.notna(r.a)
        key=(m,dt);pair_here=key in end
        job=f7.loc[key] if key in f7.index else None
        s=traces.loc[key] if key in traces.index else None
        at=t.loc[(m,s.trimestre)] if s is not None else None
        def stamp(model):return ranks[model].get(mo,'') if pair_here else ''
        latest=[v for v in [before,r.known,r.prior,cand.data_punteggio,cand.ultima_seduta,reg.known,stamp('M4'),stamp('M5'),stamp('M6'),job.ultima_maturazione if job is not None else '',at.ultima_maturazione if at is not None else ''] if pd.notna(v)]
        assert max(latest)<dt
        rows.append(dict(area=m,data=dt,attiva=active,formazione_U76=cand.data_U76,punteggio_U76=cand.data_punteggio,ultima_seduta_U76=cand.ultima_seduta,maschera=cand.ammissione,formazione_U91=reg.date,chiusura_U91=reg.known,fonte_U109=r.known,primo_piano_mese=pri.loc[mo].date if active else '',coppie_M6=pair_here,ultimo_esito_M4=stamp('M4'),ultimo_esito_M5=stamp('M5'),ultimo_esito_M6=stamp('M6'),proposta_F7=job is not None,ultimo_esito_F7=job.ultima_maturazione if job is not None else '',cambio_F7=r.changed,ultima_seduta_W19=before if active else '',stime_S11=at is not None,S11_dati_al=s.cut if s is not None else '',S11_maturazione=at.ultima_maturazione if at is not None else '',S11_fit=s.trimestre if s is not None else '',ultimo_input=max(latest),ricevuta_completa=False))
df=pd.DataFrame(rows)
assert len(df)==271 and df.attiva.sum()==269
df.to_csv(out/'cronologia.csv',index=False)
print(df.groupby('area').sum(numeric_only=True).to_string(),flush=True)
with ZipFile(next(inputs.rglob('Perseo_F21_F23*.zip'))) as arc:calendar=pd.read_csv(arc.open('calendar_full.csv'))
new=pd.read_csv(F.parent/'results/calendar_eu.csv.gz')
assert (new.last_local_session<new.date).all()
test=new.groupby('date').agg(ammessi_rivisti=('rank','count'),ammessi_iniziali=('old_rank','count'),aggiunti=('added','sum'),persi=('lost','sum')).reset_index()
test=test[test.aggiunti.gt(0)|test.persi.gt(0)]
result=test.merge(calendar[['date','original_ranked','repaired_ranked']],on='date',validate='1:1')
assert len(result)==len(test)==len(calendar)==5
with ZipFile(next(inputs.rglob('Perseo_F21_F23*.zip'))) as arc:
    mask=pd.read_csv(arc.open('mask_full.csv.gz'),compression='gzip').rename(columns={'index':'ticker'})
    audit=pd.read_csv(arc.open('restored_source_audit.csv.gz'),compression='gzip')
with np.load('base109/EU.npz') as data:
    close=pd.DataFrame(data['close'],columns=data['names'],index=pd.DatetimeIndex(data['dates']).strftime('%Y-%m-%d'))
take=new[new.added].merge(mask,on=['date','ticker'],how='left',validate='1:1',indicator=True)
take['fuori_F21']=take._merge.eq('left_only')
assert (~take.ticker.isin(close.columns)).equals(take.fuori_F21)
take['valida']=np.array([False if r.fuori_F21 else (r.last_local_session<r.known and r.last_local_session in close.index and close.at[r.last_local_session,r.ticker]>0) for r in take.itertuples()])
assert take.valida.equals(take.restored.eq(True))
take['chiusura_assente']=~take.fuori_F21 & ~take.valida
assert (take.loc[take.chiusura_assente,'last_local_session']<take.loc[take.chiusura_assente,'known']).all()
source=audit.merge(take[take.valida][['date','ticker','last_local_session']],on=['date','ticker'],validate='m:1',how='left')
assert (source.source_date==source.last_local_session).all() and len(source)==2*take.valida.sum()
assert not source.duplicated(['date','ticker','model']).any() and set(source.model)=={'HYBRID','RETURN'}
check=take.groupby('date').agg(fuori_F21=('fuori_F21','sum'),chiusura_assente=('chiusura_assente','sum'),recuperati_F21=('valida','sum')).reset_index()
result=result.merge(check,validate='1:1',on='date')
assert (result.ammessi_iniziali==result.original_ranked).all() and (result.repaired_ranked-result.original_ranked==result.recuperati_F21).all()
assert (result.aggiunti==result.fuori_F21+result.chiusura_assente+result.recuperati_F21).all()
print(result.to_string(),flush=True)
result.to_csv(out/'f21.csv',index=False)
