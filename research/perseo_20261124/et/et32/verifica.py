"""Independent accounting and archive checks. Fail loudly on any mismatch."""
from base import *
def verify():
    e=get('episodi')
    assert len(e)==1914 and e.groupby(['market','month']).rule.nunique().eq(11).all()
    assert (e.date<e.end).all() and e.prefix_error.abs().max()<1e-8 and e.nav_error.abs().max()<1e-6
    assert e.blocked.sum()==0 and np.allclose(np.log1p(e.simple),e.logret)
    assert np.allclose(np.log1p(e.minimum),e.floor)
    f=get('previsioni');s=get('scelte')
    assert len(f)==1122 and len(s)==714 and len(get('rotazioni'))==99
    for v in [f,s]:
        assert ((v.training_end<=v.cutoff)&(v.cutoff<v.date)).all()
        assert v.training_months.min()==23 and v.training_months.max()==56
    assert f[['p_fav','p_solo']].apply(lambda x:x.between(.01,.99)).all().all()
    assert get('controlli_fit').error.abs().max()<1e-9
    d=get('conti');p=get('piani')
    assert len(d)==273 and d.error.max()<1e-6
    assert np.allclose(p.loc[p.rule!='Cash',['a','b','c']].sum(axis=1),1)
    assert p[['target_a','target_b','target_c']].sum(axis=1).max()<=1+1e-9
    assert len(get('ripristini'))==306
    m=get('mensili')
    ix=['market','start','rule','scenario']
    v=d.set_index(ix).join(m.groupby(ix).logret.sum())
    years={(market,year):(pd.Timestamp('2026-11-02')-load_m(market).days[load_m(market).days.searchsorted(str(year)+'-01-01')]).days/365.2425 for market in M for year in (2022,2024)}
    assert max(abs(row.cagr-np.expm1(row.logret/years[key[:2]])) for key,row in v.iterrows())<1.e-9
    for (market,rule),u in get('curve').groupby(['market','rule']):
        assert u.date.is_monotonic_increasing and u.value.iloc[0]==1
        assert abs(v.loc[(market,2024,rule,'base'),'mdd']-(u.value/u.value.cummax()-1).min())<1.e-9
    root=ROOT.parent/'et28'/'out'
    a=pd.read_csv(root/'adattive.csv');b=pd.read_csv(root/'frontiera.csv')
    check=[]
    for r in a[(a['shift']==0)&(~a.cluster)&a.rule.isin(['E14','Uno'])].itertuples():
        check.append((r,2024,('Solo' if r.rule=='Uno' else r.rule),r.scenario))
    for r in b[(b.k<=2)&((~b.flat)|(b.k==2))].itertuples():
        check.append((r,2022,'Solo' if r.k==1 else ('50_50' if r.flat else 'E14'),'base'))
    assert len(check)==33
    for r,y,key,sc in check:
        x=v.loc[(r.market,y,key,sc)]
        for col in ['cagr','mdd','orders','stops','es5']:
            assert abs(x[col]-getattr(r,col))<1e-8,(col,r.market,key,sc,x[col],getattr(r,col))
    a=get('sensibilita90');summary=[]
    assert len(a)==384 and a.error.max()<1e-6
    for market,g in a.groupby('market'):
        assert g.draw.nunique()==128
        for ref in ['E14','Solo']:
            c=g.cagr-g['cagr_'+ref];z=g.mdd-g['mdd_'+ref]
            summary.append(dict(market=market,reference=ref,n=len(c),growth=(c>0).sum(),protection=(z>0).sum(),both=((c>0)&(z>0)).sum(),dc=c.median(),dd=z.median()))
    save(summary,'robustezza')
    print('OK 1914 scenari, 1122 previsioni, 273 conti, 33 confronti con archivio, 384 perturbazioni e 306 ripristini')
if __name__=='__main__':verify()

