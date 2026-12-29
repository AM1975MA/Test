"""Ricostruzione delle graduatorie U76 effettivamente lette da W19, a perimetro fisso."""
from pathlib import Path
from zipfile import ZipFile
import numpy as np,pandas as pd,sys
D=Path('donatori')
F=Path('inputs/Perseo_F29')
A=F/'frozen'
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
def score(m):
    if m=='USA':
        z=[]
        for stem,member in [('OLC99_Economic*zip','USA_SCORES.csv.gz'),('OLC100_FORWARD*zip','USA_OLC19_CONTEXTUAL_FORWARD_SCORES.csv')]:
            with ZipFile(next(D.rglob(stem))) as f:
                k=next(p for p in f.namelist() if p.endswith('/'+member))
                x=pd.read_csv(f.open(k),compression='gzip' if member.endswith('.gz') else None)
                z.append(x.rename(columns={'TOP2_CONTEXT_REVALUE_FUSION':'score'})[['signal_date','ticker','score']])
        u=pd.concat(z,ignore_index=True)
        a=pd.read_csv('usa/results/usa.csv.gz')
    else:
        z=pd.read_csv('scores/output/locali.csv.gz')
        z=z[z.market.eq(m)]
        v=pd.read_csv('W06/ingressi/'+m+('.csv' if m=='EU' else '.csv.gz'))
        u=pd.concat([z,v[v.signal_date>z.signal_date.max()]],ignore_index=True)[['signal_date','ticker','return_rank','hybrid_smooth']]
        u['score']=.475*u.return_rank+.525*u.hybrid_smooth
        a=pd.read_csv(f'scores/output/{m}_score.csv.gz')
    old=a.set_index(['signal_date','ticker']).score.sort_index()
    y=u.set_index(['signal_date','ticker']).score.sort_index()
    assert y.index.is_unique and y.index.equals(old.index)
    print(m,len(y),'scarto massimo punteggi W07',abs(y-old).max())
    np.testing.assert_allclose(y.to_numpy(),old.to_numpy(),rtol=0,atol=1.e-12)
    return y.unstack()
def load_t(m):
    hist=pd.concat(pd.read_csv(k) for k in sorted((A/'project/u76/results'/m).glob('CANDIDATI_*.csv.gz')))
    hist=hist[hist.date<'2026-11-02'].copy()
    check=pd.read_csv(f'adm/{m}_elig.csv.gz')
    q=hist.merge(check,on=['ticker','date'],suffixes=('','_alt'),how='left',validate='one_to_one')
    assert (q.known==q.known_alt).all() and (q.known<q.date).all() and (q.score_date<q.date).all()
    q['mask_u109']=q.eligible_alt
    q['rank_u109']=q['rank']
    q['clock']=q.known
    q['source']='W07'
    if m=='EU':
        z=pd.read_csv(F/'results/calendar_eu.csv.gz')
        i=z[['date','ticker','eligible','rank','last_local_session']].copy()
        with np.load(F/'evidence/EU_union.npz') as data:
            t=pd.DataFrame(data['close'],pd.DatetimeIndex(data['dates']).strftime('%Y-%m-%d'),data['names'])
        ix=t.index.get_indexer(i.last_local_session)
        jx=t.columns.get_indexer(i.ticker)
        assert jx.min()>=0 and (i.last_local_session<i.date).all()
        c=t.to_numpy()[ix,jx]
        i['mask']=(ix>=0)&(c>0)&np.isfinite(c)
        assert (i['mask']==i.eligible).all()
        u=i.set_index(['date','ticker'])
        q=q.set_index(['date','ticker'])
        assert u.index.isin(q.index).all()
        q.loc[u.index,'clock']=u.last_local_session
        q.loc[u.index,'eligible_alt']=u['mask']
        q.loc[u.index,'eligible']=u.eligible
        q.loc[u.index,'rank']=u['rank']
        q.loc[u.index,'source']='F29'
        q=q.reset_index()
    assert (q.eligible_alt==q.eligible).all()
    return q
rows=[]
for m in ['TR','USA','EU']:
    s=score(m)
    q=load_t(m)
    with np.load(A/'corrette'/f'{m}.npz') as raw:names=pd.Index(raw['names'])
    p=pd.read_csv('et12/dati/piani.csv').query("market==@m and date<'2026-11-02'")
    first=p.groupby(p.date.str[:7]).date.min()
    assert len(first)==82 and q.date.nunique()==82
    for d,g in q.groupby('date'):
        date=first.loc[d[:7]]
        assert d<=date and g.clock.max()<date
        stamp=s.index[s.index<d][-1]
        assert g.score_date.eq(stamp).all()
        g=g.set_index('ticker')
        val=s.loc[stamp].reindex(g.index)
        calc=val.where(g.eligible_alt).rank(ascending=False,method='max')
        diff=~np.isclose(calc,g['rank'],equal_nan=True)
        old=val.where(g.mask_u109).rank(ascending=False,method='max')
        d1=~np.isclose(old,g.rank_u109,equal_nan=True)
        d2=~np.isclose(old,calc,equal_nan=True)
        selected=calc.notna() & calc.index.isin(names)
        rows.append((m,d,date,stamp,g.clock.max(),g.source.iloc[0],len(g),selected.sum(),diff.sum(),(diff&selected).sum(), d1.sum(),d2.sum()))
result=pd.DataFrame(rows,columns='area data_U76 prima_decisione data_punteggio ultima_seduta ammissione candidati letti_W19 ranghi_diversi diversi_letti diversi_U109 differenza_fra_fonti'.split())
result.to_csv(out/'u76.csv',index=False)
print(result.groupby(['area','ammissione']).sum(numeric_only=True).to_string())
print(result.query('ranghi_diversi>0').head())
assert result.ranghi_diversi.sum()==0 and result.diversi_U109.sum()==0
